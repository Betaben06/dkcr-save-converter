#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

//! DKCR Save-Konverter: kleine Windows-Desktop-App um Wii-Saves
//! (save.bin / data.bin) in Switch-HD-Saves (slot_0.dat) umzuwandeln.
//!
//! Die Oberfläche und der Umwandler laufen in einer WebView2 und sind in die Exe
//! eingebettet. Die App braucht kein Netzwerk. Sie liest nur die Datei, die der
//! Nutzer auswählt oder ins Fenster zieht, und schreibt nur nach Klick auf
//! "speichern" über den Speichern-Dialog.

use std::borrow::Cow;
use std::path::{Path, PathBuf};
use std::sync::Arc;

use base64::engine::general_purpose::STANDARD as BASE64;
use base64::Engine as _;
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use winit::application::ApplicationHandler;
use winit::dpi::{LogicalPosition, LogicalSize, PhysicalPosition, PhysicalSize};
use winit::event::WindowEvent;
use winit::event_loop::{ActiveEventLoop, ControlFlow, EventLoop};
use winit::window::{Fullscreen, Icon, Window, WindowId};
use wry::http::{header, Method, Request, Response, StatusCode};
use wry::{PageLoadEvent, Rect, WebContext, WebView, WebViewBuilder};

const APP_TITLE: &str = "DKCR Save-Konverter";
const GITHUB_URL: &str = "https://github.com/Betaben06/dkcr-save-converter";
const MAX_INPUT_BYTES: u64 = 4 * 1024 * 1024;
const HD_V2_SIZE: usize = 7603;
const STORAGE_MAGIC: &[u8; 4] = b"DHKD";
const DEFAULT_INNER_WIDTH: f64 = 1180.0;
const DEFAULT_INNER_HEIGHT: f64 = 820.0;
const MIN_INNER_WIDTH: f64 = 620.0;
const MIN_INNER_HEIGHT: f64 = 520.0;

// ---------------------------------------------------------------------------
// Eingebettete Oberfläche (keine Dateien neben der Exe nötig)
// ---------------------------------------------------------------------------

const INDEX_HTML: &str = include_str!("../web/index.html");
const STYLE_CSS: &str = include_str!("../web/style.css");
const APP_JS: &str = include_str!("../web/app.js");
const CONVERTER_JS: &str = include_str!("../web/converter.js");
const HERO_SVG: &str = include_str!("../web/hero.svg");
const ICON_SVG: &str = include_str!("../web/icon.svg");
const PATTERN_SVG: &str = include_str!("../web/pattern.svg");
const FONT_LILITA_LATIN: &[u8] = include_bytes!("../web/fonts/lilita-latin.woff2");
const FONT_LILITA_EXT: &[u8] = include_bytes!("../web/fonts/lilita-latin-ext.woff2");
const FONT_NUNITO_LATIN: &[u8] = include_bytes!("../web/fonts/nunito-latin.woff2");
const FONT_NUNITO_EXT: &[u8] = include_bytes!("../web/fonts/nunito-latin-ext.woff2");
const ICON_ICO: &[u8] = include_bytes!("../assets/icon.ico");
const ICON_RGBA: &[u8] = include_bytes!("../assets/icon.rgba");

const CSP: &str = "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; font-src 'self'; connect-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'";

fn static_response(status: StatusCode, mime: &'static str, body: &'static [u8], html: bool) -> Response<Cow<'static, [u8]>> {
    let mut builder = Response::builder()
        .status(status)
        .header(header::CONTENT_TYPE, mime)
        .header(header::CACHE_CONTROL, "no-store")
        .header("X-Content-Type-Options", "nosniff")
        .header("Referrer-Policy", "no-referrer");
    if html {
        builder = builder
            .header("Content-Security-Policy", CSP)
            .header("Cross-Origin-Opener-Policy", "same-origin")
            .header("X-Frame-Options", "DENY");
    }
    builder
        .body(Cow::Borrowed(body))
        .unwrap_or_else(|_| Response::new(Cow::Borrowed(b"Fehler" as &[u8])))
}

/// Liefert nur fest eingebaute Dateien aus. Es gibt keinen Dateisystemzugriff
/// über die WebView und keine Pfad zusammensetzung aus der Anfrage.
fn handle_protocol(request: Request<Vec<u8>>) -> Response<Cow<'static, [u8]>> {
    if request.method() != Method::GET && request.method() != Method::HEAD {
        return static_response(StatusCode::METHOD_NOT_ALLOWED, "text/plain; charset=utf-8", b"Methode nicht erlaubt", false);
    }
    match request.uri().path() {
        "/" | "/index.html" => static_response(StatusCode::OK, "text/html; charset=utf-8", INDEX_HTML.as_bytes(), true),
        "/style.css" => static_response(StatusCode::OK, "text/css; charset=utf-8", STYLE_CSS.as_bytes(), false),
        "/app.js" => static_response(StatusCode::OK, "text/javascript; charset=utf-8", APP_JS.as_bytes(), false),
        "/converter.js" => static_response(StatusCode::OK, "text/javascript; charset=utf-8", CONVERTER_JS.as_bytes(), false),
        "/hero.svg" => static_response(StatusCode::OK, "image/svg+xml", HERO_SVG.as_bytes(), false),
        "/icon.svg" => static_response(StatusCode::OK, "image/svg+xml", ICON_SVG.as_bytes(), false),
        "/pattern.svg" => static_response(StatusCode::OK, "image/svg+xml", PATTERN_SVG.as_bytes(), false),
        "/favicon.ico" => static_response(StatusCode::OK, "image/x-icon", ICON_ICO, false),
        "/fonts/lilita-latin.woff2" => static_response(StatusCode::OK, "font/woff2", FONT_LILITA_LATIN, false),
        "/fonts/lilita-latin-ext.woff2" => static_response(StatusCode::OK, "font/woff2", FONT_LILITA_EXT, false),
        "/fonts/nunito-latin.woff2" => static_response(StatusCode::OK, "font/woff2", FONT_NUNITO_LATIN, false),
        "/fonts/nunito-latin-ext.woff2" => static_response(StatusCode::OK, "font/woff2", FONT_NUNITO_EXT, false),
        _ => static_response(StatusCode::NOT_FOUND, "text/plain; charset=utf-8", b"Nicht gefunden", false),
    }
}

// ---------------------------------------------------------------------------
// Brücke zwischen Oberfläche und Windows-Teil
// ---------------------------------------------------------------------------

#[derive(Deserialize)]
#[serde(tag = "cmd", rename_all = "snake_case")]
enum BridgeCommand {
    PickFile,
    SaveFile { data_b64: String },
    RevealSaved,
    ToggleFullscreen,
    SetFullscreen { on: bool },
    OpenGithub,
}

#[derive(Serialize)]
struct FilePayload {
    name: String,
    data_b64: String,
}

#[derive(Serialize)]
struct SavedPayload {
    path: String,
    sha256: String,
}

enum UserEvent {
    Bridge(BridgeCommand),
    DragHover(bool),
    DropFile(PathBuf),
    PageLoaded,
}

// ---------------------------------------------------------------------------
// App-Zustand
// ---------------------------------------------------------------------------

struct App {
    proxy: winit::event_loop::EventLoopProxy<UserEvent>,
    window: Option<Arc<Window>>,
    webview: Option<WebView>,
    web_context: Option<WebContext>,
    fullscreen: bool,
    last_saved: Option<PathBuf>,
    pending_open: Option<PathBuf>,
}

impl App {
    fn new(proxy: winit::event_loop::EventLoopProxy<UserEvent>, pending_open: Option<PathBuf>) -> Self {
        Self {
            proxy,
            window: None,
            webview: None,
            web_context: None,
            fullscreen: false,
            last_saved: None,
            pending_open,
        }
    }

    fn eval(&self, script: &str) {
        if let Some(webview) = &self.webview {
            let _ = webview.evaluate_script(script);
        }
    }

    fn notify_error(&self, message: &str) {
        if let Ok(json) = serde_json::to_string(message) {
            self.eval(&format!(
                "window.DKCRNative && window.DKCRNative.receiveError({json});"
            ));
        }
    }

    /// Fenster nach dem Erstellen der WebView auf dem aktuellen Monitor zentrieren.
    /// Erst jetzt aufrufen: ein Verschieben direkt nach dem Erstellen kann Windows
    /// sonst als Ziehen in die Maximieren-Zone auslegen.
    fn center_window(&self) {
        let Some(window) = &self.window else { return };
        let Some(monitor) = window.current_monitor() else { return };
        let screen = monitor.size();
        let origin = monitor.position();
        let outer = window.outer_size();
        if screen.width > outer.width && screen.height > outer.height {
            let x = origin.x + ((screen.width - outer.width) / 2) as i32;
            let y = origin.y + ((screen.height - outer.height) / 2) as i32;
            window.set_outer_position(PhysicalPosition::new(x, y));
        }
    }

    fn fit_webview(&self, size: PhysicalSize<u32>) {
        let Some(window) = &self.window else { return };
        let Some(webview) = &self.webview else { return };
        let logical = size.to_logical::<f64>(window.scale_factor());
        if logical.width < 1.0 || logical.height < 1.0 {
            return;
        }
        let _ = webview.set_bounds(Rect {
            position: LogicalPosition::new(0.0, 0.0).into(),
            size: LogicalSize::new(logical.width, logical.height).into(),
        });
    }

    fn read_and_send(&self, path: &Path) {
        match read_input_file(path) {
            Ok(payload) => match serde_json::to_string(&payload) {
                Ok(json) => self.eval(&format!(
                    "window.DKCRNative && window.DKCRNative.receiveFile({json});"
                )),
                Err(_) => self.notify_error("Die Datei konnte nicht vorbereitet werden."),
            },
            Err(message) => self.notify_error(&message),
        }
    }

    fn pick_file(&self) {
        let picked = rfd::FileDialog::new()
            .set_title("Wii-Save auswählen")
            .add_filter("Wii-Save (save.bin, data.bin)", &["bin"])
            .add_filter("Alle Dateien", &["*"])
            .pick_file();
        if let Some(path) = picked {
            self.read_and_send(&path);
        }
    }

    fn save_file(&mut self, data_b64: &str) {
        let bytes = match BASE64.decode(data_b64) {
            Ok(bytes) => bytes,
            Err(_) => {
                self.notify_error("Die fertige Datei konnte nicht gelesen werden.");
                return;
            }
        };
        // Die Oberfläche darf nur eine gültige HD-v2-Datei zum Speichern schicken.
        if bytes.len() != HD_V2_SIZE || &bytes[..4] != STORAGE_MAGIC {
            self.eval("window.DKCRNative && window.DKCRNative.receiveSaveCancelled();");
            self.notify_error("Interne Prüfung fehlgeschlagen: Die Datei ist kein gültiger HD-v2-Save.");
            return;
        }
        let picked = rfd::FileDialog::new()
            .set_title("slot_0.dat speichern")
            .set_file_name("slot_0.dat")
            .add_filter("Switch-HD-Save (slot_0.dat)", &["dat"])
            .add_filter("Alle Dateien", &["*"])
            .save_file();
        match picked {
            None => self.eval("window.DKCRNative && window.DKCRNative.receiveSaveCancelled();"),
            Some(path) => match std::fs::write(&path, &bytes) {
                Ok(()) => {
                    let digest = Sha256::digest(&bytes);
                    let sha256: String = digest.iter().map(|b| format!("{b:02x}")).collect();
                    let payload = SavedPayload {
                        path: path.to_string_lossy().into_owned(),
                        sha256,
                    };
                    self.last_saved = Some(path);
                    if let Ok(json) = serde_json::to_string(&payload) {
                        self.eval(&format!(
                            "window.DKCRNative && window.DKCRNative.receiveSaved({json});"
                        ));
                    }
                }
                Err(err) => {
                    self.eval("window.DKCRNative && window.DKCRNative.receiveSaveCancelled();");
                    self.notify_error(&format!("Speichern fehlgeschlagen: {err}"));
                }
            },
        }
    }

    fn reveal_saved(&self) {
        let Some(path) = &self.last_saved else { return };
        #[cfg(target_os = "windows")]
        {
            use std::os::windows::process::CommandExt;
            const CREATE_NO_WINDOW: u32 = 0x0800_0000;
            let arg = format!("/select,{}", path.to_string_lossy());
            let _ = std::process::Command::new("explorer.exe")
                .arg(arg)
                .creation_flags(CREATE_NO_WINDOW)
                .spawn();
        }
        #[cfg(not(target_os = "windows"))]
        {
            let _ = path;
        }
    }

    fn open_github(&self) {
        // Nur diese eine, fest eingebaute Adresse kann geöffnet werden.
        #[cfg(target_os = "windows")]
        {
            use std::os::windows::process::CommandExt;
            const CREATE_NO_WINDOW: u32 = 0x0800_0000;
            let _ = std::process::Command::new("rundll32.exe")
                .args(["url.dll,FileProtocolHandler", GITHUB_URL])
                .creation_flags(CREATE_NO_WINDOW)
                .spawn();
        }
        #[cfg(not(target_os = "windows"))]
        {
            let _ = GITHUB_URL;
        }
    }

    fn set_fullscreen(&mut self, on: bool) {
        if let Some(window) = &self.window {
            if on {
                window.set_fullscreen(Some(Fullscreen::Borderless(None)));
            } else {
                window.set_fullscreen(None);
            }
        }
        self.fullscreen = on;
        self.eval(&format!(
            "window.DKCRNative && window.DKCRNative.receiveFullscreen({});",
            if on { "true" } else { "false" }
        ));
        if let Some(window) = &self.window {
            let title = if on {
                format!("{APP_TITLE} – Vollbild (F11)")
            } else {
                APP_TITLE.to_string()
            };
            window.set_title(&title);
        }
    }

    fn handle_bridge(&mut self, cmd: BridgeCommand) {
        match cmd {
            BridgeCommand::PickFile => self.pick_file(),
            BridgeCommand::SaveFile { data_b64 } => self.save_file(&data_b64),
            BridgeCommand::RevealSaved => self.reveal_saved(),
            BridgeCommand::ToggleFullscreen => {
                let next = !self.fullscreen;
                self.set_fullscreen(next);
            }
            BridgeCommand::SetFullscreen { on } => self.set_fullscreen(on),
            BridgeCommand::OpenGithub => self.open_github(),
        }
    }
}

impl ApplicationHandler<UserEvent> for App {
    fn resumed(&mut self, event_loop: &ActiveEventLoop) {
        if self.window.is_some() {
            return;
        }

        let icon = Icon::from_rgba(ICON_RGBA.to_vec(), 256, 256).ok();
        let mut inner_size = LogicalSize::new(DEFAULT_INNER_WIDTH, DEFAULT_INNER_HEIGHT);
        if let Some(monitor) = event_loop
            .primary_monitor()
            .or_else(|| event_loop.available_monitors().next())
        {
            let logical = monitor.size().to_logical::<f64>(monitor.scale_factor());
            inner_size = initial_inner_size(logical);
        }
        let attributes = Window::default_attributes()
            .with_title(APP_TITLE)
            .with_inner_size(inner_size)
            .with_min_inner_size(LogicalSize::new(MIN_INNER_WIDTH, MIN_INNER_HEIGHT))
            .with_resizable(true)
            .with_window_icon(icon)
            .with_theme(Some(winit::window::Theme::Dark));

        let window = match event_loop.create_window(attributes) {
            Ok(window) => Arc::new(window),
            Err(err) => {
                rfd::MessageDialog::new()
                    .set_title(APP_TITLE)
                    .set_description(format!("Das Fenster konnte nicht geöffnet werden: {err}"))
                    .set_level(rfd::MessageLevel::Error)
                    .show();
                event_loop.exit();
                return;
            }
        };

        let data_dir = webview_data_dir();
        let mut context = WebContext::new(data_dir);
        let proxy_ipc = self.proxy.clone();
        let proxy_drag_enter = self.proxy.clone();
        let proxy_drag_leave = self.proxy.clone();
        let proxy_drop = self.proxy.clone();
        let proxy_load = self.proxy.clone();

        let builder = WebViewBuilder::new_with_web_context(&mut context)
            .with_custom_protocol("dkcr".into(), move |_id, request| handle_protocol(request))
            .with_url("dkcr://localhost/index.html")
            .with_ipc_handler(move |request: Request<String>| {
                if let Ok(cmd) = serde_json::from_str::<BridgeCommand>(request.body()) {
                    let _ = proxy_ipc.send_event(UserEvent::Bridge(cmd));
                }
            })
            .with_on_page_load_handler(move |event, _url| {
                if matches!(event, PageLoadEvent::Finished) {
                    let _ = proxy_load.send_event(UserEvent::PageLoaded);
                }
            })
            .with_navigation_handler(|url| {
                url.starts_with("dkcr://localhost/") || url.starts_with("http://dkcr.localhost/")
            })
            .with_new_window_req_handler(|_, _| wry::NewWindowResponse::Deny)
            .with_drag_drop_handler(move |event| {
                match event {
                    wry::DragDropEvent::Enter { .. } => {
                        let _ = proxy_drag_enter.send_event(UserEvent::DragHover(true));
                    }
                    wry::DragDropEvent::Leave => {
                        let _ = proxy_drag_leave.send_event(UserEvent::DragHover(false));
                    }
                    wry::DragDropEvent::Drop { paths, .. } => {
                        let _ = proxy_drag_leave.send_event(UserEvent::DragHover(false));
                        if let Some(path) = paths.into_iter().next() {
                            let _ = proxy_drop.send_event(UserEvent::DropFile(path));
                        }
                    }
                    _ => {}
                }
                true
            });

        #[cfg(target_os = "windows")]
        let builder = {
            use wry::WebViewBuilderExtWindows;
            builder
                .with_theme(wry::Theme::Dark)
                .with_browser_accelerator_keys(false)
                .with_default_context_menus(false)
        };

        match builder.build_as_child(&window) {
            Ok(webview) => {
                self.window = Some(Arc::clone(&window));
                self.webview = Some(webview);
                self.web_context = Some(context);
                self.fit_webview(window.inner_size());
                if let Some(webview) = &self.webview {
                    let _ = webview.focus();
                }
                self.center_window();
            }
            Err(err) => {
                rfd::MessageDialog::new()
                    .set_title(APP_TITLE)
                    .set_description(format!(
                        "Die Oberfläche konnte nicht gestartet werden. Bitte stelle sicher, dass Microsoft Edge WebView2 installiert ist.\n\nDetails: {err}"
                    ))
                    .set_level(rfd::MessageLevel::Error)
                    .show();
                event_loop.exit();
            }
        }
    }

    fn user_event(&mut self, _event_loop: &ActiveEventLoop, event: UserEvent) {
        match event {
            UserEvent::Bridge(cmd) => self.handle_bridge(cmd),
            UserEvent::DragHover(over) => {
                self.eval(&format!(
                    "window.DKCRNative && window.DKCRNative.receiveDrag({});",
                    if over { "true" } else { "false" }
                ));
            }
            UserEvent::DropFile(path) => self.read_and_send(&path),
            UserEvent::PageLoaded => {
                if let Some(path) = self.pending_open.take() {
                    self.read_and_send(&path);
                }
            }
        }
    }

    fn window_event(&mut self, event_loop: &ActiveEventLoop, _window_id: WindowId, event: WindowEvent) {
        match event {
            WindowEvent::Resized(size) => self.fit_webview(size),
            WindowEvent::ScaleFactorChanged { .. } => {
                if let Some(window) = &self.window {
                    let size = window.inner_size();
                    self.fit_webview(size);
                }
            }
            WindowEvent::CloseRequested => event_loop.exit(),
            _ => {}
        }
    }
}

// ---------------------------------------------------------------------------
// Hilfsfunktionen
// ---------------------------------------------------------------------------

fn read_input_file(path: &Path) -> Result<FilePayload, String> {
    let meta = std::fs::metadata(path).map_err(|err| format!("Die Datei konnte nicht gelesen werden: {err}"))?;
    if !meta.is_file() {
        return Err("Bitte wähle eine Datei aus (keinen Ordner).".into());
    }
    if meta.len() == 0 {
        return Err("Die Datei ist leer.".into());
    }
    if meta.len() > MAX_INPUT_BYTES {
        return Err("Die Datei ist zu groß. Erwartet wird ein Wii-Save (save.bin oder data.bin).".into());
    }
    let bytes = std::fs::read(path).map_err(|err| format!("Die Datei konnte nicht gelesen werden: {err}"))?;
    let name = path
        .file_name()
        .map(|name| name.to_string_lossy().into_owned())
        .unwrap_or_else(|| "Wii-Save".into());
    Ok(FilePayload {
        name,
        data_b64: BASE64.encode(bytes),
    })
}

/// Startgroesse: hoechstens 1180 x 820, auf kleineren oder stark skalierten
/// Bildschirmen aber so, dass Fensterrahmen und Taskleiste Platz haben.
fn initial_inner_size(screen: LogicalSize<f64>) -> LogicalSize<f64> {
    let width = (screen.width - 80.0).clamp(MIN_INNER_WIDTH, DEFAULT_INNER_WIDTH);
    let height = (screen.height - 140.0).clamp(MIN_INNER_HEIGHT, DEFAULT_INNER_HEIGHT);
    LogicalSize::new(width, height)
}

fn webview_data_dir() -> Option<PathBuf> {
    let base = std::env::var_os("LOCALAPPDATA")
        .map(PathBuf::from)
        .or_else(|| std::env::var_os("APPDATA").map(PathBuf::from))?;
    let dir = base.join("DKCR-Save-Konverter").join("WebView2");
    let _ = std::fs::create_dir_all(&dir);
    Some(dir)
}

/// Dateipfad aus der Kommandozeile ("Öffnen mit" / Drag auf die Exe).
fn file_arg() -> Option<PathBuf> {
    let first = std::env::args_os().nth(1)?;
    let text = first.to_string_lossy();
    if text.starts_with('-') {
        return None;
    }
    let path = PathBuf::from(first);
    if path.is_file() {
        Some(path)
    } else {
        None
    }
}

fn main() -> Result<(), Box<dyn std::error::Error>> {
    let event_loop = EventLoop::<UserEvent>::with_user_event().build()?;
    event_loop.set_control_flow(ControlFlow::Wait);
    let proxy = event_loop.create_proxy();
    let mut app = App::new(proxy, file_arg());
    event_loop.run_app(&mut app)?;
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn startgroesse_bleibt_auf_grossen_screens_standard() {
        let s = initial_inner_size(LogicalSize::new(1920.0, 1200.0));
        assert_eq!((s.width, s.height), (1180.0, 820.0));
    }

    #[test]
    fn startgroesse_passt_auf_1366x768() {
        let s = initial_inner_size(LogicalSize::new(1366.0, 768.0));
        assert_eq!((s.width, s.height), (1180.0, 628.0));
    }

    #[test]
    fn startgroesse_passt_bei_150_prozent_auf_1080p() {
        // 1920 x 1080 bei 150 % = 1280 x 720 logische Pixel
        let s = initial_inner_size(LogicalSize::new(1280.0, 720.0));
        assert_eq!((s.width, s.height), (1180.0, 580.0));
    }

    #[test]
    fn startgroesse_faellt_nicht_unter_das_minimum() {
        let s = initial_inner_size(LogicalSize::new(700.0, 600.0));
        assert_eq!((s.width, s.height), (620.0, 520.0));
    }
}

