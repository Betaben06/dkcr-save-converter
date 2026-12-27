fn main() {
    println!("cargo:rerun-if-changed=assets/icon.ico");
    println!("cargo:rerun-if-changed=build.rs");
    println!("cargo:rerun-if-changed=web/index.html");
    println!("cargo:rerun-if-changed=web/style.css");
    println!("cargo:rerun-if-changed=web/app.js");
    println!("cargo:rerun-if-changed=web/converter.js");
    println!("cargo:rerun-if-changed=web/hero.svg");
    println!("cargo:rerun-if-changed=web/icon.svg");
    println!("cargo:rerun-if-changed=web/pattern.svg");

    #[cfg(target_os = "windows")]
    {
        let mut res = winresource::WindowsResource::new();
        res.set_icon("assets/icon.ico");
        res.set_language(0x0407);
        res.set("ProductName", "DKCR Save-Konverter");
        res.set("FileDescription", "Wii- zu Switch-HD-Save-Konverter fuer Donkey Kong Country Returns HD");
        res.set("CompanyName", "Betaben06");
        res.set("LegalCopyright", "Fan-Projekt, kostenlos. Keine Verbindung zu Nintendo.");
        res.set("OriginalFilename", "DKCR-Save-Konverter.exe");
        res.set("InternalName", "DKCR-Save-Konverter");
        res.set("ProductVersion", "1.0.0");
        res.set("FileVersion", "1.0.0");
        res.set_manifest(
            r#"<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<assembly xmlns="urn:schemas-microsoft-com:asm.v1" manifestVersion="1.0">
  <assemblyIdentity version="1.0.0.0" processorArchitecture="*" name="Betaben06.DKCRSaveKonverter" type="win32"/>
  <description>DKCR Save-Konverter</description>
  <trustInfo xmlns="urn:schemas-microsoft-com:asm.v3">
    <security>
      <requestedPrivileges>
        <requestedExecutionLevel level="asInvoker" uiAccess="false"/>
      </requestedPrivileges>
    </security>
  </trustInfo>
  <application xmlns="urn:schemas-microsoft-com:asm.v3">
    <windowsSettings>
      <dpiAwareness xmlns="http://schemas.microsoft.com/SMI/2016/WindowsSettings">PerMonitorV2</dpiAwareness>
      <longPathAware xmlns="http://schemas.microsoft.com/SMI/2016/WindowsSettings">true</longPathAware>
    </windowsSettings>
  </application>
  <compatibility xmlns="urn:schemas-microsoft-com:compatibility.v1">
    <application>
      <supportedOS Id="{8e0f7a12-bfb3-4fe8-b9a5-48fd50a15a9a}"/>
    </application>
  </compatibility>
</assembly>"#,
        );
        res.compile()
            .expect("Windows-Ressourcen konnten nicht kompiliert werden");
    }
}
