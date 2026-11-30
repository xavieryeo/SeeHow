use std::io::{ErrorKind, Read, Write};
use std::os::unix::process::ExitStatusExt;
use std::process::{Command, ExitStatus};
use std::thread;
use std::time::{Duration, Instant};

use rustix::event::{PollFd, PollFlags, poll};
use rustix::process::{Pid, PidfdFlags, Signal, pidfd_open};
use seehow_pty::PtySession;

const PROMPT: &[u8] = b"seehow> ";
const TIMEOUT: Duration = Duration::from_secs(5);

fn bash() -> Command {
    let mut shell = Command::new("/bin/bash");
    shell
        .args(["--noprofile", "--norc", "--noediting"])
        .env_clear()
        .env("PATH", "/usr/bin:/bin")
        .env("TERM", "dumb")
        .env("PS1", "seehow> ")
        .env("HISTFILE", "/dev/null");
    shell
}

// Each round trip consumes through a prompt or a marker emitted by the child.
// A deadline and a byte limit keep failures bounded, even with noisy output.
fn receive(session: &mut PtySession, through: Option<&[u8]>) -> Vec<u8> {
    let deadline = Instant::now() + TIMEOUT;
    let mut received = Vec::new();
    let mut buffer = [0; 1024];
    loop {
        assert!(
            Instant::now() < deadline && received.len() < 64 * 1024,
            "waiting for {through:?}, received {:?}",
            received.escape_ascii()
        );
        match session.read(&mut buffer) {
            Ok(0) => {
                assert!(
                    through.is_none(),
                    "unexpected EOF: {}",
                    received.escape_ascii()
                );
                return received;
            }
            Ok(count) => {
                received.extend_from_slice(&buffer[..count]);
                if let Some(marker) = through
                    && received.windows(marker.len()).any(|bytes| bytes == marker)
                {
                    return received;
                }
            }
            Err(error) if error.kind() == ErrorKind::WouldBlock => {
                thread::sleep(Duration::from_millis(2));
            }
            Err(error) if error.kind() == ErrorKind::Interrupted => continue,
            Err(error) => panic!("read PTY: {error}"),
        }
    }
}

fn interactive() -> PtySession {
    let mut shell = bash();
    shell.arg("-i");
    let mut session = PtySession::spawn(shell, 24, 80).unwrap();
    receive(&mut session, Some(PROMPT));
    session.write_all(b"stty -echo\n").unwrap();
    receive(&mut session, Some(PROMPT));
    session
}

fn wait_for_exit(session: &mut PtySession) -> ExitStatus {
    let deadline = Instant::now() + TIMEOUT;
    loop {
        if let Some(status) = session.try_wait().unwrap() {
            return status;
        }
        assert!(Instant::now() < deadline, "shell failed to exit");
        thread::sleep(Duration::from_millis(2));
    }
}

#[test]
fn interactive_bash_has_a_controlling_terminal_and_resizes() {
    let mut session = interactive();
    assert!(session.try_wait().unwrap().is_none());
    session
        .write_all(b"test -t 0 && test -t 1 && test -t 2 && stty size </dev/tty\n")
        .unwrap();
    assert_eq!(receive(&mut session, Some(PROMPT)), b"24 80\r\nseehow> ");

    session.resize(41, 113).unwrap();
    assert_eq!(
        session.resize(0, 12).unwrap_err().kind(),
        ErrorKind::InvalidInput
    );
    session
        .write_all(b"stty size; printf '\\377\\000' >&2\n")
        .unwrap();
    assert_eq!(
        receive(&mut session, Some(PROMPT)),
        b"41 113\r\n\xff\0seehow> "
    );

    session.write_all(&[4]).unwrap(); // Ctrl-D at an empty canonical input line.
    receive(&mut session, None);
    assert_eq!(wait_for_exit(&mut session).code(), Some(0));
}

#[test]
fn foreground_interrupt_returns_control_to_the_same_shell() {
    let mut session = interactive();
    session
        .write_all(b"sh -c 'echo job-ready; exec sleep 30'\n")
        .unwrap();
    receive(&mut session, Some(b"job-ready\r\n"));
    session.write_all(&[3]).unwrap(); // The line discipline sends SIGINT to the foreground job.
    receive(&mut session, Some(PROMPT));
    session.write_all(b"echo \"$?\"; exit 7\n").unwrap();
    let output = receive(&mut session, None);
    assert!(output.starts_with(b"130\r\n"), "{}", output.escape_ascii());
    assert_eq!(wait_for_exit(&mut session).code(), Some(7));
}

#[test]
fn hanging_up_one_terminal_ends_its_foreground_job_and_preserves_its_neighbor() {
    let mut first = interactive();
    let mut neighbor = interactive();
    first
        .write_all(b"sh -c 'echo $$; exec sleep 30'\n")
        .unwrap();
    let line = receive(&mut first, Some(b"\r\n"));
    let pid = std::str::from_utf8(&line).unwrap().trim().parse().unwrap();
    let job = pidfd_open(Pid::from_raw(pid).unwrap(), PidfdFlags::empty()).unwrap();

    first.terminate().unwrap();
    let mut watch = [PollFd::new(&job, PollFlags::IN)];
    assert_eq!(
        poll(&mut watch, Some(&TIMEOUT.try_into().unwrap())).unwrap(),
        1
    );
    assert!(watch[0].revents().contains(PollFlags::IN));

    neighbor.write_all(b"echo still-running; exit 0\n").unwrap();
    assert!(receive(&mut neighbor, None).starts_with(b"still-running\r\n"));
    assert!(wait_for_exit(&mut neighbor).success());
}

#[test]
fn final_bytes_can_be_drained_after_reaping_the_shell() {
    let mut shell = bash();
    shell.args(["-c", "printf 'last bytes'; exit 23"]);
    let mut session = PtySession::spawn(shell, 24, 80).unwrap();
    assert_eq!(wait_for_exit(&mut session).code(), Some(23));
    assert_eq!(receive(&mut session, None), b"last bytes");
    assert_eq!(session.read(&mut [0]).unwrap(), 0);
    assert_eq!(session.terminate().unwrap().code(), Some(23));
}

#[test]
fn a_stalled_peer_applies_backpressure_and_can_be_terminated() {
    let mut shell = bash();
    shell.args([
        "-c",
        "trap '' HUP; stty raw -echo; printf ready; exec sleep 30",
    ]);
    let mut session = PtySession::spawn(shell, 24, 80).unwrap();
    receive(&mut session, Some(b"ready"));
    assert_eq!(
        session.read(&mut [0]).unwrap_err().kind(),
        ErrorKind::WouldBlock
    );
    let mut sent = 0;
    loop {
        match session.write(&[b'x'; 4096]) {
            Ok(0) => panic!("nonempty PTY write returned zero"),
            Ok(count) => sent += count,
            Err(error) if error.kind() == ErrorKind::WouldBlock => break,
            Err(error) => panic!("write PTY: {error}"),
        }
        assert!(sent < 1024 * 1024, "stalled PTY did not apply backpressure");
    }
    assert!(sent > 0);
    let status = session.terminate().unwrap();
    assert_eq!(status.signal(), Some(Signal::KILL.as_raw()));
    assert_eq!(session.terminate().unwrap(), status);
    assert_eq!(
        session.write(b"x").unwrap_err().kind(),
        ErrorKind::BrokenPipe
    );
}
