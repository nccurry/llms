use std::env;
use std::fs::{self, File};
use std::io;
use std::path::{Path, PathBuf};
use std::process::{Output, Stdio};
use std::sync::atomic::{AtomicBool, Ordering};
use std::thread;
use std::time::{Duration, Instant};

use assert_cmd::assert::OutputAssertExt;
#[cfg(windows)]
use process_wrap::std::JobObject;
#[cfg(unix)]
use process_wrap::std::ProcessGroup;
use process_wrap::std::{CommandWrap, KillOnDrop};

static INTERRUPTED: AtomicBool = AtomicBool::new(false);
const DEADLINE: Duration = Duration::from_secs(5);
const CLEANUP_GRACE: Duration = Duration::from_secs(1);
const POLL_INTERVAL: Duration = Duration::from_millis(10);

#[test]
fn greeting_contract() {
    let binary = absolute_env_path("STARTER_E2E_BINARY");
    let reports = absolute_env_path("STARTER_E2E_REPORTS");
    ctrlc::set_handler(|| INTERRUPTED.store(true, Ordering::Relaxed))
        .expect("handle interrupts while the product runs");

    let product = binary.file_stem().unwrap().to_string_lossy();
    let usage = format!("Usage: {product} greet NAME\n");
    for (case, args, code, stdout, stderr) in [
        ("ada", &["greet", "Ada"][..], 0, "Hello, Ada!\n", ""),
        (
            "unicode",
            &["greet", "Zoë Lee"][..],
            0,
            "Hello, Zoë Lee!\n",
            "",
        ),
        ("blank", &["greet", "   "][..], 2, "", usage.as_str()),
        ("missing", &["greet"][..], 2, "", usage.as_str()),
        ("unknown", &["unknown", "Ada"][..], 2, "", usage.as_str()),
        (
            "extra",
            &["greet", "Ada", "extra"][..],
            2,
            "",
            usage.as_str(),
        ),
    ] {
        run_product(&binary, &reports, case, args)
            .unwrap_or_else(|error| panic!("{case}: {error} ({})", reports.display()))
            .assert()
            .append_context("case", case)
            .append_context("reports", reports.display().to_string())
            .code(code)
            .stdout(stdout)
            .stderr(stderr.to_owned());
    }
}

fn absolute_env_path(name: &str) -> PathBuf {
    let path = PathBuf::from(env::var_os(name).unwrap_or_default());
    assert!(
        path.is_absolute(),
        "set {name} to an absolute path or run task test:e2e"
    );
    path
}

fn run_product(binary: &Path, reports: &Path, case: &str, args: &[&str]) -> io::Result<Output> {
    let profile = tempfile::tempdir_in(reports)?;
    let workspace = profile.path().join("empty workspace");
    fs::create_dir(&workspace)?;
    let stdout = reports.join(format!("{case}.stdout"));
    let stderr = reports.join(format!("{case}.stderr"));
    let mut command = CommandWrap::with_new(binary, |command| {
        command
            .args(args)
            .current_dir(workspace)
            .env_clear()
            .stdin(Stdio::null());
        for key in [
            "HOME",
            "USERPROFILE",
            "APPDATA",
            "LOCALAPPDATA",
            "TMPDIR",
            "TEMP",
            "TMP",
        ] {
            command.env(key, profile.path());
        }
        #[cfg(windows)]
        if let Some(root) = env::var_os("SystemRoot") {
            command.env("SystemRoot", root);
        }
    });
    command
        .command_mut()
        .stdout(File::create(&stdout)?)
        .stderr(File::create(&stderr)?);
    #[cfg(unix)]
    command.wrap(ProcessGroup::leader());
    #[cfg(windows)]
    command.wrap(JobObject);
    command.wrap(KillOnDrop);

    if INTERRUPTED.load(Ordering::Relaxed) {
        return Err(io::Error::new(
            io::ErrorKind::Interrupted,
            "product check interrupted",
        ));
    }
    let deadline = Instant::now() + DEADLINE;
    let mut child = command.spawn()?;
    let status = loop {
        let failure = if INTERRUPTED.load(Ordering::Relaxed) {
            Some((io::ErrorKind::Interrupted, "product check interrupted"))
        } else if Instant::now() >= deadline {
            Some((
                io::ErrorKind::TimedOut,
                "application exceeded its 5-second deadline",
            ))
        } else {
            None
        };
        if let Some((kind, message)) = failure {
            let cleanup_deadline = Instant::now() + CLEANUP_GRACE;
            child.start_kill()?;
            while child.try_wait()?.is_none() {
                if Instant::now() >= cleanup_deadline {
                    return Err(io::Error::new(
                        kind,
                        format!("{message}; cleanup exceeded one second"),
                    ));
                }
                thread::sleep(POLL_INTERVAL);
            }
            fs::write(
                reports.join(format!("{case}.status")),
                format!("{message}\n"),
            )?;
            return Err(io::Error::new(kind, message));
        }
        if let Some(status) = child.try_wait()? {
            break status;
        }
        thread::sleep(POLL_INTERVAL);
    };

    drop(child);
    fs::write(
        reports.join(format!("{case}.status")),
        format!("{status}\n"),
    )?;
    Ok(Output {
        status,
        stdout: fs::read(stdout)?,
        stderr: fs::read(stderr)?,
    })
}
