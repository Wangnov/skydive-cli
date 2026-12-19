use std::{
    env, fs, io,
    process::{Command, ExitCode},
};
#[cfg(windows)]
const CLI: &[u8] = include_bytes!(concat!(env!("OUT_DIR"), "/skydive.exe"));
#[cfg(not(windows))]
const CLI: &[u8] = include_bytes!(concat!(env!("OUT_DIR"), "/skydive"));

fn main() -> io::Result<ExitCode> {
    let dir = tempfile::Builder::new().prefix("skydive-").tempdir()?;
    let path = dir.path().join(if cfg!(windows) {
        "skydive.exe"
    } else {
        "skydive"
    });
    fs::write(&path, CLI)?;
    #[cfg(unix)]
    {
        use std::os::unix::fs::PermissionsExt;
        fs::set_permissions(&path, fs::Permissions::from_mode(0o700))?;
    }
    let result = Command::new(path).args(env::args_os().skip(1)).status()?;
    Ok(ExitCode::from(result.code().unwrap_or(1) as u8))
}
