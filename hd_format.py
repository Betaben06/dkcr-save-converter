"""Reader/writer for the Donkey Kong Country Returns HD slot file (slot_0.dat).

The layout follows dk3ds.GameStateProfileData.Serialize/Unserialize from the
Switch version 1.1.0 (v2, 7603 bytes) and the older v1 layout (7531 bytes,
56 inventory slots instead of 62).
"""
from __future__ import annotations

import struct
from dataclasses import dataclass, field

MAGIC = 0x444B4844          # "DHKD" little endian
VERSION_1 = 0x00010001
VERSION_2 = 0x00010002
WS_COUNT = 90
WS_MARKER = 0xFB00
END_PROFILE = 0xFEED
END_WORLD_STATES = 0x2BAD

# Field names of the 15 serialized CMapWorldInfo flags (object offsets 0x10..0x1E).
WS_FLAGS = [
    "AreaCompleted", "AreaRecentlyCompleted", "AreaUnlocked", "Revealed",
    "CountsTowardGameCompletion", "SuperGuideUsed", "SuperGuideDeathCount",
    "AllPickupsAcquired", "AllKongLettersAcquired", "AllMirrorKongLettersAcquired",
    "MirrorModeCompleted", "HasAnyKongLetters", "HasAnyPuzzlePieces",
    "CountsTowardMirrorMode", "CountsTowardTimeAttack",
]

# Header bool fields at object offsets 0x14, 0x16..0x1D (serialized at start).
HEAD_BOOLS = [
    "mMirrorModeInfoShown", "mIsDKPresent", "mIsSecondPlayerPresent",
    "mIsGameCompleted", "mFoundAllKONGLetters", "mFoundAllMirrorKONGLetters",
    "mFoundAllPuzzlePieces", "mCompletedAllMirroredWorlds", "mIsFirstPlayerSpawn",
]


class HDError(Exception):
    pass


class _Reader:
    def __init__(self, data: bytes):
        self.d = data
        self.o = 0

    def take(self, n: int) -> bytes:
        if self.o + n > len(self.d):
            raise HDError(f"unerwartetes Dateiende bei 0x{self.o:x}")
        v = self.d[self.o:self.o + n]
        self.o += n
        return v

    def u8(self) -> int:
        return self.take(1)[0]

    def i32(self) -> int:
        return struct.unpack("<i", self.take(4))[0]

    def u32(self) -> int:
        return struct.unpack("<I", self.take(4))[0]

    def u64(self) -> int:
        return struct.unpack("<Q", self.take(8))[0]

    def f32(self) -> float:
        return struct.unpack("<f", self.take(4))[0]

    def u16(self) -> int:
        return struct.unpack("<H", self.take(2))[0]

    def bools(self) -> list[int]:
        n = self.i32()
        if n < 0 or n > 100000:
            raise HDError(f"ungueltige Listenlaenge {n} bei 0x{self.o - 4:x}")
        return list(self.take(n))

    def expect_u16(self, value: int, name: str) -> None:
        got = self.u16()
        if got != value:
            raise HDError(f"{name}: erwartet 0x{value:04x}, gefunden 0x{got:04x} bei 0x{self.o - 2:x}")


class _Writer:
    def __init__(self):
        self.b = bytearray()

    def raw(self, v: bytes) -> None:
        self.b += v

    def u8(self, v: int) -> None:
        self.b.append(v & 0xFF)

    def i32(self, v: int) -> None:
        self.b += struct.pack("<i", v)

    def u32(self, v: int) -> None:
        self.b += struct.pack("<I", v & 0xFFFFFFFF)

    def u64(self, v: int) -> None:
        self.b += struct.pack("<Q", v & 0xFFFFFFFFFFFFFFFF)

    def f32(self, v: float) -> None:
        self.b += struct.pack("<f", v)

    def u16(self, v: int) -> None:
        self.b += struct.pack("<H", v & 0xFFFF)

    def bools(self, values: list[int]) -> None:
        self.i32(len(values))
        self.raw(bytes(1 if x else 0 for x in values))


@dataclass
class WorldState:
    marker: int
    name_hash: int
    flags: list[int] = field(default_factory=lambda: [0] * 15)
    pickups_saved: list[int] = field(default_factory=lambda: [0] * 10)
    pickups_touched: list[int] = field(default_factory=lambda: [0] * 10)
    best_time: float = 0.0
    time_attack_medal: int = -1
    active_bits: int = 0


@dataclass
class HDSave:
    version: int = VERSION_2
    head_bools: list[int] = field(default_factory=lambda: [0] * 9)
    extras: list[int] = field(default_factory=lambda: [0] * 120)
    has_been_in_shop: int = 0
    saw_tikitong_core: int = 0
    saw_golden_temple_unlock: int = 0
    saw_golden_temple_fail_unlock: int = 0
    new_extra_items: list[int] = field(default_factory=lambda: [0] * 107)
    worlds_completed: int = 0
    mirrored_worlds_completed: int = 0
    used_world_states: int = 0
    play_time: float = 0.0
    current_area: int = 0
    current_extra: int = 0
    medal_completion: int = -1
    rule_type: int = 0
    desired_world_id: int = 0
    current_world_id: int = 0
    last_map_world_id: int = 0
    last_cloud_world_id: int = 0
    d00d: int = 0xD00D
    present_cache: list[int] = field(default_factory=lambda: [0, 0, 0])
    inventory: list[tuple[int, int, int]] = field(default_factory=list)
    beef: int = 0xBEEF
    world_states: list[WorldState] = field(default_factory=list)
    memory_relays_max: int = 8
    memory_relays_bits: int = 64
    memory_relays: bytes = b"\x00" * 8
    controller_types: list[int] = field(default_factory=lambda: [1, 1])
    sfx_volume: int = 100
    music_volume: int = 100
    rumble_enabled: int = 1
    rumble_intensity: float = 1.0
    controls_byte: int = 0
    mirror_golden_temple_info_shown: int = 0
    turbo_mode_played: int = 0
    player_character_types: list[int] = field(default_factory=lambda: [0, 0])
    turbo_completed_levels: list[int] = field(default_factory=lambda: [0, 0, 0])
    turbo_worlds_completed: int = 0
    turbo_completed_levels_in_time: list[int] = field(default_factory=lambda: [0, 0, 0])
    second_player_character_cache: int = 0

    @property
    def inventory_count(self) -> int:
        return 56 if self.version == VERSION_1 else 62


def _parse_ws(r: _Reader, index: int) -> WorldState:
    marker = r.u16()
    if marker != WS_MARKER | index:
        raise HDError(f"WorldState {index}: Marker 0x{marker:04x} falsch")
    ws = WorldState(marker=marker, name_hash=r.u32())
    ws.flags = list(r.take(15))
    r.expect_u16(0xDEAD, "CMapWorldInfo.dead")
    ws.pickups_saved = r.bools()
    ws.pickups_touched = r.bools()
    r.expect_u16(0xCAFE, "CMapWorldInfo.cafe")
    ws.best_time = r.f32()
    ws.time_attack_medal = r.i32()
    r.expect_u16(0xBABE, "CMapWorldInfo.babe")
    ws.active_bits = r.u64()
    return ws


def parse(data: bytes) -> HDSave:
    r = _Reader(data)
    if r.u32() != MAGIC:
        raise HDError("Kein HD-Save (Kennung DHKD fehlt)")
    s = HDSave()
    s.version = r.u32()
    if s.version not in (VERSION_1, VERSION_2):
        raise HDError(f"Unbekannte HD-Version 0x{s.version:08x}")
    s.head_bools = [r.u8() for _ in range(9)]
    s.extras = r.bools()
    s.has_been_in_shop = r.u8()
    s.saw_tikitong_core = r.u8()
    s.saw_golden_temple_unlock = r.u8()
    s.saw_golden_temple_fail_unlock = r.u8()
    s.new_extra_items = r.bools()
    s.worlds_completed = r.i32()
    s.mirrored_worlds_completed = r.i32()
    s.used_world_states = r.i32()
    s.play_time = r.f32()
    s.current_area = r.i32()
    s.current_extra = r.i32()
    s.medal_completion = r.i32()
    s.rule_type = r.i32()
    s.desired_world_id = r.u32()
    s.current_world_id = r.u32()
    s.last_map_world_id = r.u32()
    s.last_cloud_world_id = r.u32()
    s.d00d = r.u16()
    if s.d00d != 0xD00D:
        raise HDError(f"Marker d00d fehlt (0x{s.d00d:04x})")
    s.present_cache = [r.u8() for _ in range(3)]
    inv_n = r.i32()
    if inv_n != s.inventory_count:
        raise HDError(f"Inventar hat {inv_n} statt {s.inventory_count} Eintraege")
    s.inventory = [(r.i32(), r.i32(), r.i32()) for _ in range(inv_n)]
    s.beef = r.u16()
    if s.beef != 0xBEEF:
        raise HDError(f"Marker beef fehlt (0x{s.beef:04x})")
    ws_n = r.i32()
    if ws_n != WS_COUNT:
        raise HDError(f"{ws_n} WorldStates statt {WS_COUNT}")
    s.world_states = [_parse_ws(r, i) for i in range(WS_COUNT)]
    r.expect_u16(END_PROFILE, "feed")
    s.memory_relays_max = r.i32()
    s.memory_relays_bits = r.i32()
    n = r.i32()
    if n < 0 or n > 64:
        raise HDError(f"mMemoryRelays: ungueltige Laenge {n}")
    s.memory_relays = r.take(n)
    n = r.i32()
    if n < 0 or n > 16:
        raise HDError(f"mControllerType: ungueltige Laenge {n}")
    s.controller_types = [r.i32() for _ in range(n)]
    s.sfx_volume = r.i32()
    s.music_volume = r.i32()
    s.rumble_enabled = r.u8()
    s.rumble_intensity = r.f32()
    s.controls_byte = r.u8()
    s.mirror_golden_temple_info_shown = r.u8()
    s.turbo_mode_played = r.u8()
    r.expect_u16(0x0000, "zwei Nullbytes")
    s.player_character_types = [r.i32(), r.i32()]
    s.turbo_completed_levels = [r.i32(), r.i32(), r.i32()]
    s.turbo_worlds_completed = r.i32()
    s.turbo_completed_levels_in_time = [r.i32(), r.i32(), r.i32()]
    s.second_player_character_cache = r.i32()
    for _ in range(14):
        if r.i32() != 0:
            raise HDError("Reservefeld am Ende ist nicht 0")
    r.expect_u16(END_WORLD_STATES, "2bad")
    if r.o != len(data):
        raise HDError(f"{len(data) - r.o} ueberzaehlige Bytes am Dateiende")
    return s


def serialize(s: HDSave) -> bytes:
    w = _Writer()
    w.u32(MAGIC)
    w.u32(s.version)
    for v in s.head_bools:
        w.u8(1 if v else 0)
    w.bools(s.extras)
    w.u8(s.has_been_in_shop)
    w.u8(s.saw_tikitong_core)
    w.u8(s.saw_golden_temple_unlock)
    w.u8(s.saw_golden_temple_fail_unlock)
    w.bools(s.new_extra_items)
    w.i32(s.worlds_completed)
    w.i32(s.mirrored_worlds_completed)
    w.i32(s.used_world_states)
    w.f32(s.play_time)
    w.i32(s.current_area)
    w.i32(s.current_extra)
    w.i32(s.medal_completion)
    w.i32(s.rule_type)
    w.u32(s.desired_world_id)
    w.u32(s.current_world_id)
    w.u32(s.last_map_world_id)
    w.u32(s.last_cloud_world_id)
    w.u16(s.d00d)
    for v in s.present_cache:
        w.u8(v)
    inv = list(s.inventory)
    if len(inv) != s.inventory_count:
        raise HDError(f"Inventar hat {len(inv)} statt {s.inventory_count} Eintraege")
    w.i32(len(inv))
    for a, b, c in inv:
        w.i32(a)
        w.i32(b)
        w.i32(c)
    w.u16(s.beef)
    w.i32(len(s.world_states))
    for i, ws in enumerate(s.world_states):
        w.u16(ws.marker if ws.marker else WS_MARKER | i)
        w.u32(ws.name_hash)
        for v in ws.flags[:15]:
            w.u8(v)
        w.u16(0xDEAD)
        w.bools(ws.pickups_saved)
        w.bools(ws.pickups_touched)
        w.u16(0xCAFE)
        w.f32(ws.best_time)
        w.i32(ws.time_attack_medal)
        w.u16(0xBABE)
        w.u64(ws.active_bits)
    w.u16(END_PROFILE)
    w.i32(s.memory_relays_max)
    w.i32(s.memory_relays_bits)
    w.i32(len(s.memory_relays))
    w.raw(s.memory_relays)
    w.i32(len(s.controller_types))
    for v in s.controller_types:
        w.i32(v)
    w.i32(s.sfx_volume)
    w.i32(s.music_volume)
    w.u8(s.rumble_enabled)
    w.f32(s.rumble_intensity)
    w.u8(s.controls_byte)
    w.u8(s.mirror_golden_temple_info_shown)
    w.u8(s.turbo_mode_played)
    w.u16(0)
    w.i32(s.player_character_types[0])
    w.i32(s.player_character_types[1])
    for v in s.turbo_completed_levels:
        w.i32(v)
    w.i32(s.turbo_worlds_completed)
    for v in s.turbo_completed_levels_in_time:
        w.i32(v)
    w.i32(s.second_player_character_cache)
    for _ in range(14):
        w.i32(0)
    w.u16(END_WORLD_STATES)
    return bytes(w.b)


def pack_bits(bits96: list[int]) -> list[int]:
    """Pack 96 bools into three little-endian u32 words (LSB first)."""
    words = [0, 0, 0]
    for i, v in enumerate(bits96[:96]):
        if v:
            words[i // 32] |= 1 << (i % 32)
    return words


def unpack_bits(words: list[int], count: int = 96) -> list[int]:
    out = []
    for i in range(count):
        out.append((words[i // 32] >> (i % 32)) & 1)
    return out
