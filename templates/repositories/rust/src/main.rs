use std::process::ExitCode;

fn main() -> ExitCode {
    let mut args = std::env::args_os().skip(1);
    if let (Some(command), Some(name), None) = (args.next(), args.next(), args.next())
        && command == "greet"
        && let Some(name) = name.to_str()
        && !name.trim().is_empty()
    {
        println!("{}", sample::greeting(name));
        return ExitCode::SUCCESS;
    }
    eprintln!("Usage: {} greet NAME", env!("CARGO_PKG_NAME"));
    ExitCode::from(2)
}
