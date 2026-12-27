# DKCR Save-Konverter

Wandelt Wii-Spielstände von **Donkey Kong Country Returns** in Switch-HD-Spielstände
für **Donkey Kong Country Returns HD** um: aus `save.bin` (Dolphin) oder `data.bin`
(Wii-SD-Karte) wird eine fertige `slot_0.dat` (7.603 Byte, HD v2).

Dazu gibt es die fertige Windows-App mit Oberfläche, den Python-Konverter für die
Kommandozeile (auch 3DS → HD) und eine Offline-HTML-Version.

![Ergebnisansicht der App](docs/screenshots/ergebnis.jpg)

## Download und Start

- **Release:** [v1.0.0 auf GitHub](https://github.com/Betaben06/dkcr-save-converter/releases/latest)
- **Dateien:** `DKCR-Save-Konverter.exe` (portabel, ca. 1,3 MB) und
  `DKCR-Save-Konverter-v1.0.0-win64.zip` (Exe, README, LICENSE, NOTICE, SECURITY, Screenshots)
- **System:** Windows 10/11 (64 Bit) mit **Microsoft Edge WebView2 Runtime**
  (auf Windows 11 und den meisten Windows-10-PCs schon vorhanden; die App nutzt den
  System-Runtime, sie bringt keinen eigenen Browser mit)
- **Installation:** keine. Die Exe starten oder in einen Ordner deiner Wahl legen.
- **Prüfsumme:** Im Release liegt `SHA256SUMS.txt`. Vergleiche sie vor dem ersten
  Start:

  ```powershell
  Get-FileHash .\DKCR-Save-Konverter.exe -Algorithm SHA256
  ```

  Der Hash muss Zeile für Zeile mit `SHA256SUMS.txt` übereinstimmen.
- **Windows-Warnung:** Die Exe hat keine digitale Signatur (Zertifikate kosten Geld).
  SmartScreen kann deshalb „Unbekannter Herausgeber“ anzeigen. Starte die App nur,
  wenn der Hash passt. Wie du die Warnung einordnest, steht in [SECURITY.md](SECURITY.md).

## So funktioniert die App

1. **Wii-Save wählen:** auf „Save hier ablegen“ klicken, die Datei ins Fenster ziehen
   oder die Exe mit der Datei als Argument starten („Öffnen mit“).
2. **Prüfen und umwandeln:** Die App erkennt `save.bin` (81.920 Byte) und `data.bin`
   (144.640 Byte) selbst, entschlüsselt `data.bin` und zeigt Fortschritt, Spielzeit,
   Puzzleteile, KONG-Buchstaben, „Alles gefunden“-Level und Galerie-Extras an.
3. **Speichern:** „slot_0.dat speichern“ öffnet den Windows-Speichern-Dialog. Danach
   zeigt die App Pfad und SHA-256 an; „Ordner öffnen“ markiert die Datei im Explorer.

**Wohin mit `slot_0.dat`?**

- **Switch:** mit Checkpoint oder JKSV sichern, dann im gesicherten Ordner `save_0`
  die alte `slot_0.dat` umbenennen und die neue hineinlegen. Danach mit demselben
  Tool zurückspielen.
- **PC-Port Unbarreled:** nach `Unbarreled/save/save_0/slot_0.dat` kopieren.

**Immer zuerst ein Backup des Switch-Saves machen.** Die App ändert selbst keine
Spielstände, sie schreibt nur die neue Datei an den Ort aus dem Speichern-Dialog.

### Bedienung und Fenster

| Aktion | Taste / Eingabe |
| --- | --- |
| Datei auswählen | Klick auf die Ablagefläche, `Strg+O` oder Datei ins Fenster ziehen |
| Umwandeln | passiert automatisch nach der Auswahl |
| `slot_0.dat` speichern | Button oder `Strg+S` nach der Umwandlung |
| Vollbild an/aus | `F11` oder Button oben rechts |
| Vollbild beenden | `Esc` |

Das Fenster startet mit 1180 × 820 Pixeln, ist frei skalierbar (ab 620 × 520) und
lässt sich randlos im Vollbild nutzen. Auf kleineren oder stark skalierten Bildschirmen
startet es automatisch kleiner (Bildschirmgröße minus Rand, mindestens 620 × 520),
damit Fensterrahmen und Taskleiste Platz haben. Geprüft wurden 660 × 600 (schmal/hoch),
920 × 1000, 1180 × 820, 1500 × 660 (breit) und 1920 × 1200 (Vollbild): In allen
Größen bleibt das Layout ohne horizontales Scrollen nutzbar. Die Oberfläche ist auf
Deutsch, die Fenstergröße wird nicht gespeichert.

| Gespeichert | Vollbild |
| --- | --- |
| ![Gespeicherte Datei](docs/screenshots/gespeichert.jpg) | ![Vollbild](docs/screenshots/vollbild.jpg) |

### Was übernommen wird

- **Level und Areale:** erledigte und freigeschaltete Level, Spiegelmodus,
  Puzzleteile, KONG-Buchstaben, Bestzeiten und Zeitrennen-Medaillen (Gold/Silber)
- **Kopfwerte:** Fortschritt, Spiegel-Fortschritt, alle KONG-Buchstaben, alle
  Puzzleteile, Medaillenstand und „Spiel durchgespielt“
- **Inventar und Start:** Bananen, Münzen, Leben, Startbereich und Extra-Typ,
  Spielzeit in Sekunden
- **Galerie und Schlüssel:** nur bei komplett durchgespieltem Wii-Save mit allen
  Puzzleteilen; dann werden 81 Galerie-Extras und die Schlüssel gesetzt

### Grenzen (ehrlich)

- **Welt 9 (Wolken) und Goldener Tempel** gibt es auf der Wii nicht. Nur bei einem
  komplett durchgespielten Wii-Save gelten diese Areale als geschafft – ohne
  Puzzleteile, Bestzeiten und Medaillen. Der Medaillenstand ist deshalb nach der
  Umwandlung meist `-1`, auch wenn alle Wii-Zeiten Gold waren.
- **Teil-Saves** bekommen keine Galerie-Extras und keine Schlüssel, weil dieser
  Bereich des Wii-Saves nicht entschlüsselt ist. SuperGuide-Zähler, Turbo-Fortschritt
  und Shop-Bestände stehen nicht im Wii-Save und starten mit Standardwerten.
- **Startkarte:** Die Weltkarte öffnet in Welt 1 bei Level 1-1 (Wert aus der
  Vorlage), nicht am zuletzt gespielten Ort. Der Fortschritt selbst bleibt überall
  erhalten.
- **Nur Wii → Switch HD:** Die App liest weder 3DS-Saves noch Switch-HD-Saves als
  Eingabe; sie zeigt eine klare Fehlermeldung. 3DS → HD kann nur der Python-Konverter
  (siehe unten).

Die genaue Formatbeschreibung und alle Regeln stehen in der alten Entwickler-Doku
unten unter [Format und Regeln](#format-und-regeln).

## Getestet

### Öffentliche Wii-Saves

Getestet wurden **11 öffentliche Wii-Dateien** (10 unterschiedliche Spielstände;
GameFAQs-Save 21329 lag als `save.bin` und als `data.bin` vor) von GameFAQs und
WiiSave.com (Spiegel: MarioCube). Alle wurden mit der App-Logik (JavaScript) und dem
Python-Konverter umgewandelt: **Die Ausgaben sind bei allen 11 Dateien bytegleich.**
Zusammen mit einem eigenen PAL-Teil-Save aus Dolphin sind es 12 Dateien mit
bytegleicher Ausgabe.

| Datei | Quelle | Level (normal / Spiegel) | Puzzleteile | KONG / Alles | Galerie | Spielzeit | Geschafft |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `wii_21329_save.bin` (81.920 B) | GameFAQs 21329 (als `save.bin`) | 79 / 1 | 371 | 54 / 72 | 81 | 7,55 h | ja |
| `wii_gf_21329.bin` (144.640 B) | GameFAQs 21329 (`data.bin`) | 79 / 1 | 371 | 54 / 72 | 81 | 7,55 h | ja |
| `wii_gf_21351.bin` (144.640 B) | GameFAQs 21351 | 79 / 79 | 371 | 54 / 72 | 81 | 8,05 h | ja |
| `wii_gf_21454.bin` (144.640 B) | GameFAQs 21454 | 79 / 79 | 371 | 54 / 72 | 81 | 8,42 h | ja |
| `wii_gf_21459.bin` (144.640 B) | GameFAQs 21459 | 79 / 79 | 371 | 54 / 72 | 81 | 8,39 h | ja |
| `SF8P/data.bin` (144.640 B) | WiiSave.com: Jonez33 – 100 % DKCR PAL Save | 79 / 0 | 371 | 54 / 72 | 81 | 7,49 h | ja |
| `wii_usa_world1_data.bin` | WiiSave.com: dsixlnintendo – World 1 Complete | 8 / 0 | 0 | 9 / 1 | 0 | 4,53 h | nein |
| `wii_usa_world2_data.bin` | WiiSave.com: dsixlnintendo – World 2 Complete | 17 / 0 | 0 | 19 / 2 | 0 | 5,29 h | nein |
| `wii_usa_world3_data.bin` | WiiSave.com: dsixlnintendo – World 3 Complete | 25 / 0 | 0 | 28 / 3 | 0 | 5,71 h | nein |
| `wii_usa_world4_data.bin` | WiiSave.com: dsixlnintendo – World 4 Complete | 32 / 0 | 0 | 36 / 4 | 0 | 5,90 h | nein |
| `wii_usa_world5_data.bin` | WiiSave.com: dsixlnintendo – World 5 Complete | 42 / 0 | 0 | 47 / 5 | 0 | 6,13 h | nein |

**Quellen:**

- GameFAQs: <https://gamefaqs.gamespot.com/wii/997764-donkey-kong-country-returns/saves>
  (Spiegel: <https://repo.mariocube.com/Wii/Wii%20Saves/GameFAQs/997764-donkey-kong-country-returns/>)
- WiiSave.com auf MarioCube:
  <https://repo.mariocube.com/Wii/Wii%20Saves/WiiSave.com/Donkey%20Kong%20Country%20Returns/>
- Jonez33 PAL: <https://repo.mariocube.com/Wii/Wii%20Saves/WiiSave.com/Donkey%20Kong%20Country%20Returns/Europe%20-%20Jonez33%20-%20100%25%20DKCR%20PAL%20Save/>

Weitere Downloads mit denselben Spielständen (davincentcode 200 % plus Gold,
Brewology EU 522602, dsixlnintendo World 2/4, „matt“ USA/EU) hatten identische
SHA-256-Hashes und lieferten dieselben Ausgaben. Sie sind hier nicht doppelt
aufgeführt.

**Eigener Teil-Save (nicht öffentlich):** Ein PAL-Save aus Dolphin (23 Level,
85 Puzzleteile, 13 Level mit allen KONG-Buchstaben, 8 Level mit allen Teilen,
0 Extras, 6,65 h) ergibt dieselbe Ausgabe wie der Python-Konverter. Die Datei und
ihr Hash sind nicht im Repository.

<details>
<summary>Vollständige SHA-256-Hashes der Testdateien (Eingabe und Ausgabe)</summary>

| Datei | SHA-256 Eingabe | SHA-256 Ausgabe (`slot_0.dat`) |
| --- | --- | --- |
| `wii_21329_save.bin` | `9006bef10dfdc77c951669ff78aad3b766764fed45ff2bddb11e2ab1e81f286e` | `d7b7ed2e7dc9d571ac3fc0585cd66bbb898cfad0557add8ba40e265196c27d1b` |
| `wii_gf_21329.bin` | `2ec1508d16ee551e1eeb5ed270526873d01be4c62287559be6d5e0db4483c470` | `d7b7ed2e7dc9d571ac3fc0585cd66bbb898cfad0557add8ba40e265196c27d1b` |
| `wii_gf_21351.bin` | `4ce5755f08c6a669bb48bf6b246215437c42ac3eef219e3ce81bf1ce069cc1e3` | `41042ce9fbecd9cfd5df1e7a96d67f58213d36bb94b2713a0e1c956970e8f4e4` |
| `wii_gf_21454.bin` | `066d709e03fb3bcf8d098c6369378e440fcb3946d3dd019d58ed927839370ca3` | `1f4b7ba48edb04f9f42f82547d9d11eddcb9c5cb7fce1d664c1741dfcd55f809` |
| `wii_gf_21459.bin` | `d3c8c877db55a10b2bb4671d3657769bce695fa0dada6d0afcba11a91e9d1324` | `e76a8a02f8269a22e0f372ead9795b973551b846206c41b6852f2959b698b22a` |
| `SF8P/data.bin` (Jonez33) | `6e7eefa756093465fa6108fa27d42b60e920bc978997587900f87e142a73da58` | `d34a99985cd8aa3be687920253d1dd186bc5f21e680c58a3a3e504e808aa3a44` |
| `wii_usa_world1_data.bin` | `f06d7da37641f730b78c11d62baea1b1ae243e2f90c1601b0d7867490b332433` | `376b2ff12fda5ad9a3aedcfe07cabd26bd3d397a3f82b2b2b4cdac62fb214d20` |
| `wii_usa_world2_data.bin` | `69dcf18fa7f789d2f22c7c364995c20f5b59fa59aba5a39cac30bbf624bf2ee3` | `1eafcc512cf5331c65a1c038725d2ecc3564833aa730138c316618b4180f7419` |
| `wii_usa_world3_data.bin` | `140ec8a44135b17a04d0b3d802781827f25eeb68b6858ec337b5ce55d65014c9` | `08f177afbb6f583021657e3ac32a454b582b11bcf001ceb36d0a52a08eed03a6` |
| `wii_usa_world4_data.bin` | `05baf02f4459141c56dddd70ffcb4644d7ccc62aa74eb44b322146ac6a46bf1e` | `8a72ef4c5a18e9c060d0179eb957fd91570ade40a97e20a5a988f795fa6cc006` |
| `wii_usa_world5_data.bin` | `3a49710bba537cf7a789a3b1bb1eff3780503146626036ac3db85cf4d79563b8` | `a91cbc3bb7346c5d31a1dd1d6e4f27146d3cd0dcba26407a01af19123c0d208a` |

</details>

### Mit der fertigen Exe geprüft

- **Start mit Datei-Argument:** `wii_gf_21454.bin` wird geladen und automatisch
  umgewandelt (79/79 Level, 8,42 h, Ausgabe `1f4b7ba4…f809`). Mit der Release-Exe
  zusätzlich `wii_gf_21351.bin` (79/79 Level, 8,05 h, Ausgabe `41042ce9…f4e4`) und
  `wii_gf_21454.bin` geprüft.
- **Jonez33 PAL 100 %:** `data.bin` wird geladen (79 Level, 7,49 h, 371 Teile,
  54 KONG, 72 Alles, 81/81 Extras, Ausgabe `d34a9998…3a44`).
- **Teil-Save:** `wii_usa_world1_data.bin` wird geladen (8 Level, 4,53 h,
  Ausgabe `376b2ff1…4d20`).
- **Nativer Öffnen-Dialog:** „Wii-Save auswählen“ öffnet sich; eine gewählte
  Switch-HD-Datei wird mit „Die Datei ist schon ein Switch-HD-Save.“ abgelehnt.
- **3DS-Datei als Eingabe:** wird mit „Unbekannte Datei (8960 Byte) …“ abgelehnt.
- **Nativer Speichern-Dialog:** Klick auf „slot_0.dat speichern“, gespeichert nach
  `C:\Users\Public\Documents\DKCR-Slot_0.dat` (Testdatei danach gelöscht) → 7.603 Byte,
  SHA-256 `1f4b7ba48edb04f9f42f82547d9d11eddcb9c5cb7fce1d664c1741dfcd55f809`
  (identisch mit der Referenzausgabe); die App zeigt Pfad und Hash, der Button
  „Ordner öffnen“ wird eingeblendet. Der Screenshot oben zeigt diesen Lauf.
- **Tastenkürzel:** `Strg+O` öffnet den Dialog „Wii-Save auswählen“, `Strg+S` öffnet
  „slot_0.dat speichern“ (beide mit „Abbrechen“ geschlossen).
- **Vollbild:** `F11` → randloses Vollbild 1920 × 1200, Button wechselt auf
  „Fenster“; `Esc` → zurück auf 1180 × 820, zentriert.
- **Größen:** 920 × 1000, 1500 × 660 und 660 × 600 per `MoveWindow` gesetzt; kein
  horizontales Scrollen, Bedienelemente bleiben sichtbar.
- **Startgröße:** Unit-Tests (`cargo test --release`) für 1920 × 1200 (bleibt
  1180 × 820), 1366 × 768 (1180 × 628), 1280 × 720 logisch / 150 % auf 1080p
  (1180 × 580) und Minimum 620 × 520; 4 Tests bestanden.

### Was nicht getestet wurde

- **Echte Switch:** Auf einer Switch wurde nichts eingespielt. Bitte vorher ein
  Backup machen und die Datei zuerst mit Checkpoint/JKSV sichern.
- **PC-Port Unbarreled:** Frühere Tests mit einer Kopie über `LARECOMP_SAVE_DIR`
  (nie der echte Save) zeigten: HD-Beispielsave und konvertierter Wii-Save laden;
  der Teil-Save lädt und zeigt „4-5 29%“, die Weltkarte startet bei 1-1. Das Spiel
  schreibt beim Laden selbst einige Felder neu, danach weichen 0 Level von der
  Umwandlung ab. Details im alten Abschnitt [Getestet / nicht getestet](#alter-teststand).
- **Kleine Bildschirme / hohe Skalierung:** Die Startgröße ist per Unit-Test
  abgesichert, die App lief aber nicht auf einem echten 768p-Display oder mit
  150 % Windows-Skalierung.
- **Nicht separat ausgelöst:** natives Drag & Drop ins Fenster, der Button
  „Ordner öffnen“ und der GitHub-Button. Der Code ist vorhanden, diese Wege wurden
  in der Exe aber nicht real durchgeklickt.
- **Echtes Handy:** Die Offline-HTML wurde nur in Edge in Handy- und Desktop-Größe
  getestet, nicht auf einem echten Smartphone.
- **Andere Systeme:** Es gibt nur einen Windows-Build; macOS/Linux wurden nicht
  gebaut oder getestet.
- **Online-Sample-Suche:** Weitere Quellen (Brewology US, TechGame, Feudjey) waren
  nicht erreichbar oder lieferten Duplikate; ein RAR-Archiv ohne Entpacker blieb
  offen.

Die Tests lassen sich mit eigenen Dateien wiederholen:

```bash
node tools/verify_public_saves.mjs datei1.bin datei2.bin ...
py -3 dkcr_save.py selftest
```

`verify_public_saves.mjs` wandelt jede Datei mit dem JavaScript-Kern (wie in der App)
und mit `dkcr_save.py` um und meldet nur dann `OK`, wenn beide Ausgaben bytegleich sind.
`dkcr_save.py selftest` braucht die Beispiel-Saves in `samples/` (nicht im Repository:
`3ds_200`, `3ds_jksv`, `hd200`, `hd300`, `wii_gf_21454.bin`, `wii_21329_save.bin`).
Fehlen sie, bricht der Test mit Exit-Code 2 und einer Liste der fehlenden Dateien ab.

## Sicherheit

Diese App ist ein lokales Offline-Werkzeug. Sie hat keinen Server, kein Konto, keine
Telemetrie, keine Update-Funktion und keine Netzwerk-Schnittstelle. Ausführliche
Hinweise für Nutzer und für mich als Betreiber stehen in **[SECURITY.md](SECURITY.md)**.

**Kurz für Nutzer:**

- Die App liest nur die Datei, die du auswählst oder ins Fenster ziehst (maximal
  4 MB), und prüft Größe und Format, bevor sie umwandelt.
- Saves werden als reine Zahlen gelesen, nie als Code ausgeführt.
- Gespeichert wird nur nach deinem Klick über den Windows-Speichern-Dialog. Die App
  schreibt keine Spielordner, keine Registry und keinen Autostart.
- Die WebView2 lädt nur fest eingebaute Dateien (`dkcr://localhost/…`), darf keine
  Verbindungen nach außen aufbauen (CSP `connect-src 'none'`), öffnet keine neuen
  Fenster und folgt keinen fremden Links. Kontextmenüs und Browser-Tastenkürzel sind
  aus.
- Die Exe läuft ohne Admin-Rechte (`asInvoker`), ist portabel und legt nur ihren
  WebView2-Cache unter `%LOCALAPPDATA%\DKCR-Save-Konverter\WebView2` an.
- Die Exe ist **nicht signiert**. Deshalb kann SmartScreen warnen. Prüfe die
  SHA-256-Prüfsumme aus dem Release und lade nur von der GitHub-Release-Seite.
- **Windows Defender:** Die Release-Exe wurde am 27.12.2026 mit aktivem Echtzeitschutz
  (Signaturen 1.467.199.0) gescannt: **keine Funde** (`MpCmdRun.exe -Scan -ScanType 3
  -File …`, Exit-Code 0). Das ist eine Momentaufnahme und keine Garantie für andere
  Virenscanner oder künftige Signaturen.

**Kurz für den Betreiber (mich):**

- Im Repository liegen keine privaten Saves, keine Test-Samples, keine Ausgaben,
  keine Referenzdateien und keine Build-Artefakte (siehe `.gitignore`).
- Zugangs-Token, Passwörter und lokale Pfade stehen nicht im Code oder in den Docs.
- Abhängigkeiten: 359 crates.io-Pakete in `Cargo.lock`, per OSV abgefragt. Ergebnis:
  0 bekannte Sicherheitslücken, 1 informativer Eintrag zu einem nicht mehr gepflegten
  Paket (`ttf-parser` über `winit`/`sctk-adwaita`, nur für Linux-Wayland, wird unter
  Windows nicht kompiliert). Details in [SECURITY.md](SECURITY.md).
- Releases werden lokal aus dem Quellcode gebaut, mit Windows Defender gescannt und
  mit `SHA256SUMS.txt` veröffentlicht.

## KI-Disclaimer

**Dieses Tool wurde größtenteils mit KI geschrieben.** Die Windows-App, die
Oberfläche, die Konverter-Logik, die Tests und diese README wurden überwiegend mit
KI (Freebuff) erstellt und vom Autor geprüft. KI kann Fehler machen. Nutzung auf
eigenes Risiko, ohne Gewährleistung. Wer die Datei auf die Switch spielt, sollte
vorher ein Backup machen und die Ergebnisse selbst prüfen.

## Bilder, Rechte und Lizenz

- **Eigene Motive:** Die Dschungel-, Fass- und Frucht-Illustrationen in `hero.svg`,
  `icon.svg` und im App-Icon sind eigene Vektorzeichnungen im Stil der
  DKCR-Farbpalette (Tannengrün, Bananengelb, Rot, Creme, Holzbraun). Es sind
  **keine offiziellen Donkey-Kong-Bilder oder Figuren** eingebettet; der
  KI-Bildgenerator war nicht erreichbar, deshalb sind es handgezeichnete SVGs.
- **Schriften:** Lilita One und Nunito, SIL Open Font License; Lizenzen liegen in
  `app/web/fonts/OFL-*.txt`.
- **Fan-Projekt:** kostenlos, kein Verkauf, keine Werbung, keine Verbindung zu
  Nintendo. „Donkey Kong Country Returns“ ist ein Markenzeichen von Nintendo.
- **Lizenz:** MIT, siehe [LICENSE](LICENSE); Hinweise zu Fan-Projekt, Schriften und
  KI stehen in [NOTICE.md](NOTICE.md). Im Repository sind keine Spiel-Dateien
  (ROMs, Saves, Spielgrafiken) enthalten. Die Umwandlung arbeitet nur mit den
  Dateien, die du selbst auswählst.
- **Wii `data.bin`:** Die Entschlüsselung nutzt den öffentlichen Wii-SD-Schlüssel
  (`SD_KEY`/`SD_IV`) nur zum Lesen des `data.bin`-Containers. Nutze nur Backups von
  Spielen, die dir gehören.

## Format und Regeln

### Formate

- **Eingabe App:** Wii `save.bin` (81.920 Byte) oder Wii `data.bin` (144.640 Byte)
- **Ausgabe App:** Switch HD `slot_0.dat` (7.603 Byte, HD v2) mit `DHKD`-Kopf
- **3DS `slot0.dat`** (8.960 Byte) → HD v1 (7.531 Byte) oder v2 (7.603 Byte):
  nur im Python-Konverter (`dkcr_save.py convert … --version 2`)
- HD-Dateien sind 7.531 Byte (v1) oder 7.603 Byte (v2), Magic `DHKD`, ohne Prüfsumme;
  die letzten Bytes sind in allen Mustern konstant (`00 ad 2b`)

### Wii → HD

Der Wii-Save hat drei Slots (je `0x644D` Byte). Als Aktivslot gilt der Slot mit
`GMST` (erkannt wird Slot 1–3 automatisch). Im Slot: Kopf `0x1317` Byte, `GMST` ab
`0x1317`, `OPTN` ab `0x13DB`, 83 Rekorde (je 172 Byte) ab `0x1444`. `rec0` ist der
Spieler, `rec46`/`rec67` sind leer, `rec1..rec82` sind 80 Level.

**Level-Rekorde** (Bits 0..55 der ersten 7 Byte, MSB-first):

- Bits 0..8 = Puzzleteile 1..9 → `pickups_saved[0..8]` (+ Slot 9 = 0)
- Bits 10..41 = Bestzeit (Big-Endian-Float in Sekunden), Bits 47/48 = Zeit-Flags →
  `best_time`, Medaille 3 wenn Bit 47, sonst 2; ohne Zeit 0 / −1
- Flags: `AreaUnlocked` (2) = Bit 49, `AreaCompleted` (0) = Bit 50,
  `AllPickupsAcquired` (7) = Bit 51, `AllKongLettersAcquired` (8) = Bit 52,
  `Revealed` (3) = Bit 54, `MirrorModeCompleted` (10) = Bit 55,
  `AllMirrorKongLettersAcquired` (9) = Bit 52 UND Bit 55
- `AreaRecentlyCompleted` (1), `SuperGuideUsed` (5), `SuperGuideDeathCount` (6) = 0
- Feste Level-Eigenschaften (Flags 4, 11, 12, 13, 14) und `active_bits` kommen aus
  der frischen HD-Vorlage (in `converter.js` eingebettet, in `templates/hd_fresh_v1.dat`)
- Zuordnung Wii-Rekord → HD-WorldState: `WII_TO_HD` (80 Level, aus den Level-Daten
  des Spiels, Formel `r = (LevelOffset - 0x1c) // 0x38 + 1`)

**HD-exklusive Areale** (13 CloudIntro, 80..86 und 88 Welt 9, 89 Goldener Tempel)
haben keinen Wii-Rekord. Bei komplett durchgespieltem Wii-Save (alle 80 Level
`AreaCompleted`) werden sie freigeschaltet und als geschafft markiert (im Spiegel nur,
wenn alle Spiegel-Level geschafft sind). Puzzleteile, Zeiten und Medaillen bleiben
dort leer; sonst bleiben sie gesperrt.

**Kopfwerte** werden aus den WorldStates berechnet (wie
`GameStateProfileData.ComputeGameProgress` im Spiel):

- `mWorldsCompleted`: WS mit `CountsTowardGameCompletion` + `AreaCompleted` + nicht
  `SuperGuideUsed`; `mMirroredWorldsCompleted`: WS mit Zählung + `MirrorModeCompleted`
- `mFoundAllKONGLetters`, `mFoundAllMirrorKONGLetters`, `mFoundAllPuzzlePieces`,
  `mCompletedAllMirroredWorlds`: jeweils „alle gezählten Level erfüllt“
- `mMedalCompletion`: Minimum der Medaillen aller Zeitrennen-Level (Startwert 3, −1
  wenn keine); `mIsGameCompleted`: alle gezählten Level geschafft;
  `mMirrorModeInfoShown`: mindestens 1 Spiegel-Level
- `mIsDKPresent` = 1, `mIsSecondPlayerPresent` = 0, `mIsFirstPlayerSpawn` = 0

**GMST** (Big-Endian): `+0x04` Bereich → `current_area`, `+0x08` Extra-Typ →
`current_extra`; `+0x0C` Bananen, `+0x10` Münzen, `+0x14` Leben → Inventar 0/1/11;
`+0x94` Spielzeit in Stunden → `mTotalPlayTime` in Sekunden. Inventar-Awards
`Award_MirrorMode` (54) / `Award_TikiTong` (55) und Schlüssel (29..47) kommen aus dem
Fortschritt. `mExtras` (Galerie): alle 81 Einträge nur bei komplettem Save mit allen
Puzzleteilen, sonst keine; `mNewExtraItems` = 0. `rule_type` = 0, Turbo-Felder = 0,
`mMemoryRelays` = voller Wert bei komplettem Save. Optionen (Lautstärke, Rumble,
Steuerung) und Standard-Maxima kommen aus der frischen Vorlage.

### 3DS → HD (nur Python)

- Level-Rekorde 1:1: `s0..s2` = `t0..t2` (bei Level 1-1 aus der Vorlage), `s3` = `t3`
  (Level 1-1: 0, Level 7-3: 1), `s4` = `t4`, `s7..s14` = `t7..t14`, `s21..s29`
  (Puzzleteile) = `t15..t23`; `s19`, `s20`, `s30` = 0; `s5`, `s6`, `s15..s18`,
  `s31..s46`, `s55..s66` bleiben aus der Vorlage
- Trailer: Bytes +4..+6 = Kopie von `t0..t2` des 3DS-Spezial-Rekords
- Zeitrennen: nur die 3DS-Zeit von Level 1-1 (`t36..t39`) → `s47..s50`; alle anderen
  Level bekommen „kein Eintrag“ (`s47..s50` = 0, `s51..s54` = `ff`)
- Geprüft: 3DS-200 % → HD v1/v2 weicht nur in den Zeitrennen-Feldern von den
  HD-200 %/300 %-Beispielen ab

### Vorlagen

- `templates/hd_fresh_v1.dat`: frischer Switch-HD-Save (7.531 Byte, aus
  `samples/switch_catbox.dat`) – feste Level-Eigenschaften, `active_bits`,
  Inventar-Maxima, Optionen; für v2 werden 6 Slots (Dixie/Cranky) angehängt
- `templates/hd_base_v1.dat`: HD-200 %-Save (7.531 Byte) von GBAtemp (Lt. Lynx)
- `templates/hd_base_v2.dat`: HD-300 %-Save (7.603 Byte) von GBAtemp
- `--template DATEI` bei Wii: daraus kommen nur feste Level-Eigenschaften (Flags 4,
  11, 12, 13, 14), `active_bits`, Name-Hashes und Inventar-Maxima. Fortschritt,
  Kopf, Werte, Extras, Turbo, Optionen, Welt-IDs und HD-exklusive Areale kommen
  immer aus der frischen Vorlage bzw. dem Wii-Save – ein 300 %-Template schleust
  also keinen Fortschritt ein.

### Offene Punkte

- Die Bedeutung von GMST `+0x0C` (als Bananen angenommen) und `+0x94` (als Stunden
  angenommen) ist aus Beispielen abgeleitet, nicht aus dem Wii-Binary bestätigt.
- Die Medaillen-Regel (Bit 47 = Gold/Medaille 3, sonst 2) ist aus Wii- und
  HD-300 %-Beispielen abgeleitet; ein HD-Beispiel ohne Gold fehlt.
- Die Zuordnung der 9 Level ohne `CountsTowardGameCompletion` (Bosse/Speziallevel)
  und der Welt-9-Level zu Wii-Rekorden ist nur über `WII_TO_HD` geprüft, nicht benannt.
- Der Kopfbereich des Wii-Slots vor `GMST` (`0x0000..0x1317`) ist nicht entschlüsselt;
  dort stehen vermutlich Galerie-Extras und weitere Zustände.

### Alter Teststand

Aus der Entwicklung des Python-Konverters (weiterhin gültig):

- `selftest`: 3DS-200 % → HD v1/v2 ohne Abweichung außer Zeitrennen; Wii-200 %+Gold →
  HD v2 mit 0 von 80 abweichenden Leveln, Kopfdaten/Inventar stimmen, 80 Level haben
  dieselben Flags/Puzzleteile wie im HD-300 %-Beispiel; `parse(serialize)` bytegleich;
  synthetischer Teil-Save (nur 1-1): HD-exklusive Areale gesperrt, Extras 0, Keys 0;
  Bit-Zuordnung einzeln geprüft; eigene 300 %-Vorlage schleust bei Teil-Save nichts ein.
- PC-Port Unbarreled 1.1.0, immer mit Kopie über `LARECOMP_SAVE_DIR`: HD-Beispielsave
  und konvertierter Wii-Save laden; Teil-Save Welt 5 lud ebenfalls. Mit dem echten
  Dolphin-Teil-Save: lädt ohne Fehler, Auswahl zeigt „SPIELSTAND 1“, DK, 3 Ballons,
  „4-5 29 %“, Originalmodus; nach A gibt Cranky einen Ballon (4 Leben), „1 Spieler“
  öffnet die Weltkarte bei 1-1. Fortschritt, Puzzleteile und KONG-Buchstaben ändern
  sich nicht; das Spiel schreibt `slot_0.dat` beim Laden neu, danach weichen 0 Level
  von der Umwandlung ab. Die Startkarte ist Dschungel, nicht der letzte Ort.
- Auf einer echten Switch wurde nichts getestet.

## Aus Quellcode bauen

### Windows-App (Rust)

Voraussetzungen: Rust (stabil, getestet mit 1.97.1), Visual Studio Build Tools
(MSVC), Microsoft Edge WebView2 Runtime. Die Oberfläche und der Konverter sind in die
Exe eingebettet; zur Laufzeit werden keine Dateien neben der Exe gebraucht.

```powershell
cd app
cargo build --release
# Ergebnis: app\target\release\DKCR-Save-Konverter.exe
```

Release-Paket (Exe, ZIP, `SHA256SUMS.txt`) in `dist/` bauen – in Git Bash:

```bash
tools/build_release.sh
```

Das Skript baut die Release-Exe, packt Exe + README + LICENSE + NOTICE.md +
SECURITY.md + Screenshots in `dist/DKCR-Save-Konverter-v1.0.0-win64.zip` und schreibt
`dist/SHA256SUMS.txt`. Voraussetzungen: `cargo`, `sha256sum` und `zip` oder Python 3.

### Python-Konverter und HTML

Voraussetzungen: Python 3.10+ (getestet mit 3.14); für Wii `data.bin` zusätzlich
`openssl` (im CLI) – der Browser/JS-Weg braucht kein `openssl`.

```bash
py -3 dkcr_save.py info samples/3ds_catbox.dat
py -3 dkcr_save.py convert samples/3ds_catbox.dat -o slot_0.dat
py -3 dkcr_save.py convert samples/3ds_catbox.dat -o slot_0.dat --version 2
py -3 dkcr_save.py convert samples/wii_gf_21454.bin -o slot_0.dat
py -3 dkcr_save.py selftest
```

`convert` legt `slot_0.dat` an. Ohne `--version` nimmt es bei 3DS v1 (7.531 Byte)
und bei Wii v2 (7.603 Byte). `--template DATEI` ersetzt bei Wii die HD-Vorlage (siehe
oben). Die Beispieldateien in `samples/` sind nicht im Repository; eigene Wii-Saves
kannst du direkt übergeben.

`wii_zu_switch_hd.html` ist eine einzelne Offline-HTML-Datei (PC/Handy, kein
Netzwerk). Doppelklick öffnet sie im Browser; Eingabe sind Wii `save.bin`/`data.bin`,
Ausgabe ist `slot_0.dat` (HD v2, 7.603 Byte). Die Logik entspricht
`dkcr_save.py convert <Wii-Save> --version 2`.

## Ordner

- `app/`: Windows-App (Rust: `src/main.rs`, `build.rs`, `Cargo.toml`, `Cargo.lock`;
  Oberfläche und Konverter in `app/web/`; Icon in `app/assets/`)
- `app/web/converter.js`: Wii-→-HD-Kern (identisch zur Logik in `dkcr_save.py`)
- `dkcr_save.py`: Kommandozeilen-Tool (3DS → HD, Wii → HD, Info, Selftest)
- `hd_format.py`: HD-Save-Format (Parser/Serializer, v1/v2)
- `wii_container.py`: Wii `data.bin` lesen (AES mit dem öffentlichen SD-Key)
- `wii_zu_switch_hd.html`: Wii → HD für den Browser (offline, PC/Handy)
- `templates/`: HD-Vorlagen (frisch, 200 %, 300 %)
- `tools/verify_public_saves.mjs`: Test gegen eigene/öffentliche Saves (JS = Python)
- `tools/build_release.sh`: Release-Paket bauen
- `NOTICE.md`: Hinweise zu Fan-Projekt, Schriften und KI
- `docs/screenshots/`: Screenshots der App
- `.gitignore`: hält `samples/`, `output/`, `reference/`, `app/target/`, `dist/` und
  Analyse-Skripte aus dem Repository

Nicht im Repository (nur lokal): `samples/`, `output/`, `reference/` (gespiegelte
Dekompilierung), Analyse-Skripte, Build-Artefakte.
