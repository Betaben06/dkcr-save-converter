#!/usr/bin/env python3
"""DKCR Save-Konverter (3DS -> Switch HD, Wii -> Switch HD) und Info-Tool.

Beispiele:
    py -3 dkcr_save.py info samples/3ds_catbox.dat
    py -3 dkcr_save.py convert samples/3ds_catbox.dat -o slot_0.dat
    py -3 dkcr_save.py convert samples/3ds_catbox.dat -o slot_0.dat --version 2
    py -3 dkcr_save.py convert samples/wii_gf_21454.bin -o slot_0.dat
    py -3 dkcr_save.py selftest

Das Skript braucht nur Python 3 und die Dateien im Ordner "templates".
"""
from __future__ import annotations

import argparse
import math
import struct
import sys
from pathlib import Path

import hd_format

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_V1 = BASE_DIR / "templates" / "hd_base_v1.dat"
TEMPLATE_V2 = BASE_DIR / "templates" / "hd_base_v2.dat"
FRESH_V1 = BASE_DIR / "templates" / "hd_fresh_v1.dat"

# --- Groessen ---
SIZE_3DS = 8960          # 0x2300, slot0.dat / slot1.dat
SIZE_HD_V1 = 7531        # 0x1D6B
SIZE_HD_V2 = 7603        # 0x1DB3

# --- 3DS-Layout ---
D3_MAGIC = 0x40          # "HSCM" bei 0x40
D3_REC_BASE = 0x960      # 89 Level-Rekorde a 72 Byte: 4 Byte ID + Status t0..t67
D3_REC = 72
D3_REC_COUNT = 89
D3_SPECIAL = 0x2268      # Spezial-Rekord (ID 806c57c1) hinter den Level-Rekorden

# --- HD-Layout ---
# 89 Level-Rekorde a 71 Byte ab HD_REC_BASE: 4 Byte Level-ID + Status s0..s66,
# danach 219 Byte Trailer. Gleiche Reihenfolge und IDs wie im 3DS-Save.
HD_REC_BASE = {1: 0x3E1, 2: 0x429}
HD_REC = 71
HD_REC_COUNT = 89
HD_TRAILER = {1: 0x1C90, 2: 0x1CD8}

# --- Wii-Layout ---
WII_SLOT_SIZE = 0x644D          # 25677, ein Slot in save.bin (3 Slots)
WII_GMST = 0x1317              # Beginn GMST im Slot
WII_OPTN = 0x13DB              # Beginn OPTN im Slot
WII_BASE = 0x1444              # Beginn des Rekordarrays
WII_REC = 0xAC                  # 172 Byte pro Rekord
WII_REC_COUNT = 83             # rec0..rec82 (rec0 = Spieler, rec46/rec67 = leer)

# HD-Inventar v2 hat 6 Eintraege mehr als v1 (Dixie/Cranky).
V2_EXTRA_INVENTORY = [(0, 0, 9), (0, 0, 9), (0, 0, 9), (0, 0, 9), (0, 0, 99), (0, 0, 99)]

# Alle Galerie-Extras (mExtras) eines vollstaendigen HD-Saves (HD-200%/HD-300%-Beispiel).
FULL_EXTRAS = [
    0, 1, 2, 3, 4, 5, 6, 7, 8, 12, 13, 14, 15, 16, 17, 18,
    24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 36, 37, 38, 39, 40, 41, 42, 43, 44, 47,
    48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 60, 61, 62, 63, 64, 65, 66, 67,
    72, 73, 74, 75, 76, 77, 78, 79, 84, 85, 86, 87, 88, 89, 90, 91, 92,
    98, 110, 111, 112, 113, 114, 115, 116, 117, 118,
]
# mMemoryRelays in allen fortgeschrittenen HD-Beispielen (100%, 200%, 300%).
FULL_MEMORY_RELAYS = bytes.fromhex("deffbaffff07f803")

# Wii-Rekord -> HD-Rekord (80 Level).
# Wii-Rekord r = (LevelOffset - 0x1c) // 0x38 + 1 aus den Level-Daten des Spiels.
# Geprueft gegen HD-200%/HD-300%-Saves: Puzzleteile, KONG, Mystery, Spiegel
# stimmen bei allen 80 Leveln ueberein. HD-Areale ohne Wii-Gegenstueck:
# 13 (CloudIntro), 80..86 und 88 (Welt 9) und 89 (Goldener Tempel).
WII_TO_HD = {
     1: 11,      2: 27,      3:  5,      4: 70,      5: 51,      6: 16,
     7: 35,      8: 64,      9: 61,     10: 71,     11: 47,     12:  0,
    13: 59,     14: 32,     15: 79,     16: 60,     17: 67,     18: 31,
    19: 49,     20: 43,     21: 66,     22:  3,     23: 38,     24: 44,
    25: 58,     26:  7,     27: 57,     28: 33,     29: 75,     30: 52,
    31: 45,     32:  4,     33: 69,     34: 74,     35: 56,     36: 40,
    37: 41,     38:  2,     39:  9,     40: 19,     41:  6,     42: 53,
    43:  1,     44: 42,     45: 23,     47: 25,     48: 18,     49: 72,
    50: 39,     51: 14,     52: 62,     53: 65,     54: 50,     55: 76,
    56: 78,     57: 68,     58: 20,     59: 46,     60:  8,     61: 63,
    62: 21,     63: 77,     64: 34,     65: 37,     66: 55,     68: 54,
    69: 30,     70: 36,     71: 73,     72: 29,     73: 10,     74: 48,
    75: 26,     76: 15,     77: 22,     78: 87,     79: 17,     80: 28,
    81: 24,     82: 12,
}


class SaveError(Exception):
    pass


def detect_kind(data: bytes) -> str:
    """'3ds', 'hd', 'wii_save', 'wii_data', or 'unknown'."""
    if len(data) == SIZE_3DS and data[D3_MAGIC:D3_MAGIC + 4] == b"HSCM":
        return "3ds"
    if len(data) in (SIZE_HD_V1, SIZE_HD_V2) and data[:4] == b"DHKD":
        return "hd"
    if len(data) == 81920:
        return "wii_save"
    if len(data) > 0xF0C0 and data[0xF0C4:0xF0C6] == b"Bk":
        return "wii_data"
    return "unknown"


def hd_version(data: bytes) -> int:
    if len(data) == SIZE_HD_V2:
        return 2
    if len(data) == SIZE_HD_V1:
        return 1
    raise SaveError("Das ist kein HD-Save (Groesse muss 7531 oder 7603 Byte sein).")


# ----------------------------------------------------------------------------
# 3DS lesen
# ----------------------------------------------------------------------------

def parse_3ds(data: bytes) -> dict:
    if len(data) != SIZE_3DS:
        raise SaveError(f"3DS-Save muss {SIZE_3DS} Byte gross sein, ist aber {len(data)}.")
    if data[D3_MAGIC:D3_MAGIC + 4] != b"HSCM":
        raise SaveError("Kein 3DS-Save: Kennung HSCM fehlt.")
    records = [
        data[D3_REC_BASE + k * D3_REC:D3_REC_BASE + (k + 1) * D3_REC]
        for k in range(D3_REC_COUNT)
    ]
    return {"records": records, "special": data[D3_SPECIAL:D3_SPECIAL + D3_REC]}


def summarize_3ds(data: bytes) -> str:
    lv = [r[4:] for r in parse_3ds(data)["records"]]
    lines = [
        f"3DS-Save ({SIZE_3DS} Byte)",
        f"  Level-Records: {sum(1 for t in lv if t[4])} von {D3_REC_COUNT} vorhanden",
        f"  Level komplett: {sum(1 for t in lv if t[7])}",
        f"  KONG-Buchstaben: {sum(1 for t in lv if t[8])}",
        f"  KONG-Buchstaben (Spiegel): {sum(1 for t in lv if t[9])}",
        f"  Puzzleteile gesammelt: {sum(1 for t in lv for b in range(15, 24) if t[b])}",
    ]
    return "\n".join(lines)


# ----------------------------------------------------------------------------
# HD lesen
# ----------------------------------------------------------------------------

def parse_hd(data: bytes) -> hd_format.HDSave:
    return hd_format.parse(data)


def summarize_hd(data: bytes) -> str:
    s = parse_hd(data)
    ws = s.world_states
    ver = 1 if s.version == hd_format.VERSION_1 else 2
    top = max(ws, key=lambda w: w.best_time)
    lines = [
        f"Switch-HD-Save (Version {ver}, {len(data)} Byte)",
        f"  Fortschritt: {s.worlds_completed} Level normal, {s.mirrored_worlds_completed} im Spiegel",
        f"  Level komplett (AllPickups): {sum(1 for w in ws if w.flags[7])}",
        f"  KONG-Buchstaben: {sum(1 for w in ws if w.flags[8])}, KONG im Spiegel: {sum(1 for w in ws if w.flags[9])}",
        f"  Puzzleteile: {sum(sum(1 for x in w.pickups_saved[:9] if x) for w in ws)}",
        f"  Zeitrennen mit Eintrag: {sum(1 for w in ws if w.time_attack_medal >= 0)}"
        + (f", beste Zeit: {top.best_time:.2f} s" if top.best_time > 0 else ""),
        f"  Spielzeit: {s.play_time:.0f} s, Galerie-Extras: {sum(s.extras)}, Regeln: {s.rule_type}",
        f"  Spielstand: {s.inventory[1][0]} Muenzen, {s.inventory[11][0]} Leben, {s.inventory[0][0]} Bananen",
    ]
    return "\n".join(lines)


# ----------------------------------------------------------------------------
# 3DS -> HD
# ----------------------------------------------------------------------------

def convert_3ds_to_hd(data: bytes, template: bytes) -> bytes:
    """3DS-Save in ein HD-Save verwandeln. template ist ein HD-Save (v1 oder v2)."""
    ver = hd_version(template)
    s = parse_3ds(data)
    out = bytearray(template)
    base = HD_REC_BASE[ver]
    for k in range(D3_REC_COUNT):
        t = s["records"][k][4:]                 # 3DS-Status t0..t67
        off = base + k * HD_REC
        rec = bytearray(out[off:off + HD_REC])
        if k == 0:
            rec[4 + 3] = 0                       # s3
            rec[4 + 47:4 + 51] = t[36:40]        # s47..s50: Zeit (nur Level 1-1)
        else:
            rec[4:4 + 3] = t[0:3]                # s0..s2
            rec[4 + 3] = 1 if k == 1 else t[3]   # s3
            rec[4 + 47:4 + 51] = b"\x00\x00\x00\x00"
            rec[4 + 51:4 + 55] = b"\xff\xff\xff\xff"   # s51..s54: kein Zeitrennen
        rec[4 + 4] = t[4]                        # s4: Level da
        rec[4 + 5] = 0                           # s5
        rec[4 + 7:4 + 15] = bytes(t[7:15])       # s7..s14  (s6 bleibt aus der Vorlage)
        rec[4 + 19] = 0                          # s19
        rec[4 + 20] = 0                          # s20
        rec[4 + 21:4 + 30] = bytes(t[15:24])     # s21..s29: Puzzleteile 1..9
        rec[4 + 30] = 0                          # s30
        out[off:off + HD_REC] = rec
    # Trailer: die drei Bytes ab +4 sind eine Kopie von t0..t2 des Spezial-Rekords.
    tr = HD_TRAILER[ver]
    out[tr + 4:tr + 7] = s["special"][4:7]
    return bytes(out)


# ----------------------------------------------------------------------------
# Wii -> HD
# ----------------------------------------------------------------------------

def _wii_save_bytes(data: bytes) -> bytes:
    """save.bin (81920 Byte) aus save.bin oder data.bin holen."""
    kind = detect_kind(data)
    if kind == "wii_save":
        return data
    if kind == "wii_data":
        import wii_container
        files = wii_container.read_data_bin_bytes(data)
        save = files.get("save.bin")
        if save is None:
            raise SaveError("Keine save.bin im Wii-Container.")
        return save
    raise SaveError("Kein Wii-Save (save.bin oder data.bin).")


def _set_hd_version(s: hd_format.HDSave, version: int) -> None:
    """HD-Save-Objekt auf v1 (56 Inventar-Slots) oder v2 (62) umstellen."""
    if version == 2 and s.version == hd_format.VERSION_1:
        s.version = hd_format.VERSION_2
        s.inventory = list(s.inventory) + list(V2_EXTRA_INVENTORY)
    elif version == 1 and s.version == hd_format.VERSION_2:
        s.version = hd_format.VERSION_1
        s.inventory = list(s.inventory)[:56]


def _apply_wii_save(s: hd_format.HDSave, data: bytes) -> None:
    """Fortschritt, Kopf und Inventar aus dem Wii-Save in das HD-Objekt schreiben."""
    recs = parse_wii_save(data)
    gmst = wii_gmst(data)
    mapped = set(WII_TO_HD.values())
    ws_all = s.world_states

    for wii_r, hd_r in WII_TO_HD.items():
        src = recs[wii_r]
        wb = wii_rec_bits(src)
        ws = ws_all[hd_r]
        # Feste Level-Eigenschaften (s4, s11, s12, s13, s14) bleiben aus der Vorlage.
        ws.flags[0] = int(wb[50])            # AreaCompleted
        ws.flags[1] = 0                      # AreaRecentlyCompleted
        ws.flags[2] = int(wb[49])            # AreaUnlocked
        ws.flags[3] = int(wb[54])            # Revealed (Mystery / Schluessel)
        ws.flags[5] = 0                      # SuperGuideUsed
        ws.flags[6] = 0                      # SuperGuideDeathCount
        ws.flags[7] = int(wb[51])            # AllPickupsAcquired
        ws.flags[8] = int(wb[52])            # AllKongLettersAcquired
        ws.flags[9] = int(wb[52]) & int(wb[55])   # AllMirrorKongLettersAcquired
        ws.flags[10] = int(wb[55])           # MirrorModeCompleted
        ws.pickups_saved = [int(wb[i]) for i in range(9)] + [0]
        ws.pickups_touched = [0] * 10
        time = wii_tt_time(src)
        if time is None or not math.isfinite(time) or not (0.0 < time < 100000.0):
            ws.best_time = 0.0
            ws.time_attack_medal = -1
        else:
            ws.best_time = float(time)
            ws.time_attack_medal = 3 if wb[47] == "1" else 2

    # HD-exklusive Areale (CloudIntro 13, Welt 9: 80..86 und 88, Goldener Tempel 89)
    # haben keinen Wii-Rekord. Bei komplett durchgespieltem Wii-Save werden sie
    # freigeschaltet und als geschafft uebernommen; Puzzleteile, Zeiten und
    # Medaillen bleiben dort leer.
    counted_mapped = [hd_r for hd_r in mapped if ws_all[hd_r].flags[4]]
    fully_cleared = bool(mapped) and all(ws_all[hd_r].flags[0] for hd_r in mapped)
    mirror_done = bool(counted_mapped) and all(ws_all[hd_r].flags[10] for hd_r in counted_mapped)
    if fully_cleared:
        for hd_r in range(hd_format.WS_COUNT):
            if hd_r in mapped:
                continue
            ws = ws_all[hd_r]
            ws.flags[2] = 1                  # AreaUnlocked
            ws.flags[0] = 1                  # AreaCompleted
            if ws.flags[13] and mirror_done:
                ws.flags[10] = 1             # Spiegelmodus geschafft

    # Kopfwerte aus den WorldStates berechnen (gleiche Regeln wie ComputeGameProgress
    # im Spiel): Welten zaehlen, "alles gefunden"-Flags, Medaillen-Minimum.
    s.worlds_completed = sum(1 for w in ws_all if w.flags[4] and w.flags[0] and not w.flags[5])
    s.mirrored_worlds_completed = sum(1 for w in ws_all if w.flags[4] and w.flags[10])
    kong = [w for w in ws_all if w.flags[11]]
    puzzle = [w for w in ws_all if w.flags[12]]
    mirror = [w for w in ws_all if w.flags[13]]
    tt = [w for w in ws_all if w.flags[14]]
    s.head_bools[0] = 1 if s.mirrored_worlds_completed > 0 else 0   # mMirrorModeInfoShown
    s.head_bools[1] = 1                                            # mIsDKPresent
    s.head_bools[2] = 0                                            # mIsSecondPlayerPresent
    s.head_bools[4] = int(bool(kong) and all(w.flags[8] for w in kong))
    s.head_bools[5] = int(bool(kong) and all(w.flags[9] for w in kong))
    s.head_bools[6] = int(bool(puzzle) and all(w.flags[7] for w in puzzle))
    s.head_bools[7] = int(bool(mirror) and all(w.flags[10] for w in mirror))
    s.head_bools[8] = 0                                            # mIsFirstPlayerSpawn
    s.medal_completion = min([3] + [w.time_attack_medal for w in tt]) if tt else -1
    counted_total = sum(1 for w in ws_all if w.flags[4])
    s.head_bools[3] = int(counted_total > 0 and s.worlds_completed == counted_total)

    # Galerie-Extras: nur bei komplett gesammelten Puzzleteilen des Wii-Saves
    # werden alle 81 Galerie-Eintraege freigeschaltet (Teil-Saves: keine).
    wii_puzzle = [ws_all[hd_r] for hd_r in mapped if ws_all[hd_r].flags[12]]
    wii_all_pickups = (fully_cleared and bool(wii_puzzle)
                       and all(w.flags[7] for w in wii_puzzle))
    full_set = set(FULL_EXTRAS)
    s.extras = [1 if (wii_all_pickups and i in full_set) else 0
                for i in range(len(s.extras))]
    s.new_extra_items = [0] * len(s.new_extra_items)

    # Inventar aus GMST (Bananen, Muenzen, Leben) und Fortschritt (Keys, Awards).
    def set_item(idx: int, value: int) -> None:
        cap = max(0, s.inventory[idx][2])
        v = max(0, min(int(value), cap))
        s.inventory[idx] = (v, v, cap)

    set_item(0, gmst["bananas"])
    set_item(1, gmst["coins"])
    set_item(11, gmst["lives"])
    set_item(54, 1 if s.head_bools[0] else 0)   # Award_MirrorMode
    set_item(55, 1 if s.head_bools[3] else 0)   # Award_TikiTong
    for i in range(29, 37):                     # TrophyKey1..8
        set_item(i, 1 if fully_cleared else 0)
    for i in range(37, 40):                     # FactoryKey1..3
        set_item(i, 2 if fully_cleared else 0)
    for i in range(40, 48):                     # WorldMapKey1..8
        set_item(i, 1 if fully_cleared else 0)

    # Kopf-/Optionswerte: GMST liefert Bereich, Extra-Typ und Spielzeit (Stunden).
    if 0 <= gmst["area"] <= 9:
        s.current_area = gmst["area"]
    if 0 <= gmst["extra"] <= 11:
        s.current_extra = gmst["extra"]
    hours = gmst["playtime_hours"]
    if math.isfinite(hours) and 0.0 <= hours < 100000.0:
        s.play_time = float(hours * 3600.0)
    s.rule_type = 0                             # Wii kennt keinen "Neuen Modus"
    s.has_been_in_shop = 1 if (fully_cleared or s.worlds_completed > 0) else 0
    s.saw_tikitong_core = 1 if s.head_bools[3] else 0
    s.saw_golden_temple_unlock = 1 if fully_cleared else 0
    s.saw_golden_temple_fail_unlock = 0
    if fully_cleared:
        s.memory_relays = FULL_MEMORY_RELAYS


# Feste Level-Eigenschaften, die aus einer eigenen Vorlage uebernommen werden duerfen.
WII_TEMPLATE_FLAGS = (4, 11, 12, 13, 14)


def _take_template_static(s: hd_format.HDSave, tpl: hd_format.HDSave) -> None:
    """Aus einer eigenen Vorlage nur feste Daten uebernehmen: Level-Eigenschaften
    (Flags 4, 11, 12, 13, 14), active_bits, Name-Hashes und Inventar-Maxima.
    Fortschritt, Kopf, Optionen, Turbo und die HD-exklusiven Areale bleiben frisch."""
    for ws, src in zip(s.world_states, tpl.world_states):
        for idx in WII_TEMPLATE_FLAGS:
            ws.flags[idx] = src.flags[idx]
        ws.active_bits = src.active_bits
        ws.name_hash = src.name_hash
    for i in range(min(len(s.inventory), len(tpl.inventory))):
        a, b, _cap = s.inventory[i]
        s.inventory[i] = (a, b, max(0, tpl.inventory[i][2]))


def convert_wii_to_hd(data: bytes, template: bytes | None = None,
                      version: int | None = None) -> bytes:
    """Wii-Save in ein HD-Save verwandeln.

    Basis ist immer der frische HD-Save templates/hd_fresh_v1.dat. Eine eigene Vorlage
    liefert nur feste Level-Eigenschaften, active_bits und Inventar-Maxima (und ohne
    version-Angabe deren HD-Version). version 1 oder 2 waehlt das HD-Format
    (Standard ohne Vorlage: 2). Fortschritt und Kopf kommen nur aus dem Wii-Save.
    """
    save = _wii_save_bytes(data)
    s = hd_format.parse(FRESH_V1.read_bytes())
    if template is not None:
        tpl = hd_format.parse(template)
        if version is None:
            version = 2 if tpl.version == hd_format.VERSION_2 else 1
        _take_template_static(s, tpl)
    else:
        version = version or 2
    _set_hd_version(s, version)
    _apply_wii_save(s, save)
    return hd_format.serialize(s)


# ----------------------------------------------------------------------------
# Info fuer Wii
# ----------------------------------------------------------------------------

def _wii_slots(data: bytes) -> list[bytes]:
    """Die drei Slots (je 0x644D Byte) aus save.bin holen."""
    if len(data) < 3 * WII_SLOT_SIZE:
        raise SaveError(f"Wii save.bin ist zu kurz ({len(data)} Byte).")
    return [data[k * WII_SLOT_SIZE:(k + 1) * WII_SLOT_SIZE] for k in range(3)]


def wii_slot_index(data: bytes) -> int:
    """Nummer (0..2) des aktiven Spielstands (Slot mit GMST-Kennung)."""
    for k, slot in enumerate(_wii_slots(data)):
        if slot[WII_GMST:WII_GMST + 4] == b"GMST":
            return k
    return 0


def _wii_slot(data: bytes) -> bytes:
    """Aktiven Slot (0x644D Byte) aus einem Wii save.bin holen."""
    return _wii_slots(data)[wii_slot_index(data)]


def wii_gmst(data: bytes) -> dict:
    """Kopfwerte aus GMST des aktiven Slots lesen."""
    g = _wii_slot(data)[WII_GMST:WII_OPTN]
    if g[:4] != b"GMST":
        raise SaveError("GMST-Kennung im Wii-Save fehlt.")
    return {
        "area": struct.unpack_from(">I", g, 0x04)[0],
        "extra": struct.unpack_from(">I", g, 0x08)[0],
        "bananas": struct.unpack_from(">I", g, 0x0C)[0],
        "coins": struct.unpack_from(">I", g, 0x10)[0],
        "lives": struct.unpack_from(">I", g, 0x14)[0],
        "playtime_hours": struct.unpack_from(">f", g, 0x94)[0],
    }


def wii_rec_bits(rec: bytes) -> str:
    return "".join(format(b, "08b") for b in rec[:7])


def wii_bit(rec: bytes, idx: int) -> int:
    return int(wii_rec_bits(rec)[idx])


def wii_tt_time(rec: bytes):
    """Zeitrennen-Zeit (Sekunden) oder None."""
    s = wii_rec_bits(rec)
    if s[47] != "1" and s[48] != "1":
        return None
    bits = s[10:42]
    raw = bytes(int(bits[i:i + 8], 2) for i in range(0, 32, 8))
    return struct.unpack(">f", raw)[0]


def parse_wii_save(data: bytes) -> list:
    slot = _wii_slot(data)
    return [slot[WII_BASE + k * WII_REC:WII_BASE + (k + 1) * WII_REC]
            for k in range(WII_REC_COUNT)]


def summarize_wii_save(data: bytes) -> str:
    recs = parse_wii_save(data)
    gmst = wii_gmst(data)
    # rec0 ist der Spezial-/Spieler-Rekord; rec46 und rec67 sind ungenutzt.
    level_recs = [r for k, r in enumerate(recs) if k not in (0, 46, 67)]
    lines = [
        f"Wii-Save (save.bin, 81920 Byte, Slot {wii_slot_index(data) + 1} aktiv) erkannt.",
        f"  Spielzeit: {gmst['playtime_hours']:.2f} Stunden",
        f"  Bereich/Extra: {gmst['area']}/{gmst['extra']}, Muenzen: {gmst['coins']},"
        f" Leben: {gmst['lives']}, Bananen: {gmst['bananas']}",
        f"  Level-Rekorde: {len(level_recs)}",
        f"  Level freigeschaltet: {sum(wii_bit(r, 49) for r in level_recs)}",
        f"  Level geschafft: {sum(wii_bit(r, 50) for r in level_recs)}",
        f"  Level komplett: {sum(wii_bit(r, 51) for r in level_recs)}",
        f"  KONG-Buchstaben: {sum(wii_bit(r, 52) for r in level_recs)}",
        f"  Puzzleteile gesammelt: {sum(wii_bit(r, i) for r in level_recs for i in range(9))}",
        f"  Spiegelmodus geschafft: {sum(wii_bit(r, 55) for r in level_recs)}",
        f"  Zeitrennen mit Eintrag: {sum(1 for r in level_recs if wii_tt_time(r) is not None)}",
    ]
    return "\n".join(lines)


def summarize_wii(data: bytes) -> str:
    kind = detect_kind(data)
    if kind == "wii_save":
        try:
            return summarize_wii_save(data)
        except Exception as exc:  # noqa: BLE001
            return f"Wii-Save (save.bin, 81920 Byte) erkannt, Lesen fehlgeschlagen: {exc}"
    if kind == "wii_data":
        try:
            import wii_container
            files = wii_container.read_data_bin_bytes(data)
            meta = files.pop("__meta__", {})
            files.pop("__banner__", None)
            save = files.get("save.bin")
            if save is None:
                raise SaveError("Keine save.bin im Container.")
            lines = [
                "Wii data.bin erkannt (entschluesselt).",
                f"  Titel-ID: {meta.get('title_id', '?')}  Spiel-ID: {meta.get('game_id', '?')}",
            ]
            for name, blob in files.items():
                if name == "save.bin":
                    continue
                lines.append(f"  Datei: {name} ({len(blob)} Byte)")
            lines.append(summarize_wii_save(save))
            return "\n".join(lines)
        except Exception as exc:  # noqa: BLE001
            return f"Wii data.bin erkannt, aber Lesen fehlgeschlagen: {exc}"
    return ""


# ----------------------------------------------------------------------------
# Selftest
# ----------------------------------------------------------------------------

def _expected_hd_flags(wb: str, base: list[int]) -> list[int]:
    """Erwartete HD-Flags eines Wii-Levels: b50/b49/b54/b51/b52/b55 + feste Flags."""
    return [int(wb[50]), 0, int(wb[49]), int(wb[54]), base[4], 0, 0,
            int(wb[51]), int(wb[52]), int(wb[52]) & int(wb[55]), int(wb[55]),
            base[11], base[12], base[13], base[14]]

def selftest() -> int:
    samples = BASE_DIR / "samples"
    d3_200 = samples / "3ds_200" / "DK Country Returns 3D 200%" / "slot0.dat"
    d3_comp = samples / "3ds_jksv" / "DK_Country_Returns_3D" / "dk3d" / "slot0.dat"
    hd_200 = samples / "hd200" / "0x01009D901BC56000 Donkey Kong Country Returns HD" / "0" / "slot_0.dat"
    hd_300 = samples / "hd300" / "slot_0.dat"
    if not (d3_200.exists() and hd_200.exists() and hd_300.exists()):
        print("Selftest: Beispieldateien fehlen, uebersprungen.")
        return 0
    ok = True
    for ver, tpl, ref in ((1, TEMPLATE_V1.read_bytes(), hd_200.read_bytes()),
                          (2, TEMPLATE_V2.read_bytes(), hd_300.read_bytes())):
        out = convert_3ds_to_hd(d3_200.read_bytes(), tpl)
        base = HD_REC_BASE[ver]
        bad = sum(1 for k in range(HD_REC_COUNT) for i in range(HD_REC)
                  if out[base + k * HD_REC + i] != ref[base + k * HD_REC + i]
                  and not (51 <= i <= 58))
        print(f"Selftest v{ver}: 3DS-200% -> HD, Bytes ausserhalb der Zeitrennen-Felder"
              f" anders als Referenz: {bad}")
        ok = ok and bad == 0
    # Wii-200%+Gold -> HD v2 (frische Vorlage): Level, Kopf, Inventar pruefen
    wii_path = samples / "wii_gf_21454.bin"
    if wii_path.exists():
        wii_data = wii_path.read_bytes()
        wii_save = _wii_save_bytes(wii_data)
        out = convert_wii_to_hd(wii_data, version=2)
        s = hd_format.parse(out)
        recs = parse_wii_save(wii_save)
        gmst = wii_gmst(wii_save)
        bad = 0
        for wii_r, hd_r in WII_TO_HD.items():
            ws = s.world_states[hd_r]
            wb = wii_rec_bits(recs[wii_r])
            exp = _expected_hd_flags(wb, ws.flags)
            pu = [int(wb[i]) for i in range(9)] + [0]
            t = wii_tt_time(recs[wii_r])
            exp_t = 0.0 if t is None else t
            exp_m = -1 if t is None else (3 if wb[47] == "1" else 2)
            if (ws.flags != exp or ws.pickups_saved != pu or ws.pickups_touched != [0] * 10
                    or abs(ws.best_time - exp_t) > 1e-4 or ws.time_attack_medal != exp_m):
                bad += 1
        # Kopfwerte, die das Spiel aus den WorldStates berechnet
        bad_head = 0
        if s.worlds_completed != 79 or s.mirrored_worlds_completed != 79:
            bad_head += 1
        if s.head_bools != [1, 1, 0, 1, 1, 1, 0, 1, 0]:
            bad_head += 1
        if abs(s.play_time - gmst["playtime_hours"] * 3600.0) > 0.01:
            bad_head += 1
        if (s.inventory[0][0], s.inventory[1][0], s.inventory[11][0]) != (99, 999, 99):
            bad_head += 1
        if (s.inventory[29][0], s.inventory[37][0], s.inventory[40][0]) != (1, 2, 1):
            bad_head += 1
        if (s.inventory[54][0], s.inventory[55][0]) != (1, 1):
            bad_head += 1
        if sum(s.extras) != len(FULL_EXTRAS):
            bad_head += 1
        if s.rule_type != 0 or s.turbo_mode_played != 0 or s.memory_relays != FULL_MEMORY_RELAYS:
            bad_head += 1
        # Gegenprobe: die 80 Wii-Level muessen dieselben Flags/Puzzleteile haben wie
        # im HD-300%-Beispiel (Zeiten/Medaillen sind vom Spieler und werden nicht verglichen).
        ref = hd_format.parse(hd_300.read_bytes())
        ref_bad = 0
        for hd_r in WII_TO_HD.values():
            a = s.world_states[hd_r]
            b = ref.world_states[hd_r]
            # s6 (SuperGuideDeathCount) ist dynamisch und kommt aus der frischen Vorlage.
            af = a.flags[:6] + [0] + a.flags[7:]
            bf = b.flags[:6] + [0] + b.flags[7:]
            if af != bf or a.pickups_saved != b.pickups_saved or a.name_hash != b.name_hash:
                ref_bad += 1
        # Rueckweg: parse(serialize) muss bytegleich sein
        roundtrip_ok = hd_format.serialize(s) == out
        print(f"Selftest Wii: Wii-200%+Gold -> HD v2, Level mit Abweichung: {bad} von {len(WII_TO_HD)}"
              f", Kopfdaten-Fehler: {bad_head}, Level anders als HD-300%: {ref_bad}"
              f", Roundtrip: {roundtrip_ok}")
        ok = ok and bad == 0 and bad_head == 0 and ref_bad == 0 and roundtrip_ok
        # Teil-Save (synthetisch: nur Level 1-1 geschafft, Rest leer)
        raw = samples / "wii_21329_save.bin"
        if raw.exists():
            partial = bytearray(raw.read_bytes())
            for k in range(1, WII_REC_COUNT):
                if k in (12, 46, 67):
                    continue
                off = WII_BASE + k * WII_REC
                partial[off:off + 7] = b"\x00" * 7
            s_part = hd_format.parse(convert_wii_to_hd(bytes(partial), version=2))
            mapped = set(WII_TO_HD.values())
            extra_locked = all(not s_part.world_states[i].flags[2]
                               for i in range(hd_format.WS_COUNT) if i not in mapped)
            part_ok = (s_part.worlds_completed == 1 and s_part.mirrored_worlds_completed == 1
                       and s_part.head_bools[3] == 0 and extra_locked and sum(s_part.extras) == 0
                       and s_part.inventory[29][0] == 0 and s_part.world_states[0].flags[0] == 1)
            print(f"Selftest Wii Teil-Save: Welten {s_part.worlds_completed},"
                  f" HD-exklusive Areale gesperrt: {extra_locked}, ok: {part_ok}")
            ok = ok and part_ok

            # Bit-Zuordnung einzeln pruefen (Level 1-1 = Wii-Rekord 12)
            base = bytearray(raw.read_bytes())
            for k in range(1, WII_REC_COUNT):
                if k in (46, 67):
                    continue
                off = WII_BASE + k * WII_REC
                base[off:off + 7] = b"\x00" * 7

            def rec_with(bits_set, time=None):
                b = list("0" * 56)
                for i in bits_set:
                    b[i] = "1"
                if time is not None:
                    tbits = "".join(format(x, "08b") for x in struct.pack(">f", time))
                    for i, bit in enumerate(tbits):
                        b[10 + i] = bit
                seven = bytes(int("".join(b[i:i + 8]), 2) for i in range(0, 56, 8))
                d = bytearray(base)
                off = WII_BASE + 12 * WII_REC
                d[off:off + 7] = seven
                return bytes(d)

            # Fall A: nur frei (b49), KONG (b52), Mystery (b54), Teile 1+3, Zeit ohne Gold (b48)
            a = hd_format.parse(convert_wii_to_hd(
                rec_with([0, 2, 48, 49, 52, 54], time=61.5), version=2))
            wa = a.world_states[0]
            ok_a = (wa.flags[0] == 0 and wa.flags[2] == 1 and wa.flags[3] == 1
                    and wa.flags[7] == 0 and wa.flags[8] == 1 and wa.flags[9] == 0
                    and wa.flags[10] == 0 and wa.pickups_saved == [1, 0, 1] + [0] * 7
                    and abs(wa.best_time - 61.5) < 1e-3 and wa.time_attack_medal == 2)
            # Fall B: zusaetzlich geschafft (b50), komplett (b51), Spiegel (b55), Gold (b47)
            b = hd_format.parse(convert_wii_to_hd(
                rec_with([47, 48, 49, 50, 51, 52, 55], time=48.0), version=2))
            wb2 = b.world_states[0]
            ok_b = (wb2.flags[0] == 1 and wb2.flags[2] == 1 and wb2.flags[7] == 1
                    and wb2.flags[8] == 1 and wb2.flags[9] == 1 and wb2.flags[10] == 1
                    and wb2.time_attack_medal == 3 and b.worlds_completed == 1
                    and b.mirrored_worlds_completed == 1)
            print(f"Selftest Wii Bit-Zuordnung: Fall A {ok_a}, Fall B {ok_b}")
            ok = ok and ok_a and ok_b

            # Eigene 300%-Vorlage darf keinen Fortschritt einschleusen
            s_tpl = hd_format.parse(convert_wii_to_hd(
                rec_with([49, 50, 52]), hd_300.read_bytes()))
            mapped = set(WII_TO_HD.values())
            tpl_ok = (s_tpl.version == hd_format.VERSION_2
                      and s_tpl.turbo_mode_played == 0 and s_tpl.turbo_worlds_completed == 0
                      and (s_tpl.sfx_volume, s_tpl.music_volume) == (100, 100)
                      and s_tpl.player_character_types == [0, 0]
                      and s_tpl.desired_world_id == 0x1A55C
                      and s_tpl.last_cloud_world_id == 0xFFFFFFFF
                      and all(not s_tpl.world_states[i].flags[2]
                              and s_tpl.world_states[i].time_attack_medal == -1
                              and not any(s_tpl.world_states[i].pickups_saved)
                              for i in range(hd_format.WS_COUNT) if i not in mapped)
                      and s_tpl.head_bools == [0, 1, 0, 0, 0, 0, 0, 0, 0]
                      and sum(s_tpl.extras) == 0 and s_tpl.rule_type == 0)
            print(f"Selftest Wii mit 300%-Vorlage ohne Fortschritt-Leck: {tpl_ok}")
            ok = ok and tpl_ok
    # Echter Wii-Teil-Save (Dolphin, PAL): 27 Level geschafft (23 gezaehlt, 4 nicht
    # gezaehlte Level/Bosse), 85 Puzzleteile, 13 Level mit allen KONG-Buchstaben,
    # keine Zeiten, kein Spiegel.
    user_path = samples / "wii_user_dolphin_save.bin"
    if user_path.exists():
        u_raw = user_path.read_bytes()
        u_recs = parse_wii_save(u_raw)
        u_gmst = wii_gmst(u_raw)
        u_out = convert_wii_to_hd(u_raw, version=2)
        u = hd_format.parse(u_out)
        u_bad = 0
        for wii_r, hd_r in WII_TO_HD.items():
            ws = u.world_states[hd_r]
            wb = wii_rec_bits(u_recs[wii_r])
            if (ws.flags != _expected_hd_flags(wb, ws.flags) or ws.pickups_saved != [int(wb[i]) for i in range(9)] + [0]
                    or ws.pickups_touched != [0] * 10 or ws.best_time != 0.0
                    or ws.time_attack_medal != -1):
                u_bad += 1
        u_mapped = set(WII_TO_HD.values())
        u_hd_only_locked = all(not u.world_states[i].flags[2] and not u.world_states[i].flags[0]
                               and u.world_states[i].time_attack_medal == -1
                               and not any(u.world_states[i].pickups_saved)
                               for i in range(hd_format.WS_COUNT) if i not in u_mapped)
        u_ok = (u_bad == 0 and u_hd_only_locked and len(u_out) == SIZE_HD_V2
                and u.worlds_completed == 23 and u.mirrored_worlds_completed == 0
                and u.head_bools == [0, 1, 0, 0, 0, 0, 0, 0, 0]
                and u.medal_completion == -1 and sum(u.extras) == 0
                and (u.inventory[0][0], u.inventory[1][0], u.inventory[11][0]) == (0, 12, 3)
                and u.inventory[29][0] == 0 and (u.inventory[54][0], u.inventory[55][0]) == (0, 0)
                and (u.current_area, u.current_extra) == (u_gmst["area"], u_gmst["extra"])
                and abs(u.play_time - u_gmst["playtime_hours"] * 3600.0) < 0.01
                and sum(sum(w.pickups_saved[:9]) for w in u.world_states) == 85
                and sum(w.flags[8] for w in u.world_states) == 13
                and sum(1 for w in u.world_states if w.flags[2]) == 28
                and hd_format.serialize(u) == u_out)
        print(f"Selftest Wii echter Teil-Save (Dolphin): Level-Abweichungen {u_bad},"
              f" ok: {u_ok}")
        ok = ok and u_ok
    # Info-Ausgaben duerfen nicht abstuerzen
    print(summarize_3ds(d3_comp.read_bytes()))
    print(summarize_hd(hd_300.read_bytes()))
    print(summarize_wii(wii_path.read_bytes()) if wii_path.exists() else "")
    return 0 if ok else 1


# ----------------------------------------------------------------------------
# CLI
# ----------------------------------------------------------------------------

def cmd_info(args: argparse.Namespace) -> int:
    data = Path(args.file).read_bytes()
    kind = detect_kind(data)
    if kind == "3ds":
        print(summarize_3ds(data))
    elif kind == "hd":
        print(summarize_hd(data))
    elif kind in ("wii_save", "wii_data"):
        print(summarize_wii(data))
    else:
        print(f"Unbekanntes Format ({len(data)} Byte).")
        return 1
    return 0


def cmd_convert(args: argparse.Namespace) -> int:
    data = Path(args.input).read_bytes()
    kind = detect_kind(data)
    if kind == "hd":
        print("Die Datei ist schon ein Switch-HD-Save.")
        return 1
    if kind in ("wii_save", "wii_data"):
        template = Path(args.template).read_bytes() if args.template else None
        out = convert_wii_to_hd(data, template, args.version)
        out_path = Path(args.output)
        out_path.write_bytes(out)
        s = hd_format.parse(out)
        ver = 1 if s.version == hd_format.VERSION_1 else 2
        slot = wii_slot_index(_wii_save_bytes(data)) + 1
        times = sum(1 for w in s.world_states if w.flags[14] and w.time_attack_medal >= 0)
        print(f"Geschrieben: {out_path} ({len(out)} Byte, HD v{ver})")
        print(f"Quelle: {args.input} (Wii, Slot {slot})")
        print(f"Fortschritt: {s.worlds_completed} Level normal, {s.mirrored_worlds_completed} im Spiegel,"
              f" {times} Zeitrennen-Zeiten, {sum(s.extras)} Galerie-Extras.")
        print("Hinweis: Die 8 Cloud-Level der Welt 9 gibt es nur in 3DS/HD. Bei komplettem")
        print("Wii-Save sind sie freigeschaltet und als geschafft markiert; Puzzleteile, Zeiten")
        print("und Medaillen fehlen dort. Galerie-Extras gibt es nur bei komplettem Save.")
        print("Bitte vor dem Einspielen ein Backup des Switch-Saves machen.")
        return 0
    if kind != "3ds":
        print(f"Unbekanntes Eingabeformat ({len(data)} Byte). Erwartet wird eine 3DS-slot0.dat (8960 Byte) oder ein Wii-Save.")
        return 1
    ver = args.version or 1
    if args.template:
        template = Path(args.template).read_bytes()
    else:
        template = TEMPLATE_V2.read_bytes() if ver == 2 else TEMPLATE_V1.read_bytes()
    out = convert_3ds_to_hd(data, template)
    out_path = Path(args.output)
    out_path.write_bytes(out)
    print(f"Geschrieben: {out_path} ({len(out)} Byte, HD v{hd_version(out)})")
    print(f"Quelle: {args.input}")
    print("Hinweis: Vorlage liefert Leben/Muenzen/Items/Freischaltungen. Level-Flags kommen aus dem 3DS-Save.")
    print("Bitte vor dem Einspielen ein Backup des Switch-Saves machen.")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="DKCR Save-Konverter (3DS/Wii -> Switch HD)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_info = sub.add_parser("info", help="Save-Datei anzeigen")
    p_info.add_argument("file")
    p_info.set_defaults(func=cmd_info)

    p_conv = sub.add_parser("convert", help="3DS- oder Wii-Save in HD-Save umwandeln")
    p_conv.add_argument("input")
    p_conv.add_argument("-o", "--output", default="slot_0.dat")
    p_conv.add_argument("--version", type=int, choices=(1, 2), default=None,
                        help="HD-Format: 1 = 7531 Byte, 2 = 7603 Byte (Update). Standard: 3DS -> 1, Wii -> 2")
    p_conv.add_argument("--template", default=None, help="eigene HD-Vorlage")
    p_conv.set_defaults(func=cmd_convert)

    p_test = sub.add_parser("selftest", help="Beispiele pruefen")
    p_test.set_defaults(func=lambda a: selftest())

    args = ap.parse_args(argv)
    try:
        return args.func(args)
    except SaveError as exc:
        print(f"Fehler: {exc}")
        return 1
    except OSError as exc:
        print(f"Fehler: {exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
