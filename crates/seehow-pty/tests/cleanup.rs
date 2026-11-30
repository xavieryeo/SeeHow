use std::fs;
use std::io::ErrorKind;
use std::process::Command;

use rustix::io::Errno;
use rustix::process::{Pid, WaitOptions, waitpid};
use seehow_pty::PtySession;

// Keep the descriptor-count check in its own test executable so that other
// tests can allocate PTYs concurrently without changing this process's count.
#[test]
fn failed_launches_and_dropped_sessions_release_descriptors_and_children() {
    let descriptor_count = || fs::read_dir("/proc/self/fd").unwrap().count();
    let before = descriptor_count();

    let error = PtySession::spawn(Command::new("/bin/bash"), 24, 0).unwrap_err();
    assert_eq!(error.kind(), ErrorKind::InvalidInput);
    for _ in 0..4 {
        let missing = Command::new("/seehow-missing-shell");
        assert_eq!(
            PtySession::spawn(missing, 24, 80).unwrap_err().kind(),
            ErrorKind::NotFound
        );

        let mut shell = Command::new("/bin/bash");
        shell.args(["--noprofile", "--norc", "-i"]).env_clear();
        let session = PtySession::spawn(shell, 24, 80).unwrap();
        let pid = Pid::from_raw(session.id().try_into().unwrap()).unwrap();
        drop(session);
        assert_eq!(
            waitpid(Some(pid), WaitOptions::NOHANG).unwrap_err(),
            Errno::CHILD
        );
    }
    assert_eq!(descriptor_count(), before);
}
