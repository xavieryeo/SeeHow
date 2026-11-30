# ADR-018 — Native Linux pseudoterminals

**Decision for M1.** Use Linux PTYs through `rustix` and launch each native shell with Rust’s `std::process::Command`. The headless `seehow-pty` crate owns one master descriptor and one child per session. Bash is the shell verified in this increment. [Decision #235](https://github.com/xavieryeo/SeeHow/issues/235) · [Implementation #294](https://github.com/xavieryeo/SeeHow/issues/294) · [Platform](ADR-014-platform-support.md)

## Launch and job control

The master is the runtime’s end of the terminal. The slave is the terminal device that the shell and its jobs use. `PtySession::spawn` opens the master close-on-exec, unlocks it, and opens its matching slave directly with `TIOCGPTPEER`. It sets the initial rows and columns before the shell can query them. Both ends open with `O_NOCTTY`, so allocation in the parent leaves its controlling terminal alone. [Session implementation](../../../crates/seehow-pty/src/lib.rs)

`Command` connects the slave to standard input, output and error. In the child, `setsid` establishes a new session and process group. `TIOCSCTTY` on standard input gives that session its controlling terminal. These two system calls are the only operations in our pre-exec hook. Bash can then give a foreground job control of the terminal. For example, writing the interrupt character with the default line discipline sends SIGINT to that job. Setup and exec errors propagate from `spawn`, and Rust releases the temporary descriptors on each failure path.

## Bytes, resize and exit

- The master is nonblocking. Reads and writes can be partial. A caller retries the remaining bytes after `WouldBlock`. The kernel’s PTY queues supply backpressure. The runtime passes bytes through, including the effects of the terminal line discipline, such as newline translation and input echo.
- Resize uses `TIOCSWINSZ`. The kernel updates the terminal size and signals its foreground process group with SIGWINCH when the size changes. Both dimensions must be positive.
- Ctrl-D on an empty canonical input line delivers end-of-file to the foreground reader. On the master, the last slave close allows the caller to drain the final output. Linux then reports `EIO`, which the crate returns as a zero-byte read. Only the child’s wait status establishes its exit code or terminating signal.
- Explicit termination and dropping the owner close the master, hanging up that terminal. The shell gets 250 ms to handle the hangup and notify its jobs. If the direct child is still running, the owner kills and reaps it. Repeated termination returns the recorded status. A job that detaches or ignores the hangup can outlive a native session.

## Alternatives and scope

Pipes carry standard streams. A shell using them would need a separate controlling terminal for job control, terminal modes and resize. `forkpty` combines allocation and fork but would require a separate path for exec-error reporting and child ownership. A cross-platform library such as `portable-pty` also supplies a command and process abstraction. The Linux-only target lets this proof use `rustix` for the terminal operations and retain the standard library’s command, child and exit status types.

A trusted native caller selects the command, its environment and working directory. The shell runs with that caller’s OS permissions. Output is untrusted data. Restricted or agent execution requires the separate enforcement broker. Transport capability negotiation belongs to DEV-021, including reporting which operations each transport supports. DEV-010 will connect live I/O to the renderer and decide the native subprocess topology. [Trust boundaries #63](https://github.com/xavieryeo/SeeHow/issues/63) · [Session interface #364](https://github.com/xavieryeo/SeeHow/issues/364) · [Live integration #296](https://github.com/xavieryeo/SeeHow/issues/296) · [Topology #157](https://github.com/xavieryeo/SeeHow/issues/157)

## Verification

The following checks passed with Rust 1.100.0 as an unprivileged user in an Ubuntu 26.04.1 LTS x86-64 container with Bash 5.3.9 and a private devpts mount. They require no display.

```sh
cd crates/seehow-pty
cargo fmt -- --check
cargo clippy --locked --all-targets -- -D warnings
cargo test --locked
```

| Exercise | Observed result |
| --- | --- |
| Launch interactive Bash, open `/dev/tty`, resize, and send Ctrl-D | All three standard descriptors are terminals. Bash reports `24 80` and then `41 113`. The final read reaches EOF and Bash exits with code 0. |
| Read stderr and drain output after shell exit | The reader receives the bytes `ff 00`. A second shell’s final output remains readable after observing exit code 23. |
| Interrupt a foreground job | Bash reports status 130 for the job, accepts another command and exits with the requested code 7. |
| Hang up one of two active terminals | Its foreground job exits. The other shell executes another command and exits normally. |
| Fill the input queue of a child ignoring SIGHUP | The writer sees `WouldBlock`. Termination reports SIGKILL and returns the same status on retry. |
| Request zero dimensions, launch a missing executable, and drop live sessions | The caller sees the corresponding errors. The direct children are reaped and the descriptor count returns to its starting value. |

The integration tests exercise the public session API. The descriptor check runs in its own process so concurrent tests can open terminals independently. [Lifecycle tests](../../../crates/seehow-pty/tests/lifecycle.rs) · [Cleanup test](../../../crates/seehow-pty/tests/cleanup.rs)
