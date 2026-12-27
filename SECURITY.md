# Sicherheit

Dieses Dokument beschreibt die Sicherheitsüberlegungen für **Nutzer** der App und für
den **Betreiber** des Repositories (Betaben06). Es ist kein Audit und keine Garantie.

Stand: 27.12.2026, Version 1.0.0.

## Melden von Sicherheitslücken

- Bitte melde Sicherheitsprobleme **vertraulich** über GitHub:
  Repository → **Security** → **Report a vulnerability**
  (<https://github.com/Betaben06/dkcr-save-converter/security/advisories/new>).
- Bitte keine öffentlichen Issues mit ausnutzbaren Details, bevor ein Fix da ist.
- Bitte keine echten privaten Saves, Tokens oder persönlichen Daten mitschicken.
  Ein minimales Beispiel oder eine Beschreibung reicht.
- Es gibt keinen Bug-Bounty und keine Zusage zu Antwortzeiten; das ist ein
  kostenloses Fan-Projekt.

## Geltungsbereich

Die App ist ein lokales Offline-Werkzeug ohne Server, Konto, Update-Kanal oder
Telemetrie. Geprüft wird die veröffentlichte Windows-Exe aus diesem Repository
(Version 1.0.x) auf einem aktuellen Windows 10/11 mit der System-WebView2-Runtime.
Nicht im Geltungsbereich: fremde Forks, nachgebaute Exes, andere Betriebssysteme und
Schäden an Switch-/Spielkonsolen-Daten durch falsche Handhabung.

## Nutzerseite: Was die App tut und was nicht

**Netzwerk und Oberfläche**

- Die App enthält keinen HTTP-Client für eigene Anfragen und keine Update-Funktion.
  Alles, was sie anzeigt, ist in die Exe eingebettet.
- Die Oberfläche läuft in einer WebView2 mit eigenem Protokoll `dkcr://localhost/`.
  Der Handler liefert nur eine feste Whitelist eingebauter Dateien aus (HTML, CSS,
  JS, SVG, Icon, Schriften); Pfade aus der Anfrage werden nie auf das Dateisystem
  abgebildet.
- Die HTML-Antwort setzt eine strenge CSP:
  `default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:;
  font-src 'self'; connect-src 'none'; base-uri 'none'; form-action 'none';
  frame-ancestors 'none'`. Damit sind Netzwerkverbindungen, Inline-Skripte, Frames
  und Formulare blockiert.
- Navigation ist nur auf `dkcr://localhost/` bzw. `http://dkcr.localhost/` erlaubt,
  neue Fenster werden abgelehnt, Kontextmenüs und Browser-Tastenkürzel sind in der
  WebView2 ausgeschaltet.
- Der einzige externe Aufruf ist der GitHub-Button: Er öffnet die fest eingebaute
  Adresse `https://github.com/Betaben06/dkcr-save-converter` über
  `rundll32.exe url.dll,FileProtocolHandler`. Die Adresse kommt nicht aus der
  Oberfläche.
- WebView2 legt ihren Cache unter `%LOCALAPPDATA%\DKCR-Save-Konverter\WebView2` an.
  Die App installiert nichts und legt keine Autostart- oder Registry-Einträge an.

**Dateien und Eingaben**

- Die App liest ausschließlich die Datei, die du auswählst, ins Fenster ziehst oder
  als Kommandozeilen-Argument übergibst. Andere Dateien werden nicht gelesen.
- Eingaben sind auf 4 MB begrenzt. Die App prüft Größe und Format:
  `save.bin` (81.920 Byte), `data.bin` (144.640 Byte, Wii-Bk-Container) oder zeigt
  eine Fehlermeldung.
- Save-Daten werden als Byte-Arrays und Zahlen gelesen (DataView/Uint8Array). Es gibt
  kein `eval`, kein Nachladen von Code aus Saves und keine Ausführung von Inhalten
  aus der Datei.
- Vor dem Speichern prüft die native Seite, dass die Daten aus der Oberfläche genau
  7.603 Byte lang sind und mit `DHKD` beginnen. Andere Daten werden nicht
  geschrieben.
- Gespeichert wird nur nach Klick auf „speichern“ über den nativen
  Windows-Speichern-Dialog. Die App schreibt keine Spielstände, Spielordner oder
  Konfigurationen und ändert keine Originale. „Ordner öffnen“ startet den Explorer
  nur für den zuletzt von der App gespeicherten Pfad.
- Die Exe fordert keine Admin-Rechte an (Manifest `asInvoker`). Sie ist portabel und
  kopiert sich nicht selbst.
- Nachrichten zwischen Oberfläche und Windows-Teil sind eine feste JSON-Befehlsliste
  (`pick_file`, `save_file`, `reveal_saved`, `toggle_fullscreen`, `set_fullscreen`,
  `open_github`); unbekannte Befehle werden ignoriert.

**Grenzen und Restrisiken**

- **Keine Signatur:** Die Exe ist nicht digital signiert. SmartScreen kann
  „Unbekannter Herausgeber“ anzeigen. Das ist kein Virenfund, aber ein Grund,
  die SHA-256-Prüfsumme aus `SHA256SUMS.txt` zu vergleichen und nur die offiziellen
  Release-Dateien zu starten.
- **WebView2:** Die Oberfläche nutzt den System-Runtime von Microsoft Edge WebView2.
  Dessen Sicherheit hängt von den Windows-Updates ab. Fehlt der Runtime, zeigt die
  App eine Meldung und beendet sich.
- **Fremde Saves:** Die App führt zwar keinen Save-Code aus, ein manipulierter Save
  kann aber im Spiel (Switch oder PC-Port) zu unerwartetem Verhalten führen. Lade
  nur Saves aus Quellen, denen du traust, und mache vor dem Einspielen ein Backup.
- **Rechtliches:** Nutze nur Backups von Spielen, die dir gehören. Die App umgeht
  keinen Kopierschutz; sie liest `data.bin` mit dem öffentlichen Wii-SD-Schlüssel.
- **Keine Gewährleistung:** Es gibt keinen Test auf einer echten Switch. Nutzung auf
  eigenes Risiko (MIT-Lizenz).

**Was du als Nutzer tun solltest**

1. Nur von der GitHub-Release-Seite herunterladen.
2. `Get-FileHash .\DKCR-Save-Konverter.exe -Algorithm SHA256` mit `SHA256SUMS.txt`
   vergleichen.
3. Vor dem Ersetzen von `slot_0.dat` ein Backup des Switch-Saves mit
   Checkpoint/JKSV machen und die alte Datei umbenennen.
4. Die Exe nicht in einen von der Switch beschreibbaren Ordner legen und nicht mit
   Admin-Rechten starten (braucht sie nicht).
5. Bei unerwartetem Verhalten (z. B. Netzwerkzugriff im Firewall-Log) die App
   schließen und ein Issue ohne private Daten melden.

## Betreiberseite: Repository und Release

**Was nicht veröffentlicht wird**

- Keine privaten Saves (insbesondere nicht der eigene Dolphin-Save), keine
  Test-Samples, keine Ausgaben (`output/`), keine Referenz-/Dekompilierungsdaten
  (`reference/`), keine Build-Artefakte (`app/target/`, `dist/`), keine Analyse-
  Skripte mit lokalen Pfaden. Das regelt `.gitignore`.
- Keine Tokens, Passwörter, Zugangsdaten, E-Mail-Adressen Dritter oder persönlichen
  Pfade im Code, in `.git/config` (die Remote-URL enthält kein Token), in Issues
  oder in Release-Notizen. Der GitHub-Token wird nur lokal aus dem Credential-Store
  gelesen und nie ausgegeben oder committed.
- Keine Spiel-Dateien (ROMs, Saves, Grafiken, Musik) und keine offiziellen
  Donkey-Kong-Bilder. Die Illustrationen sind eigene SVGs.
- Schriften nur unter SIL OFL mit beiliegenden Lizenztexten (`app/web/fonts/`).

**Prüfungen vor einem Release**

- Quellcode lesen und `cargo build --release` ohne Warnungen bauen.
- Tests: `cargo test --release` (Startgröße); `py -3 dkcr_save.py selftest` (braucht
  die Beispiel-Saves in `samples/`, die nicht im Repository sind – ohne sie Exit-Code 2);
  `node tools/verify_public_saves.mjs` mit öffentlichen Saves (JS- und Python-Ausgabe
  müssen bytegleich sein); App mit Datei-Argument, Öffnen-Dialog, Speichern-Dialog,
  Tastenkürzeln, Fehlerfällen (HD-/3DS-Datei), Vollbild und mehreren Fenstergrößen prüfen.
- Abhängigkeiten: `Cargo.lock` gegen OSV prüfen (siehe Ergebnis unten).
- Release-Exe mit Windows Defender scannen (siehe Ergebnis unten).
- Release-Assets mit `SHA256SUMS.txt` veröffentlichen; die Exe bleibt unverändert
  die lokal gebaute Datei.

**Abhängigkeiten (OSV, 27.12.2026)**

- 359 crates.io-Pakete aus `Cargo.lock` per OSV-API abgefragt.
- Ergebnis: **0 bekannte Sicherheitslücken**, aber **1 informativer Eintrag**
  (unmaintained, kein Schweregrad, kein Patch nötig): **RUSTSEC-2026-0192** –
  `ttf-parser` 0.25.1 ist nicht mehr gepflegt („unmaintained“, keine bekannte Lücke). Der Pfad ist
  `winit 0.30.13 → sctk-adwaita 0.10.1 → ab_glyph 0.2.33 → owned_ttf_parser 0.25.3
  → ttf-parser 0.25.1` und wird nur für Linux/Wayland gebraucht; im Windows-Build
  wird das Paket nicht kompiliert (`cargo tree -i ttf-parser` unter Windows: leer).
  Beim nächsten `winit`-Update verschwindet es voraussichtlich.
- Die Python-Seite nutzt nur die Standardbibliothek; für `data.bin` im CLI zusätzlich
  das System-`openssl`. Keine `pip`-Pakete nötig.

**Windows-Defender-Scan (27.12.2026)**

- `MpCmdRun.exe -Scan -ScanType 3 -File app\target\release\DKCR-Save-Konverter.exe
  -DisableRemediation`
- Defender aktiv, Echtzeitschutz an, Signaturen 1.467.199.0 (27.12.2026 08:13).
- Ergebnis: **keine Funde** („found no threats“, Exit-Code 0, 0 Threat-Detections
  für die Exe).
- Das ist eine lokale Momentaufnahme. Es gibt keine Garantie, dass andere Scanner
  oder spätere Signaturen anschlagen. Wer die Exe nicht selbst bauen will, muss der
  Release-Seite und der Prüfsumme vertrauen.

**Bekannte Einschränkungen**

- Keine Code-Signatur (Kosten), daher mögliche SmartScreen-Warnung.
- Kein CI/CD und keine reproduzierbaren Builds: Die Exe wird lokal gebaut; der
  Quellcode ist einsehbar, aber der Build ist nicht bitgenau nachprüfbar.
- Die Veröffentlichung auf GitHub erfolgt über einen lokal gespeicherten Token mit
  Schreibrechten; wer Zugriff auf diesen PC erlangt, könnte Releases verändern.
  Deshalb: Token mit minimal nötigen Rechten, 2FA auf dem GitHub-Konto, keine
  Secrets im Repository.
- Dieses Tool und diese Datei wurden größtenteils mit KI (Freebuff) erstellt und vom
  Autor geprüft. Fehler sind möglich; Meldungen sind willkommen.
