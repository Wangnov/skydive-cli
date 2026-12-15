use std::io::{self, Write};
use std::process::{Command, Stdio};

fn main() -> io::Result<()> {
    if !cfg!(target_os = "macos") {
        eprintln!("Skydive requires macOS and Xcode Command Line Tools.");
        std::process::exit(1);
    }
    let mut cli = Command::new("/usr/bin/xcrun")
        .args(["swift", "-"])
        .args(std::env::args_os().skip(1))
        .stdin(Stdio::piped())
        .spawn()?;
    let sent = cli
        .stdin
        .take()
        .unwrap()
        .write_all(include_bytes!("../skydive.swift"));
    let status = cli.wait()?;
    sent?;
    std::process::exit(status.code().unwrap_or(1));
}
