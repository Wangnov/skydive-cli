use std::{env, process::Command};
fn main() {
    assert_eq!(
        env::var("HOST").unwrap(),
        env::var("TARGET").unwrap(),
        "Build on the target system"
    );
    let out = env::var("OUT_DIR").unwrap();
    let status = match env::var("CARGO_CFG_TARGET_OS").unwrap().as_str() {
        "macos" => Command::new("/usr/bin/xcrun")
            .args([
                "swiftc",
                "-O",
                "skydive.swift",
                "-o",
                &format!("{out}/skydive"),
            ])
            .status(),
        "windows" if env::var("CARGO_CFG_TARGET_ARCH").unwrap() == "x86_64" => {
            Command::new("powershell.exe")
                .args([
                    "-NoProfile",
                    "-NonInteractive",
                    "-File",
                    "windows/build.ps1",
                    "-OutputDir",
                    &out,
                ])
                .status()
        }
        _ => panic!("Requires macOS or Windows x64"),
    }
    .expect("Install Xcode command line tools or Windows .NET Framework 4.8 SDK");
    assert!(status.success(), "Native build failed");
}
