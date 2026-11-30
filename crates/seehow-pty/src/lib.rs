//! A local shell with a Linux controlling terminal. The caller owns the session
//! and supplies a trusted native command that runs with the caller's authority.

use std::io::{self, Read, Write};
use std::os::fd::OwnedFd;
use std::os::unix::process::CommandExt;
use std::process::{Child, Command, ExitStatus};
use std::thread;
use std::time::{Duration, Instant};

use rustix::io::{Errno, ioctl_fionbio, read, write};
use rustix::process::{ioctl_tiocsctty, setsid};
use rustix::pty::{OpenptFlags, ioctl_tiocgptpeer, openpt, unlockpt};
use rustix::stdio::stdin;
use rustix::termios::{Winsize, tcsetwinsize};

/// Reads and writes transfer terminal bytes. A full write queue or an idle
/// terminal returns `WouldBlock`. A drained, hung-up terminal reads as EOF.
#[derive(Debug)]
pub struct PtySession {
    master: Option<OwnedFd>,
    child: Child,
}

impl PtySession {
    /// Attach the command's three standard streams to a new controlling terminal.
    /// The terminal driver applies the child's current line discipline to I/O.
    pub fn spawn(mut shell: Command, rows: u16, columns: u16) -> io::Result<Self> {
        let size = window_size(rows, columns)?;
        let flags = OpenptFlags::RDWR | OpenptFlags::NOCTTY | OpenptFlags::CLOEXEC;
        let master = openpt(flags)?;
        unlockpt(&master)?;
        let slave = ioctl_tiocgptpeer(&master, flags)?;
        tcsetwinsize(&slave, size)?;
        ioctl_fionbio(&master, true)?;

        shell.stdin(slave.try_clone()?);
        shell.stdout(slave.try_clone()?);
        shell.stderr(slave);
        // SAFETY: Command installs the slave on fd 0 before this hook. Between
        // fork and exec we only issue setsid and TIOCSCTTY, with no locks or allocation.
        unsafe {
            shell.pre_exec(|| {
                setsid()?;
                ioctl_tiocsctty(stdin())?;
                Ok(())
            });
        }
        let child = shell.spawn()?;
        Ok(Self {
            master: Some(master),
            child,
        })
    }

    pub fn resize(&self, rows: u16, columns: u16) -> io::Result<()> {
        Ok(tcsetwinsize(self.master()?, window_size(rows, columns)?)?)
    }

    /// The operating-system PID of the direct child.
    pub fn id(&self) -> u32 {
        self.child.id()
    }

    /// Inspect or reap the shell. Buffered terminal output can still be read.
    pub fn try_wait(&mut self) -> io::Result<Option<ExitStatus>> {
        self.child.try_wait()
    }

    /// Hang up the terminal and reap the shell. A shell that ignores the hangup
    /// gets a short grace period before it is killed. Repeated calls return its
    /// original exit status.
    pub fn terminate(&mut self) -> io::Result<ExitStatus> {
        drop(self.master.take());
        let deadline = Instant::now() + Duration::from_millis(250);
        loop {
            if let Some(status) = self.child.try_wait()? {
                return Ok(status);
            }
            if Instant::now() >= deadline {
                self.child.kill()?;
                return self.child.wait();
            }
            thread::sleep(Duration::from_millis(10));
        }
    }

    fn master(&self) -> io::Result<&OwnedFd> {
        self.master
            .as_ref()
            .ok_or_else(|| io::Error::from(io::ErrorKind::BrokenPipe))
    }
}

impl Read for PtySession {
    fn read(&mut self, buffer: &mut [u8]) -> io::Result<usize> {
        let Some(master) = &self.master else {
            return Ok(0);
        };
        match read(master, buffer) {
            // On Linux the PTY master reports EIO once the last slave closes
            // and all buffered output has been read.
            Err(Errno::IO) => Ok(0),
            result => Ok(result?),
        }
    }
}

impl Write for PtySession {
    fn write(&mut self, buffer: &[u8]) -> io::Result<usize> {
        Ok(write(self.master()?, buffer)?)
    }

    fn flush(&mut self) -> io::Result<()> {
        Ok(()) // No userspace write buffer.
    }
}

impl Drop for PtySession {
    fn drop(&mut self) {
        let _ = self.terminate();
    }
}

fn window_size(rows: u16, columns: u16) -> io::Result<Winsize> {
    if rows == 0 || columns == 0 {
        return Err(io::Error::new(
            io::ErrorKind::InvalidInput,
            "terminal rows and columns must both be positive",
        ));
    }
    Ok(Winsize {
        ws_row: rows,
        ws_col: columns,
        ws_xpixel: 0,
        ws_ypixel: 0,
    })
}
