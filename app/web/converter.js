// Kern des Wii- -> Switch-HD-Konverters. 1:1 aus wii_zu_switch_hd.html übernommen.
// Geprüft: gleiche Ausgabe (Byte für Byte) wie der Python-Konverter.

"use strict";
// Einzelne, offline laufende Umsetzung des Wii- -> Switch-HD-Konverters aus dkcr_save.py.
// Geprüft: gleiche Ausgabe (Byte für Byte) wie der Python-Konverter für alle Beispiele.

const TEMPLATE_B64 = "REhLRAEAAQAAAQAAAAAAAAB4AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAGsAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAWgAAAEtVVUAFAAAAAgAAAP////8AAAAAXKUBAFylAQD889P8/////w3QAQABOAAAAAAAAAAAAAAAYwAAAAAAAAAAAAAA5wMAAAIAAAACAAAAAgAAAAAAAAAAAAAAAgAAAAAAAAAAAAAALQAAAAAAAAAAAAAALQAAAAAAAAAAAAAACQAAAAAAAAAAAAAACQAAAAAAAAAAAAAACQAAAAAAAAAAAAAAEgAAAAAAAAAAAAAAEgAAAAQAAAAEAAAAYwAAAAAAAAAAAAAACgAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAACQAAAAAAAAAAAAAACQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAACQAAAAAAAAAAAAAACQAAAAAAAAAAAAAAAgAAAAAAAAAAAAAACQAAAAAAAAAAAAAACQAAAAAAAAAAAAAACQAAAAAAAAAAAAAACQAAAAAAAAAAAAAACQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAgAAAAAAAAAAAAAAAgAAAAAAAAAAAAAAAgAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAAQAAAAAAAAAAAAAAYwAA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";

const SIZE_HD_V1 = 7531;
const SIZE_HD_V2 = 7603;
const VERSION_1 = 0x00010001;
const VERSION_2 = 0x00010002;
const WS_COUNT = 90;
const WS_MARKER = 0xFB00;

const V2_EXTRA_INVENTORY = [[0, 0, 9], [0, 0, 9], [0, 0, 9], [0, 0, 9], [0, 0, 99], [0, 0, 99]];

const FULL_EXTRAS = [
  0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 13, 14, 15, 16, 17, 18,
  24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 36, 37, 38, 39, 40, 41, 42, 43, 44, 47,
  48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 60, 61, 62, 63, 64, 65, 66, 67,
  72, 73, 74, 75, 76, 77, 78, 79, 84, 85, 86, 87, 88, 89, 90, 91, 92,
  98, 110, 111, 112, 113, 114, 115, 116, 117, 118
];
const FULL_EXTRAS_SET = new Set(FULL_EXTRAS);
const FULL_MEMORY_RELAYS = [0xde, 0xff, 0xba, 0xff, 0xff, 0x07, 0xf8, 0x03];

// Wii-Rekord -> HD-Level (80 Level). Gleiche Tabelle wie WII_TO_HD in dkcr_save.py.
const WII_TO_HD = {
  1: 11, 2: 27, 3: 5, 4: 70, 5: 51, 6: 16, 7: 35, 8: 64, 9: 61, 10: 71,
  11: 47, 12: 0, 13: 59, 14: 32, 15: 79, 16: 60, 17: 67, 18: 31, 19: 49, 20: 43,
  21: 66, 22: 3, 23: 38, 24: 44, 25: 58, 26: 7, 27: 57, 28: 33, 29: 75, 30: 52,
  31: 45, 32: 4, 33: 69, 34: 74, 35: 56, 36: 40, 37: 41, 38: 2, 39: 9, 40: 19,
  41: 6, 42: 53, 43: 1, 44: 42, 45: 23, 47: 25, 48: 18, 49: 72, 50: 39, 51: 14,
  52: 62, 53: 65, 54: 50, 55: 76, 56: 78, 57: 68, 58: 20, 59: 46, 60: 8, 61: 63,
  62: 21, 63: 77, 64: 34, 65: 37, 66: 55, 68: 54, 69: 30, 70: 36, 71: 73, 72: 29,
  73: 10, 74: 48, 75: 26, 76: 15, 77: 22, 78: 87, 79: 17, 80: 28, 81: 24, 82: 12
};
const WII_TO_HD_PAIRS = Object.keys(WII_TO_HD).map(k => [Number(k), WII_TO_HD[k]]);
const MAPPED_HD = new Set(Object.values(WII_TO_HD));

// Wii-Layout
const WII_SIZE = 81920;
const WII_SLOT_SIZE = 0x644D;
const WII_GMST = 0x1317;
const WII_BASE = 0x1444;
const WII_REC = 0xAC;
const WII_REC_COUNT = 83;

// Wii data.bin (SD-Karten-Format)
const WII_HEADER_SIZE = 0xF0C0;
const WII_BK_SIZE = 0x80;
const WII_FILE_HEADER_SIZE = 0x80;
const WII_BLOCK = 0x40;
const SD_KEY = hexBytes("ab01b9d8e1622b08afbad84dbfc2a55d");
const SD_IV = hexBytes("216712e6aa1f689f95c5a22324dc6a98");

function hexBytes(h) {
  const out = new Uint8Array(h.length / 2);
  for (let i = 0; i < out.length; i++) out[i] = parseInt(h.substr(i * 2, 2), 16);
  return out;
}

function fromBase64(b64) {
  const bin = atob(b64);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

// ---------------------------------------------------------------------------
// AES-128 (nur Entschlüsseln, CBC ohne Padding) für Wii data.bin
// ---------------------------------------------------------------------------

function gfMul(a, b) {
  let p = 0;
  for (let i = 0; i < 8; i++) {
    if (b & 1) p ^= a;
    const hi = a & 0x80;
    a = (a << 1) & 0xff;
    if (hi) a ^= 0x1b;
    b >>= 1;
  }
  return p & 0xff;
}

const SBOX = new Uint8Array(256);
const INV_SBOX = new Uint8Array(256);
(function buildSbox() {
  for (let i = 0; i < 256; i++) {
    let inv = 0;
    if (i) {
      inv = 1;
      let base = i, e = 254;
      while (e) {
        if (e & 1) inv = gfMul(inv, base);
        base = gfMul(base, base);
        e >>= 1;
      }
    }
    let s = inv, x = inv;
    for (let k = 0; k < 4; k++) { x = ((x << 1) | (x >> 7)) & 0xff; s ^= x; }
    s ^= 0x63;
    SBOX[i] = s;
    INV_SBOX[s] = i;
  }
})();

function aesExpandKey(key) {
  const rk = new Uint8Array(176);
  rk.set(key);
  let rcon = 1;
  for (let i = 16; i < 176; i += 4) {
    let t0 = rk[i - 4], t1 = rk[i - 3], t2 = rk[i - 2], t3 = rk[i - 1];
    if (i % 16 === 0) {
      const tmp = t0;
      t0 = SBOX[t1] ^ rcon;
      t1 = SBOX[t2];
      t2 = SBOX[t3];
      t3 = SBOX[tmp];
      rcon = gfMul(rcon, 2);
    }
    rk[i] = rk[i - 16] ^ t0;
    rk[i + 1] = rk[i - 15] ^ t1;
    rk[i + 2] = rk[i - 14] ^ t2;
    rk[i + 3] = rk[i - 13] ^ t3;
  }
  return rk;
}

function aesDecryptBlock(input, rk) {
  const s = new Uint8Array(16);
  const t = new Uint8Array(16);
  for (let i = 0; i < 16; i++) s[i] = input[i] ^ rk[160 + i];
  for (let round = 9; round >= 1; round--) {
    for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) t[r + 4 * c] = s[r + 4 * ((c - r + 4) & 3)];
    for (let i = 0; i < 16; i++) s[i] = INV_SBOX[t[i]] ^ rk[round * 16 + i];
    for (let c = 0; c < 4; c++) {
      const a0 = s[4 * c], a1 = s[4 * c + 1], a2 = s[4 * c + 2], a3 = s[4 * c + 3];
      s[4 * c]     = gfMul(a0, 14) ^ gfMul(a1, 11) ^ gfMul(a2, 13) ^ gfMul(a3, 9);
      s[4 * c + 1] = gfMul(a0, 9)  ^ gfMul(a1, 14) ^ gfMul(a2, 11) ^ gfMul(a3, 13);
      s[4 * c + 2] = gfMul(a0, 13) ^ gfMul(a1, 9)  ^ gfMul(a2, 14) ^ gfMul(a3, 11);
      s[4 * c + 3] = gfMul(a0, 11) ^ gfMul(a1, 13) ^ gfMul(a2, 9)  ^ gfMul(a3, 14);
    }
  }
  for (let r = 0; r < 4; r++) for (let c = 0; c < 4; c++) t[r + 4 * c] = s[r + 4 * ((c - r + 4) & 3)];
  for (let i = 0; i < 16; i++) s[i] = INV_SBOX[t[i]] ^ rk[i];
  return s;
}

function aesCbcDecrypt(data, key, iv) {
  if (data.length % 16 !== 0) throw new Error("Verschlüsselte Daten sind nicht blockbündig.");
  const rk = aesExpandKey(key);
  const out = new Uint8Array(data.length);
  let prev = iv;
  for (let off = 0; off < data.length; off += 16) {
    const ct = data.subarray(off, off + 16);
    const block = aesDecryptBlock(ct, rk);
    for (let i = 0; i < 16; i++) out[off + i] = block[i] ^ prev[i];
    prev = ct;
  }
  return out;
}

function u32be(b, o) {
  return ((b[o] << 24) | (b[o + 1] << 16) | (b[o + 2] << 8) | b[o + 3]) >>> 0;
}

function asciiUntilZero(bytes) {
  let s = "";
  for (let i = 0; i < bytes.length && bytes[i] !== 0; i++) s += String.fromCharCode(bytes[i]);
  return s;
}

// save.bin aus einer Wii data.bin (data.bin oder data.bin aus Dolphin-Export) holen.
function extractSaveBin(blob) {
  if (blob.length < WII_HEADER_SIZE + WII_BK_SIZE) throw new Error("Die data.bin ist zu kurz.");
  const header = aesCbcDecrypt(blob.subarray(0, WII_HEADER_SIZE), SD_KEY, SD_IV);
  const titleId = asciiUntilZero(header.subarray(0, 8)).replace(/[^0-9a-fA-F]/g, "").padStart(16, "0");
  const bk = blob.subarray(WII_HEADER_SIZE, WII_HEADER_SIZE + WII_BK_SIZE);
  if (bk[4] !== 0x42 || bk[5] !== 0x6b) throw new Error("Die Datei ist keine Wii data.bin (Bk-Kennung fehlt).");
  const fileCount = u32be(bk, 0x0C);
  const gameId = asciiUntilZero(bk.subarray(0x64, 0x68));
  let pos = WII_HEADER_SIZE + WII_BK_SIZE;
  let save = null;
  for (let n = 0; n < fileCount; n++) {
    if (pos + WII_FILE_HEADER_SIZE > blob.length) throw new Error("Die data.bin ist beschädigt (Dateiliste).");
    const fh = blob.subarray(pos, pos + WII_FILE_HEADER_SIZE);
    if (!(fh[0] === 0x03 && fh[1] === 0xad && fh[2] === 0xf1 && fh[3] === 0x7e)) {
      throw new Error("Die data.bin ist beschädigt (Dateikopf).");
    }
    const size = u32be(fh, 4);
    const ftype = fh[0x0A];
    const name = asciiUntilZero(fh.subarray(0x0B, 0x4B));
    const iv = fh.subarray(0x50, 0x60);
    pos += WII_FILE_HEADER_SIZE;
    const stored = (size + WII_BLOCK - 1) & ~(WII_BLOCK - 1);
    if (pos + stored > blob.length) throw new Error("Die data.bin ist beschädigt (Dateidaten).");
    if (ftype === 1 && name === "save.bin") {
      const plain = aesCbcDecrypt(blob.subarray(pos, pos + stored), SD_KEY, iv);
      save = plain.slice(0, size);
    }
    pos += stored;
  }
  if (!save) throw new Error("In der data.bin wurde keine save.bin gefunden.");
  return { save, gameId, titleId };
}

// ---------------------------------------------------------------------------
// HD-Save: Lesen und Schreiben (wie hd_format.py)
// ---------------------------------------------------------------------------

class Reader {
  constructor(b) {
    this.b = b;
    this.o = 0;
    this.dv = new DataView(b.buffer, b.byteOffset, b.byteLength);
  }
  need(n) { if (this.o + n > this.b.length) throw new Error("Die Datei ist zu kurz."); }
  u8() { this.need(1); return this.b[this.o++]; }
  u16() { this.need(2); const v = this.dv.getUint16(this.o, true); this.o += 2; return v; }
  i32() { this.need(4); const v = this.dv.getInt32(this.o, true); this.o += 4; return v; }
  u32() { this.need(4); const v = this.dv.getUint32(this.o, true); this.o += 4; return v; }
  u64() { this.need(8); const v = this.dv.getBigUint64(this.o, true); this.o += 8; return v; }
  f32() { this.need(4); const v = this.dv.getFloat32(this.o, true); this.o += 4; return v; }
  bytes(n) { this.need(n); const v = this.b.subarray(this.o, this.o + n); this.o += n; return v; }
  bools() {
    const n = this.i32();
    if (n < 0 || n > 1000000) throw new Error("Der HD-Save ist beschädigt (Liste).");
    return Array.from(this.bytes(n));
  }
  expect(v, name) {
    const g = this.u16();
    if (g !== v) throw new Error("Der HD-Save ist beschädigt (" + name + ").");
  }
}

const scratchF32 = new DataView(new ArrayBuffer(4));

class Writer {
  constructor() { this.b = []; }
  u8(v) { this.b.push(v & 0xff); }
  u16(v) { this.b.push(v & 0xff, (v >>> 8) & 0xff); }
  u32(v) { this.b.push(v & 0xff, (v >>> 8) & 0xff, (v >>> 16) & 0xff, (v >>> 24) & 0xff); }
  i32(v) { this.u32(v | 0); }
  u64(v) { for (let i = 0n; i < 8n; i++) this.b.push(Number((v >> (8n * i)) & 0xffn)); }
  f32(v) { scratchF32.setFloat32(0, v, true); for (let i = 0; i < 4; i++) this.b.push(scratchF32.getUint8(i)); }
  raw(arr) { for (let i = 0; i < arr.length; i++) this.b.push(arr[i]); }
  bools(arr) { this.i32(arr.length); for (let i = 0; i < arr.length; i++) this.b.push(arr[i] ? 1 : 0); }
  done() { return new Uint8Array(this.b); }
}

function parseHD(data) {
  const r = new Reader(data);
  if (r.u32() !== 0x444B4844) throw new Error("Die Vorlage ist kein HD-Save (DHKD fehlt).");
  const s = {};
  s.version = r.u32();
  if (s.version !== VERSION_1 && s.version !== VERSION_2) throw new Error("Unbekannte HD-Version.");
  s.head_bools = [];
  for (let i = 0; i < 9; i++) s.head_bools.push(r.u8());
  s.extras = r.bools();
  s.has_been_in_shop = r.u8();
  s.saw_tikitong_core = r.u8();
  s.saw_golden_temple_unlock = r.u8();
  s.saw_golden_temple_fail_unlock = r.u8();
  s.new_extra_items = r.bools();
  s.worlds_completed = r.i32();
  s.mirrored_worlds_completed = r.i32();
  s.used_world_states = r.i32();
  s.play_time = r.f32();
  s.current_area = r.i32();
  s.current_extra = r.i32();
  s.medal_completion = r.i32();
  s.rule_type = r.i32();
  s.desired_world_id = r.u32();
  s.current_world_id = r.u32();
  s.last_map_world_id = r.u32();
  s.last_cloud_world_id = r.u32();
  s.d00d = r.u16();
  if (s.d00d !== 0xD00D) throw new Error("Die Vorlage ist beschädigt (d00d).");
  s.present_cache = [r.u8(), r.u8(), r.u8()];
  const invN = r.i32();
  const wantInv = s.version === VERSION_1 ? 56 : 62;
  if (invN !== wantInv) throw new Error("Die Vorlage hat ein falsches Inventar.");
  s.inventory = [];
  for (let i = 0; i < invN; i++) s.inventory.push([r.i32(), r.i32(), r.i32()]);
  s.beef = r.u16();
  if (s.beef !== 0xBEEF) throw new Error("Die Vorlage ist beschädigt (beef).");
  const wsN = r.i32();
  if (wsN !== WS_COUNT) throw new Error("Die Vorlage hat eine falsche Level-Anzahl.");
  s.world_states = [];
  for (let i = 0; i < wsN; i++) {
    const marker = r.u16();
    if (marker !== (WS_MARKER | i)) throw new Error("Die Vorlage ist beschädigt (Level " + i + ").");
    const ws = {
      marker,
      name_hash: r.u32(),
      flags: Array.from(r.bytes(15)),
      pickups_saved: null,
      pickups_touched: null,
      best_time: 0,
      time_attack_medal: -1,
      active_bits: 0n
    };
    r.expect(0xDEAD, "Level " + i);
    ws.pickups_saved = r.bools();
    ws.pickups_touched = r.bools();
    r.expect(0xCAFE, "Level " + i);
    ws.best_time = r.f32();
    ws.time_attack_medal = r.i32();
    r.expect(0xBABE, "Level " + i);
    ws.active_bits = r.u64();
    s.world_states.push(ws);
  }
  r.expect(0xFEED, "feed");
  s.memory_relays_max = r.i32();
  s.memory_relays_bits = r.i32();
  const n = r.i32();
  if (n < 0 || n > 64) throw new Error("Die Vorlage ist beschädigt (MemoryRelays).");
  s.memory_relays = Array.from(r.bytes(n));
  const cn = r.i32();
  if (cn < 0 || cn > 16) throw new Error("Die Vorlage ist beschädigt (Controller).");
  s.controller_types = [];
  for (let i = 0; i < cn; i++) s.controller_types.push(r.i32());
  s.sfx_volume = r.i32();
  s.music_volume = r.i32();
  s.rumble_enabled = r.u8();
  s.rumble_intensity = r.f32();
  s.controls_byte = r.u8();
  s.mirror_golden_temple_info_shown = r.u8();
  s.turbo_mode_played = r.u8();
  r.expect(0x0000, "Nullbytes");
  s.player_character_types = [r.i32(), r.i32()];
  s.turbo_completed_levels = [r.i32(), r.i32(), r.i32()];
  s.turbo_worlds_completed = r.i32();
  s.turbo_completed_levels_in_time = [r.i32(), r.i32(), r.i32()];
  s.second_player_character_cache = r.i32();
  for (let i = 0; i < 14; i++) {
    if (r.i32() !== 0) throw new Error("Die Vorlage ist beschädigt (Reservefeld).");
  }
  r.expect(0x2BAD, "2bad");
  if (r.o !== data.length) throw new Error("Die Vorlage hat überzählige Bytes.");
  return s;
}

function serializeHD(s) {
  const w = new Writer();
  w.u32(0x444B4844);
  w.u32(s.version);
  for (const v of s.head_bools) w.u8(v ? 1 : 0);
  w.bools(s.extras);
  w.u8(s.has_been_in_shop);
  w.u8(s.saw_tikitong_core);
  w.u8(s.saw_golden_temple_unlock);
  w.u8(s.saw_golden_temple_fail_unlock);
  w.bools(s.new_extra_items);
  w.i32(s.worlds_completed);
  w.i32(s.mirrored_worlds_completed);
  w.i32(s.used_world_states);
  w.f32(s.play_time);
  w.i32(s.current_area);
  w.i32(s.current_extra);
  w.i32(s.medal_completion);
  w.i32(s.rule_type);
  w.u32(s.desired_world_id);
  w.u32(s.current_world_id);
  w.u32(s.last_map_world_id);
  w.u32(s.last_cloud_world_id);
  w.u16(s.d00d);
  for (const v of s.present_cache) w.u8(v);
  const wantInv = s.version === VERSION_1 ? 56 : 62;
  if (s.inventory.length !== wantInv) throw new Error("Falsche Inventar-Anzahl.");
  w.i32(s.inventory.length);
  for (const [a, b, c] of s.inventory) { w.i32(a); w.i32(b); w.i32(c); }
  w.u16(s.beef);
  w.i32(s.world_states.length);
  for (let i = 0; i < s.world_states.length; i++) {
    const ws = s.world_states[i];
    w.u16(ws.marker || (WS_MARKER | i));
    w.u32(ws.name_hash);
    for (let k = 0; k < 15; k++) w.u8(ws.flags[k]);
    w.u16(0xDEAD);
    w.bools(ws.pickups_saved);
    w.bools(ws.pickups_touched);
    w.u16(0xCAFE);
    w.f32(ws.best_time);
    w.i32(ws.time_attack_medal);
    w.u16(0xBABE);
    w.u64(ws.active_bits);
  }
  w.u16(0xFEED);
  w.i32(s.memory_relays_max);
  w.i32(s.memory_relays_bits);
  w.i32(s.memory_relays.length);
  w.raw(s.memory_relays);
  w.i32(s.controller_types.length);
  for (const v of s.controller_types) w.i32(v);
  w.i32(s.sfx_volume);
  w.i32(s.music_volume);
  w.u8(s.rumble_enabled);
  w.f32(s.rumble_intensity);
  w.u8(s.controls_byte);
  w.u8(s.mirror_golden_temple_info_shown);
  w.u8(s.turbo_mode_played);
  w.u16(0);
  w.i32(s.player_character_types[0]);
  w.i32(s.player_character_types[1]);
  for (const v of s.turbo_completed_levels) w.i32(v);
  w.i32(s.turbo_worlds_completed);
  for (const v of s.turbo_completed_levels_in_time) w.i32(v);
  w.i32(s.second_player_character_cache);
  for (let i = 0; i < 14; i++) w.i32(0);
  w.u16(0x2BAD);
  return w.done();
}

// ---------------------------------------------------------------------------
// Wii-Save lesen
// ---------------------------------------------------------------------------

function detectKind(data) {
  if (data.length === SIZE_HD_V1 || data.length === SIZE_HD_V2) {
    if (data[0] === 0x44 && data[1] === 0x48 && data[2] === 0x4B && data[3] === 0x44) return "hd";
  }
  if (data.length === WII_SIZE) return "wii_save";
  if (data.length > WII_HEADER_SIZE && data[WII_HEADER_SIZE + 4] === 0x42 && data[WII_HEADER_SIZE + 5] === 0x6b) return "wii_data";
  return "unknown";
}

function wiiSlotIndex(save) {
  for (let k = 0; k < 3; k++) {
    const o = k * WII_SLOT_SIZE + WII_GMST;
    if (save[o] === 0x47 && save[o + 1] === 0x4D && save[o + 2] === 0x53 && save[o + 3] === 0x54) return k;
  }
  return -1;
}

function wiiGmst(slot) {
  if (!(slot[WII_GMST] === 0x47 && slot[WII_GMST + 1] === 0x4D && slot[WII_GMST + 2] === 0x53 && slot[WII_GMST + 3] === 0x54)) {
    throw new Error("Kein gültiger Wii-Spielstand gefunden (GMST fehlt).");
  }
  const dv = new DataView(slot.buffer, slot.byteOffset, slot.byteLength);
  return {
    area: dv.getUint32(WII_GMST + 0x04, false),
    extra: dv.getUint32(WII_GMST + 0x08, false),
    bananas: dv.getUint32(WII_GMST + 0x0C, false),
    coins: dv.getUint32(WII_GMST + 0x10, false),
    lives: dv.getUint32(WII_GMST + 0x14, false),
    playtime_hours: dv.getFloat32(WII_GMST + 0x94, false)
  };
}

function wiiRecBits(rec) {
  const b = new Uint8Array(56);
  for (let i = 0; i < 56; i++) b[i] = (rec[i >> 3] >> (7 - (i & 7))) & 1;
  return b;
}

function wiiTtTime(b) {
  if (b[47] !== 1 && b[48] !== 1) return null;
  let u = 0;
  for (let i = 10; i < 42; i++) u = ((u * 2) + b[i]) >>> 0;
  scratchF32.setUint32(0, u, false);
  return scratchF32.getFloat32(0, false);
}

// ---------------------------------------------------------------------------
// Wii -> HD
// ---------------------------------------------------------------------------

function setHdVersion(s, version) {
  if (version === 2 && s.version === VERSION_1) {
    s.version = VERSION_2;
    s.inventory = s.inventory.concat(V2_EXTRA_INVENTORY.map(x => x.slice()));
  } else if (version === 1 && s.version === VERSION_2) {
    s.version = VERSION_1;
    s.inventory = s.inventory.slice(0, 56);
  }
}

function applyWiiSave(s, slot, gmst) {
  const recs = [];
  for (let k = 0; k < WII_REC_COUNT; k++) {
    const o = WII_BASE + k * WII_REC;
    recs.push(slot.subarray(o, o + WII_REC));
  }
  const wsAll = s.world_states;

  for (const [wiiR, hdR] of WII_TO_HD_PAIRS) {
    const wb = wiiRecBits(recs[wiiR]);
    const ws = wsAll[hdR];
    // Feste Level-Eigenschaften (Flags 4, 11, 12, 13, 14) bleiben aus der Vorlage.
    ws.flags[0] = wb[50];
    ws.flags[1] = 0;
    ws.flags[2] = wb[49];
    ws.flags[3] = wb[54];
    ws.flags[5] = 0;
    ws.flags[6] = 0;
    ws.flags[7] = wb[51];
    ws.flags[8] = wb[52];
    ws.flags[9] = wb[52] & wb[55];
    ws.flags[10] = wb[55];
    ws.pickups_saved = [wb[0], wb[1], wb[2], wb[3], wb[4], wb[5], wb[6], wb[7], wb[8], 0];
    ws.pickups_touched = new Array(10).fill(0);
    const time = wiiTtTime(wb);
    if (time === null || !Number.isFinite(time) || !(time > 0 && time < 100000)) {
      ws.best_time = 0;
      ws.time_attack_medal = -1;
    } else {
      ws.best_time = time;
      ws.time_attack_medal = wb[47] === 1 ? 3 : 2;
    }
  }

  // HD-exklusive Areale (Wolken-Intro, Welt 9, Goldener Tempel) haben keinen Wii-Rekord.
  const countedMapped = [];
  let fullyCleared = MAPPED_HD.size > 0;
  for (const hdR of MAPPED_HD) {
    const ws = wsAll[hdR];
    if (ws.flags[4]) countedMapped.push(hdR);
    if (!(ws.flags[0] === 1)) fullyCleared = false;
  }
  let mirrorDone = countedMapped.length > 0;
  for (const hdR of countedMapped) {
    if (!(wsAll[hdR].flags[10] === 1)) { mirrorDone = false; break; }
  }
  if (fullyCleared) {
    for (let hdR = 0; hdR < wsAll.length; hdR++) {
      if (MAPPED_HD.has(hdR)) continue;
      const ws = wsAll[hdR];
      ws.flags[2] = 1;
      ws.flags[0] = 1;
      if (ws.flags[13] && mirrorDone) ws.flags[10] = 1;
    }
  }

  // Kopfwerte aus den Level-Ständen berechnen (wie ComputeGameProgress im Spiel).
  const count = (fn) => wsAll.reduce((a, w) => a + (fn(w) ? 1 : 0), 0);
  s.worlds_completed = count(w => w.flags[4] && w.flags[0] && !w.flags[5]);
  s.mirrored_worlds_completed = count(w => w.flags[4] && w.flags[10]);
  const kong = wsAll.filter(w => w.flags[11]);
  const puzzle = wsAll.filter(w => w.flags[12]);
  const mirror = wsAll.filter(w => w.flags[13]);
  const tt = wsAll.filter(w => w.flags[14]);
  s.head_bools[0] = s.mirrored_worlds_completed > 0 ? 1 : 0;
  s.head_bools[1] = 1;
  s.head_bools[2] = 0;
  s.head_bools[4] = (kong.length > 0 && kong.every(w => w.flags[8])) ? 1 : 0;
  s.head_bools[5] = (kong.length > 0 && kong.every(w => w.flags[9])) ? 1 : 0;
  s.head_bools[6] = (puzzle.length > 0 && puzzle.every(w => w.flags[7])) ? 1 : 0;
  s.head_bools[7] = (mirror.length > 0 && mirror.every(w => w.flags[10])) ? 1 : 0;
  s.head_bools[8] = 0;
  s.medal_completion = tt.length ? Math.min(3, ...tt.map(w => w.time_attack_medal)) : -1;
  const countedTotal = count(w => w.flags[4]);
  s.head_bools[3] = (countedTotal > 0 && s.worlds_completed === countedTotal) ? 1 : 0;

  // Galerie-Extras nur bei komplettem Save mit allen Puzzleteilen.
  const wiiPuzzle = [...MAPPED_HD].map(hdR => wsAll[hdR]).filter(w => w.flags[12]);
  const wiiAllPickups = fullyCleared && wiiPuzzle.length > 0 && wiiPuzzle.every(w => w.flags[7]);
  s.extras = s.extras.map((_, i) => (wiiAllPickups && FULL_EXTRAS_SET.has(i)) ? 1 : 0);
  s.new_extra_items = new Array(s.new_extra_items.length).fill(0);

  // Inventar aus GMST und Fortschritt.
  const setItem = (idx, value) => {
    const cap = Math.max(0, s.inventory[idx][2]);
    const v = Math.max(0, Math.min(Math.trunc(value), cap));
    s.inventory[idx] = [v, v, cap];
  };
  setItem(0, gmst.bananas);
  setItem(1, gmst.coins);
  setItem(11, gmst.lives);
  setItem(54, s.head_bools[0] ? 1 : 0);
  setItem(55, s.head_bools[3] ? 1 : 0);
  for (let i = 29; i < 37; i++) setItem(i, fullyCleared ? 1 : 0);
  for (let i = 37; i < 40; i++) setItem(i, fullyCleared ? 2 : 0);
  for (let i = 40; i < 48; i++) setItem(i, fullyCleared ? 1 : 0);

  // Startbereich, Extras-Typ und Spielzeit aus GMST.
  if (gmst.area >= 0 && gmst.area <= 9) s.current_area = gmst.area;
  if (gmst.extra >= 0 && gmst.extra <= 11) s.current_extra = gmst.extra;
  const hours = gmst.playtime_hours;
  if (Number.isFinite(hours) && hours >= 0 && hours < 100000) s.play_time = hours * 3600;
  s.rule_type = 0;
  s.has_been_in_shop = (fullyCleared || s.worlds_completed > 0) ? 1 : 0;
  s.saw_tikitong_core = s.head_bools[3] ? 1 : 0;
  s.saw_golden_temple_unlock = fullyCleared ? 1 : 0;
  s.saw_golden_temple_fail_unlock = 0;
  if (fullyCleared) s.memory_relays = FULL_MEMORY_RELAYS.slice();
}

function formatHours(h) {
  if (!Number.isFinite(h)) return "?";
  return h.toFixed(2).replace(".", ",");
}

// Hauptfunktion: Wii save.bin oder data.bin -> Switch slot_0.dat (HD v2, 7603 Byte).
function convertWiiToHd(input) {
  const kind = detectKind(input);
  if (kind === "hd") throw new Error("Die Datei ist schon ein Switch-HD-Save.");
  let save;
  let source = "";
  if (kind === "wii_save") {
    save = input;
    source = "Wii save.bin";
  } else if (kind === "wii_data") {
    const parts = extractSaveBin(input);
    save = parts.save;
    source = "Wii data.bin" + (parts.gameId ? " (" + parts.gameId + ")" : "");
  } else {
    throw new Error("Unbekannte Datei (" + input.length + " Byte). Erwartet wird eine Wii save.bin (81920 Byte) oder eine data.bin.");
  }
  if (save.length !== WII_SIZE) throw new Error("Die save.bin hat die falsche Größe (" + save.length + " Byte).");
  const slotIndex = wiiSlotIndex(save);
  if (slotIndex < 0) throw new Error("Kein gültiger Wii-Spielstand gefunden (GMST fehlt).");
  const slot = save.slice(slotIndex * WII_SLOT_SIZE, (slotIndex + 1) * WII_SLOT_SIZE);
  const gmst = wiiGmst(slot);

  const s = parseHD(fromBase64(TEMPLATE_B64));
  setHdVersion(s, 2);
  applyWiiSave(s, slot, gmst);
  const bytes = serializeHD(s);
  if (bytes.length !== SIZE_HD_V2) throw new Error("Interner Fehler: falsche Dateigröße (" + bytes.length + ").");

  const pickups = s.world_states.reduce((a, w) => a + w.pickups_saved.slice(0, 9).reduce((x, y) => x + y, 0), 0);
  const kongDone = s.world_states.filter(w => w.flags[8]).length;
  const allDone = s.world_states.filter(w => w.flags[7]).length;
  const extras = s.extras.reduce((a, v) => a + (v ? 1 : 0), 0);
  const lines = [
    "Quelle: " + source + ", Wii-Slot " + (slotIndex + 1),
    "Spielzeit: " + formatHours(gmst.playtime_hours) + " Stunden",
    "Fortschritt: " + s.worlds_completed + " Level normal, " + s.mirrored_worlds_completed + " im Spiegel",
    "Puzzleteile: " + pickups,
    "Level mit allen KONG-Buchstaben: " + kongDone,
    "Level mit allem (AllPickups): " + allDone,
    "Galerie-Extras: " + extras,
    "Datei: " + bytes.length + " Byte (HD v2)"
  ];
  const stats = {
    sourceKind: kind === "wii_data" ? "data.bin" : "save.bin",
    source: source,
    slot: slotIndex + 1,
    hours: gmst.playtime_hours,
    worldsCompleted: s.worlds_completed,
    mirroredCompleted: s.mirrored_worlds_completed,
    pickups: pickups,
    kongDone: kongDone,
    allDone: allDone,
    extras: extras,
    cleared: s.head_bools[3] === 1,
    size: bytes.length
  };
  return { bytes, summary: lines.join("\n"), cleared: s.head_bools[3] === 1, stats: stats };
}
