// Oberfläche der Desktop-App. Der Umwandler selbst steht in converter.js.
(() => {
  "use strict";

  const GITHUB_URL = "https://github.com/Betaben06/dkcr-save-converter";
  const MAX_INPUT_BYTES = 4 * 1024 * 1024;
  const $ = (id) => document.getElementById(id);

  const els = {
    body: document.body,
    dragVeil: $("dragVeil"),
    fullscreenBtn: $("fullscreenBtn"),
    fullscreenLabel: $("fullscreenLabel"),
    cardStep: $("cardStep"),
    cardTitle: $("cardTitle"),
    statePill: $("statePill"),
    idleView: $("idleView"),
    workingView: $("workingView"),
    resultView: $("resultView"),
    errorView: $("errorView"),
    dropzone: $("dropzone"),
    workingFile: $("workingFile"),
    resultHeadline: $("resultHeadline"),
    resultSource: $("resultSource"),
    clearedBadge: $("clearedBadge"),
    statWorlds: $("statWorlds"),
    statMirror: $("statMirror"),
    statTime: $("statTime"),
    statPickups: $("statPickups"),
    statKong: $("statKong"),
    statAll: $("statAll"),
    statExtras: $("statExtras"),
    fileMeta: $("fileMeta"),
    hashShort: $("hashShort"),
    saveBtn: $("saveBtn"),
    saveBtnLabel: $("saveBtnLabel"),
    againBtn: $("againBtn"),
    saveHint: $("saveHint"),
    savedBox: $("savedBox"),
    savedPath: $("savedPath"),
    savedHash: $("savedHash"),
    revealBtn: $("revealBtn"),
    errorText: $("errorText"),
    errorAgainBtn: $("errorAgainBtn"),
    fileInput: $("fileInput"),
    githubBtn: $("githubBtn"),
    toast: $("toast")
  };

  const VIEWS = { idle: els.idleView, working: els.workingView, result: els.resultView, error: els.errorView };
  const reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  let current = null;       // { name, res, hash }
  let saving = false;
  let toastTimer = null;

  function hasNative() {
    return typeof window.ipc !== "undefined" && typeof window.ipc.postMessage === "function";
  }

  function bridge(cmd) {
    if (!hasNative()) return false;
    window.ipc.postMessage(JSON.stringify(cmd));
    return true;
  }

  function setView(name) {
    Object.keys(VIEWS).forEach((key) => { VIEWS[key].hidden = key !== name; });
  }

  function setPill(kind, text) {
    els.statePill.className = "state-pill state-" + kind;
    els.statePill.textContent = text;
  }

  function setHeader(step, title, pillKind, pillText) {
    els.cardStep.textContent = step;
    els.cardTitle.textContent = title;
    setPill(pillKind, pillText);
  }

  function showToast(text) {
    els.toast.textContent = text;
    els.toast.hidden = false;
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { els.toast.hidden = true; }, 3200);
  }

  function fmtInt(n) {
    return Number(n).toLocaleString("de-DE");
  }

  function fmtHours(h) {
    if (!Number.isFinite(h)) return "–";
    return h.toFixed(2).replace(".", ",") + " h";
  }

  function base64ToBytes(b64) {
    const bin = atob(b64);
    const out = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
    return out;
  }

  function bytesToBase64(bytes) {
    let binary = "";
    const chunk = 0x8000;
    for (let i = 0; i < bytes.length; i += chunk) {
      binary += String.fromCharCode.apply(null, bytes.subarray(i, i + chunk));
    }
    return btoa(binary);
  }

  // SHA-256 (kleine, synchron arbeitende Umsetzung für die Dateianzeige).
  function sha256Hex(bytes) {
    const K = new Uint32Array([
      0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
      0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
      0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
      0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
      0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
      0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
      0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
      0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
    ]);
    const H = new Uint32Array([
      0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19
    ]);
    const rotr = (x, n) => ((x >>> n) | (x << (32 - n))) >>> 0;
    const len = bytes.length;
    const paddedLen = (((len + 9 + 63) >> 6) << 6);
    const msg = new Uint8Array(paddedLen);
    msg.set(bytes);
    msg[len] = 0x80;
    const dv = new DataView(msg.buffer);
    const bits = len * 8;
    dv.setUint32(paddedLen - 8, Math.floor(bits / 0x100000000), false);
    dv.setUint32(paddedLen - 4, bits >>> 0, false);
    const w = new Uint32Array(64);
    for (let off = 0; off < paddedLen; off += 64) {
      for (let i = 0; i < 16; i++) w[i] = dv.getUint32(off + i * 4, false);
      for (let i = 16; i < 64; i++) {
        const s0 = (rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >>> 3)) >>> 0;
        const s1 = (rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >>> 10)) >>> 0;
        w[i] = (w[i - 16] + s0 + w[i - 7] + s1) >>> 0;
      }
      let a = H[0], b = H[1], c = H[2], d = H[3], e = H[4], f = H[5], g = H[6], h = H[7];
      for (let i = 0; i < 64; i++) {
        const S1 = (rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)) >>> 0;
        const ch = ((e & f) ^ (~e & g)) >>> 0;
        const t1 = (h + S1 + ch + K[i] + w[i]) >>> 0;
        const S0 = (rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)) >>> 0;
        const maj = ((a & b) ^ (a & c) ^ (b & c)) >>> 0;
        const t2 = (S0 + maj) >>> 0;
        h = g; g = f; f = e; e = (d + t1) >>> 0;
        d = c; c = b; b = a; a = (t1 + t2) >>> 0;
      }
      H[0] = (H[0] + a) >>> 0; H[1] = (H[1] + b) >>> 0; H[2] = (H[2] + c) >>> 0; H[3] = (H[3] + d) >>> 0;
      H[4] = (H[4] + e) >>> 0; H[5] = (H[5] + f) >>> 0; H[6] = (H[6] + g) >>> 0; H[7] = (H[7] + h) >>> 0;
    }
    return Array.from(H, (x) => x.toString(16).padStart(8, "0")).join("");
  }

  function scrollCardIntoView() {
    const card = els.resultView.closest(".converter-card");
    if (card) card.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "nearest" });
  }

  function showError(message) {
    current = null;
    saving = false;
    setHeader("Nochmal versuchen", "Datei nicht erkannt", "err", "Fehler");
    els.errorText.textContent = message || "Unbekannter Fehler.";
    setView("error");
    scrollCardIntoView();
  }

  function resetSavedBox() {
    els.savedBox.hidden = true;
    els.savedPath.textContent = "";
    els.savedHash.textContent = "";
    els.saveHint.hidden = false;
    els.saveBtn.disabled = false;
    els.saveBtn.classList.add("btn-yellow");
    els.saveBtn.classList.remove("btn-ghost");
    els.saveBtnLabel.textContent = "slot_0.dat speichern";
  }

  async function handleSelected(name, bytes) {
    closeDrag();
    resetSavedBox();
    current = null;
    setHeader("Schritt 1 von 2", "Save wird geprüft", "work", "Prüfe …");
    els.workingFile.textContent = name + " · " + fmtInt(bytes.length) + " Byte";
    setView("working");
    scrollCardIntoView();

    // Kurz warten, damit die Oberfläche den Prüfstatus anzeigen kann.
    await new Promise((resolve) => setTimeout(resolve, reduceMotion ? 0 : 160));

    try {
      if (bytes.length === 0) throw new Error("Die Datei ist leer.");
      if (bytes.length > MAX_INPUT_BYTES) throw new Error("Die Datei ist zu groß für einen Wii-Save.");
      const res = convertWiiToHd(bytes);
      const hash = sha256Hex(res.bytes);
      current = { name: name, res: res, hash: hash };
      renderResult();
    } catch (err) {
      showError(err && err.message ? err.message : String(err));
    }
  }

  function renderResult() {
    const { name, res, hash } = current;
    const st = res.stats;
    setHeader("Schritt 2 von 2", "Speichern", "ok", "Fertig");
    els.resultHeadline.textContent = "Umwandlung fertig";
    els.resultSource.textContent = name + " · " + st.source + " · Wii-Slot " + st.slot;
    els.clearedBadge.hidden = !st.cleared;
    els.statWorlds.textContent = fmtInt(st.worldsCompleted) + (st.worldsCompleted === 1 ? " Level" : " Level");
    els.statMirror.textContent = st.mirroredCompleted > 0
      ? fmtInt(st.mirroredCompleted) + " Level im Spiegel"
      : "Spiegelmodus noch offen";
    els.statTime.textContent = fmtHours(st.hours);
    els.statPickups.textContent = fmtInt(st.pickups);
    els.statKong.textContent = fmtInt(st.kongDone) + " Level";
    els.statAll.textContent = fmtInt(st.allDone) + " Level";
    els.statExtras.textContent = fmtInt(st.extras) + " / 81";
    els.fileMeta.textContent = fmtInt(st.size).replace(/\./g, ".") + " Byte · HD v2 · Switch";
    els.hashShort.textContent = hash.slice(0, 10) + "…";
    els.hashShort.title = "SHA-256: " + hash;
    setView("result");
    scrollCardIntoView();
    els.saveBtn.focus({ preventScroll: true });
  }

  function currentBytes() {
    return current ? current.res.bytes : null;
  }

  function saveResult() {
    if (!current || saving) return;
    if (hasNative()) {
      saving = true;
      els.saveBtn.disabled = true;
      els.saveBtnLabel.textContent = "Speichern-Dialog geöffnet …";
      bridge({ cmd: "save_file", data_b64: bytesToBase64(current.res.bytes) });
      return;
    }
    // Browser-Ersatz, falls die Oberfläche außerhalb der Exe geöffnet wird.
    const blob = new Blob([current.res.bytes], { type: "application/octet-stream" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "slot_0.dat";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 4000);
    els.savedBox.hidden = false;
    els.savedPath.textContent = "Download von slot_0.dat gestartet (Ordner deines Browsers).";
    els.savedHash.textContent = current.hash;
    els.saveHint.hidden = true;
    showToast("Download gestartet.");
  }

  function onSaved(info) {
    saving = false;
    if (!current) return;
    els.saveBtn.disabled = false;
    els.saveBtnLabel.textContent = "Nochmal speichern";
    els.savedBox.hidden = false;
    els.savedPath.textContent = info.path || "slot_0.dat";
    els.savedHash.textContent = info.sha256 || current.hash;
    els.saveHint.hidden = true;
    els.saveBtn.classList.remove("btn-yellow");
    els.saveBtn.classList.add("btn-ghost");
    els.revealBtn.hidden = !info.path;
    showToast("slot_0.dat wurde gespeichert.");
    els.savedBox.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "nearest" });
  }

  function setSavingIdle() {
    saving = false;
    if (!current) return;
    els.saveBtn.disabled = false;
    els.saveBtnLabel.textContent = els.savedBox.hidden ? "slot_0.dat speichern" : "Nochmal speichern";
  }

  function pickFile() {
    if (hasNative()) {
      bridge({ cmd: "pick_file" });
    } else {
      els.fileInput.value = "";
      els.fileInput.click();
    }
  }

  function closeDrag() {
    els.body.classList.remove("is-dragging");
  }

  // ---- Vollbild ----
  function updateFullscreen(on) {
    els.body.classList.toggle("is-fullscreen", !!on);
    els.fullscreenBtn.setAttribute("aria-pressed", on ? "true" : "false");
    els.fullscreenLabel.textContent = on ? "Fenster" : "Vollbild";
    els.fullscreenBtn.title = on ? "Fensteransicht (F11)" : "Vollbild (F11)";
    els.fullscreenBtn.setAttribute("aria-label", on ? "Vollbild beenden" : "Vollbild einschalten");
  }

  function toggleFullscreen() {
    if (hasNative()) {
      bridge({ cmd: "toggle_fullscreen" });
      return;
    }
    if (document.fullscreenElement) {
      document.exitFullscreen().catch(() => {});
    } else if (document.documentElement.requestFullscreen) {
      document.documentElement.requestFullscreen().catch(() => {});
    }
  }

  // ---- Ereignisse ----
  els.dropzone.addEventListener("click", pickFile);
  els.againBtn.addEventListener("click", pickFile);
  els.errorAgainBtn.addEventListener("click", pickFile);
  els.saveBtn.addEventListener("click", saveResult);
  els.revealBtn.addEventListener("click", () => {
    if (hasNative()) bridge({ cmd: "reveal_saved" });
  });
  els.fullscreenBtn.addEventListener("click", toggleFullscreen);
  els.githubBtn.addEventListener("click", () => {
    if (hasNative()) bridge({ cmd: "open_github" });
    else window.open(GITHUB_URL, "_blank", "noopener");
  });

  els.fileInput.addEventListener("change", async () => {
    const file = els.fileInput.files && els.fileInput.files[0];
    if (!file) return;
    let bytes;
    try {
      bytes = new Uint8Array(await file.arrayBuffer());
    } catch (err) {
      showError("Die Datei konnte nicht gelesen werden.");
      return;
    }
    handleSelected(file.name, bytes);
  });

  // Browser-Drag-&-Drop (in der Exe übernimmt das die native Brücke).
  ["dragenter", "dragover"].forEach((ev) => {
    document.addEventListener(ev, (e) => {
      if (hasNative() || !e.dataTransfer || !Array.from(e.dataTransfer.types || []).includes("Files")) return;
      e.preventDefault();
      els.body.classList.add("is-dragging");
    });
  });
  document.addEventListener("dragleave", (e) => {
    if (hasNative()) return;
    if (!e.relatedTarget) closeDrag();
  });
  document.addEventListener("drop", (e) => {
    if (hasNative()) return;
    e.preventDefault();
    closeDrag();
    const file = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
    if (!file) return;
    file.arrayBuffer().then((buf) => handleSelected(file.name, new Uint8Array(buf))).catch(() => showError("Die Datei konnte nicht gelesen werden."));
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "F11") {
      e.preventDefault();
      toggleFullscreen();
    } else if (e.key === "Escape" && (els.body.classList.contains("is-fullscreen") || document.fullscreenElement)) {
      e.preventDefault();
      if (hasNative()) bridge({ cmd: "set_fullscreen", on: false });
      else if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
    } else if ((e.ctrlKey || e.metaKey) && !e.altKey && (e.key === "o" || e.key === "O")) {
      e.preventDefault();
      pickFile();
    } else if ((e.ctrlKey || e.metaKey) && !e.altKey && (e.key === "s" || e.key === "S") && current) {
      e.preventDefault();
      saveResult();
    }
  });

  document.addEventListener("fullscreenchange", () => {
    if (!hasNative()) updateFullscreen(!!document.fullscreenElement);
  });

  // ---- Brücke zur Exe ----
  window.DKCRNative = {
    receiveFile(payload) {
      try {
        const bytes = base64ToBytes(payload.data_b64);
        handleSelected(payload.name || "Wii-Save", bytes);
      } catch (err) {
        showError("Die ausgewählte Datei konnte nicht gelesen werden.");
      }
    },
    receiveError(message) {
      showError(message || "Die Datei konnte nicht gelesen werden.");
    },
    receiveDrag(over) {
      els.body.classList.toggle("is-dragging", !!over);
      if (!over) closeDrag();
    },
    receiveSaved(info) {
      onSaved(info || {});
    },
    receiveSaveCancelled() {
      setSavingIdle();
    },
    receiveFullscreen(on) {
      updateFullscreen(!!on);
    }
  };

  // Startzustand
  updateFullscreen(false);
  setView("idle");
  setHeader("Schritt 1 von 2", "Wii-Save wählen", "ready", "Bereit");
})();
