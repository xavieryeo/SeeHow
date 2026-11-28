#![forbid(unsafe_code)]

fn main() {
    if let Err(error) = tauri::Builder::default().run(tauri::generate_context!()) {
        eprintln!("Failed to start lets-see: {error}");
        std::process::exit(1);
    }
}

#[cfg(test)]
mod tests {
    #[test]
    fn bootstrap_has_one_native_decorated_window() {
        // Read the window settings that Tauri compiles into the desktop app.
        let context: tauri::Context<tauri::Wry> = tauri::generate_context!();
        let windows = &context.config().app.windows;
        // Expect one main window titled "lets-see" with the system title bar and controls.
        assert_eq!(windows.len(), 1);
        assert_eq!(windows[0].label, "main");
        assert_eq!(windows[0].title, "lets-see");
        assert!(windows[0].decorations);
    }
}
