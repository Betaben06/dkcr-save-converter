// Prüft Wii-Saves (save.bin / data.bin) gegen den JavaScript-Kern der App und den
// Python-Konverter. Beide Ausgaben müssen bytegleich sein (HD v2, 7.603 Byte).
//
// Benutzung (aus dem Projektordner):
//   node tools/verify_public_saves.mjs datei1.bin datei2.bin ...
// Optional: PYTHON=/pfad/zu/python setzen (Standard: Windows "py -3", sonst "python3").
//
// Die Testdateien selbst werden nicht mitgeliefert.

import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import crypto from "node:crypto";
import { fileURLToPath } from "node:url";
import { execFileSync } from "node:child_process";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const files = process.argv.slice(2);
if (files.length === 0) {
  console.error("Benutzung: node tools/verify_public_saves.mjs <save.bin|data.bin> [...]");
  process.exit(2);
}

const code = fs.readFileSync(path.join(root, "app", "web", "converter.js"), "utf8");
const ctx = vm.createContext({ atob: (s) => Buffer.from(s, "base64").toString("binary"), console });
vm.runInContext(code, ctx);
const convert = vm.runInContext("convertWiiToHd", ctx);

const python = process.env.PYTHON || (process.platform === "win32" ? "py" : "python3");
const pythonArgs = [];
if (path.basename(python).toLowerCase().startsWith("py")) pythonArgs.push("-3");

const sha256 = (bytes) => crypto.createHash("sha256").update(bytes).digest("hex");
const pyScript = [
  "import sys, hashlib, json",
  `sys.path.insert(0, ${JSON.stringify(root)})`,
  "import dkcr_save as d",
  "out = d.convert_wii_to_hd(open(sys.argv[1], 'rb').read(), version=2)",
  "print(json.dumps({'sha256': hashlib.sha256(out).hexdigest(), 'size': len(out)}))",
].join("\n");

let bad = 0;
for (const file of files) {
  const bytes = new Uint8Array(fs.readFileSync(file));
  const name = path.basename(file);
  let js;
  try {
    js = convert(bytes);
  } catch (err) {
    bad++;
    console.log(`BAD ${name}: JS-Fehler: ${err.message}`);
    continue;
  }
  const jsSha = sha256(Buffer.from(js.bytes));
  let py;
  try {
    const out = execFileSync(python, [...pythonArgs, "-c", pyScript, file], {
      encoding: "utf8",
      stdio: ["ignore", "pipe", "pipe"],
    });
    py = JSON.parse(out.trim().split(/\r?\n/).pop());
  } catch (err) {
    bad++;
    console.log(`BAD ${name}: Python-Aufruf fehlgeschlagen: ${err.message}`);
    continue;
  }
  const ok = jsSha === py.sha256 && js.bytes.length === 7603 && py.size === 7603;
  if (!ok) bad++;
  const st = js.stats;
  console.log(
    `${ok ? "OK " : "BAD"} ${name} ${jsSha.slice(0, 16)}… ${js.bytes.length} B` +
      ` | ${st.worldsCompleted}/${st.mirroredCompleted} Level, ${st.pickups} Teile,` +
      ` ${st.kongDone} KONG, ${st.allDone} Alles, ${st.extras} Extras, ${st.hours.toFixed(2)} h` +
      (ok ? "" : ` | Python ${py.sha256} (${py.size} B)`)
  );
}
console.log(bad ? `${bad} von ${files.length} Dateien fehlgeschlagen.` : `Alle ${files.length} Dateien bytegleich (JS = Python).`);
process.exit(bad ? 1 : 0);
