"""
datafile.py - recognise and check a shared data file before the store takes it (stdlib only; nothing in the file is run).

Data files go to the radio's disk0 (the Dock's file area, CECDockerApp/docs/DATA_FILES.md). For every format the Manager writes
itself the store knows the disk0 file name, the disk0 file type and whether the Manager stores it LZ4 compressed - the same way the
Manager's own pages write it, so the radio reads a shared file exactly like one made on the PC.

check(data, file_name, category, target) -> dict(format, label, target, type, compress, records, summary)  or raises DataError.
"""
import re
import struct

MAX_FILE = 512 * 1024            # disk0 is 400 KB (548 KB with Dock 9+): a bigger file can never fit
NAME_LEN = 27                    # disk0 names: 28 bytes with the terminating NUL

CATEGORIES = ["fm", "satellite", "shortwave", "map", "other"]
CATEGORY_LABEL = {"fm": "FM broadcast list", "satellite": "Satellites / TLE", "shortwave": "Shortwave stations",
                  "map": "Map", "other": "Other"}

# disk0 file types (DATA_FILES.md section 2)
T_DATA, T_TLE, T_SWLIST, T_SATINFO, T_REPEATERS, T_POI, T_CW, T_FREQDB, T_FMLIST = 2, 5, 6, 8, 9, 10, 11, 12, 13


class DataError(Exception):
    pass


def crc16(d, c=0):
    for b in d:
        c ^= b << 8
        for _ in range(8):
            c = ((c << 1) ^ 0x1021) & 0xFFFF if c & 0x8000 else (c << 1) & 0xFFFF
    return c


def _u16(b, o): return struct.unpack_from("<H", b, o)[0]
def _u32(b, o): return struct.unpack_from("<I", b, o)[0]
def _i32(b, o): return struct.unpack_from("<i", b, o)[0]


def _cstr(b):
    return b.split(b"\0", 1)[0].decode("ascii", "replace")


def _text(data):
    try:
        t = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return None
    if any(ord(c) < 32 and c not in "\t\r\n" for c in t): return None
    return t


# ---------------------------------------------------------------- the formats

def fmlist(b):
    if len(b) < 8: raise DataError("fmlist.db: too short")
    n, rs = _u16(b, 4), _u16(b, 6)
    if rs != 32: raise DataError(f"fmlist.db: record size {rs}, expected 32")
    if n == 0: raise DataError("fmlist.db: no stations")
    if len(b) < 8 + 32 * n: raise DataError(f"fmlist.db: {n} stations announced, the file holds {(len(b) - 8) // 32}")
    khz = [_u32(b, 8 + 32 * i) for i in range(n)]
    if any(not 64000 <= k <= 108000 for k in khz): raise DataError("fmlist.db: a frequency is outside 64-108 MHz")
    if khz != sorted(khz): raise DataError("fmlist.db: the stations are not sorted by frequency")
    return n, f"{n} FM stations, {khz[0] / 1000:.1f}-{khz[-1] / 1000:.1f} MHz"


def fmguide(b):
    """fmprog.db, the programme guide of CEC FM (Manager: Cec.Core/Memory/FmPrograms.cs): 16 byte header, records of 48"""
    if len(b) < 16: raise DataError("fmprog.db: too short")
    ver, rs, n = b[4], b[5], _u16(b, 6)
    if ver != 1 or rs != 48: raise DataError(f"fmprog.db: unknown version {ver} / record size {rs}")
    if not 0 < n <= 3000: raise DataError(f"fmprog.db: {n} programmes (1..3000)")
    if len(b) < 16 + 48 * n: raise DataError(f"fmprog.db: {n} programmes announced, the file holds {(len(b) - 16) // 48}")
    khz = [_u32(b, 16 + 48 * i) for i in range(n)]
    if any(not 64000 <= k <= 108000 for k in khz): raise DataError("fmprog.db: a frequency is outside 64-108 MHz")
    for i in range(n):
        o = 16 + 48 * i
        if b[o + 4] & 0x7F == 0 or _u16(b, o + 6) > 1439 or not 0 < _u16(b, o + 8) <= 1440: raise DataError(f"fmprog.db: programme {i + 1} has no valid day / time")
    lang = _cstr(b[10:12]) or "en"
    return n, f"{n} programmes of {len(set(khz))} stations, language {lang}"


def swlist(b):
    if len(b) < 0x200: raise DataError("swlist.db: too short")
    ver, n, nlang, crc = _u16(b, 4), _u16(b, 6), _u16(b, 8), _u16(b, 10)
    if ver not in (1, 2): raise DataError(f"swlist.db: unknown version {ver}")
    if not 0 < n <= 4080: raise DataError(f"swlist.db: {n} stations (1..4080)")
    if nlang > 32: raise DataError("swlist.db: more than 32 languages")
    if len(b) < 0x200 + 32 * n: raise DataError("swlist.db: the file is shorter than its stations")
    if crc16(b[0x200:0x200 + 32 * n], crc16(b[0x40:0x40 + 12 * nlang])) != crc: raise DataError("swlist.db: CRC does not match (damaged file)")
    khz = [_u16(b, 0x200 + 32 * i) for i in range(n)]
    places = b[0x200 + 32 * n:0x200 + 32 * n + 4] == b"SWXY"
    date = _cstr(b[12:24]).strip("�")
    return n, f"{n} stations, {min(khz)}-{max(khz)} kHz, {nlang} languages" + (", with map places" if places else "") + (f", list of {date}" if date else "")


TLE1 = re.compile(r"^1 [ 0-9]{5}[A-Z ] ")
TLE2 = re.compile(r"^2 [ 0-9]{5} ")


def _tle_sum(line):
    return sum(int(c) if c.isdigit() else 1 if c == "-" else 0 for c in line[:68]) % 10 == int(line[68])


def tle(b):
    t = _text(b)
    if t is None: raise DataError("TLE: not plain text")
    lines = [l.rstrip() for l in t.splitlines() if l.strip()]
    n, i, names = 0, 0, []
    while i < len(lines):
        name = None
        if not lines[i].startswith("1 "): name = lines[i].strip(); i += 1
        if i + 1 >= len(lines): raise DataError(f"TLE: the set at line {i} is incomplete")
        l1, l2 = lines[i], lines[i + 1]
        if len(l1) < 69 or len(l2) < 69 or not TLE1.match(l1) or not TLE2.match(l2): raise DataError(f"TLE: line {i + 1} / {i + 2} is not a TLE pair")
        if not (l1[68].isdigit() and l2[68].isdigit() and _tle_sum(l1) and _tle_sum(l2)): raise DataError(f"TLE: checksum error in the set of {name or l1[2:7]}")
        names.append(name or l1[2:7].strip()); n += 1; i += 2
    if n == 0: raise DataError("TLE: no satellites")
    if n > 160: raise DataError(f"TLE: {n} satellites, the radio takes at most 160")
    return n, f"{n} satellites: " + ", ".join(names[:6]) + (" ..." if n > 6 else "")


def _table(b, rs_expected, what):
    if len(b) < 16: raise DataError(f"{what}: too short")
    ver, rs, n = _u16(b, 4), _u16(b, 6), _u32(b, 8)
    if ver != 1 or rs != rs_expected: raise DataError(f"{what}: unknown version {ver} / record size {rs}")
    if n == 0: raise DataError(f"{what}: empty")
    if len(b) < 16 + rs * n: raise DataError(f"{what}: {n} records announced, the file is shorter")
    return n


def satinfo(b):
    n = _table(b, 56, "satinfo.db")
    return n, f"{n} satellite radio channels"


def repeaters(b):
    n = _table(b, 52, "repeaters.db")
    return n, f"{n} repeaters"


def places(b):
    n = _table(b, 44, "places.db")
    return n, f"{n} places"


def freqdb(b):
    if len(b) < 8 or b[4] != 1: raise DataError("freq.fdb: unknown version")
    ncat, nrec = b[5], _u16(b, 6)
    if len(b) < 8 + 12 * ncat + 8 * nrec: raise DataError("freq.fdb: shorter than its records")
    return nrec, f"{nrec} frequencies in {ncat} categories"


def airmap(b):
    if len(b) < 64: raise DataError("map: too short")
    ver, items = _u16(b, 4), _u16(b, 6)
    lat0, lon0, lat1, lon1 = (_i32(b, o) * 1e-4 for o in (12, 16, 20, 24))
    if ver not in (1, 2): raise DataError(f"map: unknown version {ver}")
    if not (-90 <= lat0 < lat1 <= 90 and -180 <= lon0 < lon1 <= 180): raise DataError("map: the area is not valid")
    detail = _cstr(b[28:36])
    return items, f"map {lat0:.2f}..{lat1:.2f} N, {lon0:.2f}..{lon1:.2f} E, {items} items" + (f", {detail}" if detail else "")


def airports(b):
    if len(b) < 44 or _u16(b, 4) != 1: raise DataError("airports.db: unknown version")
    n, nf = _u16(b, 6), _u32(b, 8)
    if max(_u32(b, 12), _u32(b, 16), _u32(b, 20), _u32(b, 24)) > len(b): raise DataError("airports.db: shorter than its tables")
    return n, f"{n} airports, {nf} frequencies"


CWLINE = re.compile(r"^[0-9]\|[^|]{0,10}\|[A-Z0-9/?.,= ]{1,63}$")


def cw(b):
    t = _text(b)
    lines = [l.strip() for l in (t or "").splitlines() if l.strip()]
    if not lines or not all(CWLINE.match(l) for l in lines): raise DataError("CW messages: every line must be key|title|text (key 0-9, text A-Z 0-9 / ? . , = and space)")
    return len(lines), f"{len(lines)} CW messages"


# magic -> (format, label, check, disk0 type, compress, fixed disk0 name or None, categories it may be listed in)
BINARY = {
    b"FML1": ("fmlist", "FM broadcast list", fmlist, T_FMLIST, False, "fmlist.db", {"fm"}),
    b"FMP1": ("fmguide", "FM programme guide", fmguide, T_DATA, False, "fmprog.db", {"fm"}),
    b"SWDB": ("swlist", "Shortwave schedule", swlist, T_SWLIST, True, "swlist.db", {"shortwave"}),
    b"SATI": ("satinfo", "Satellite radio channels", satinfo, T_SATINFO, False, "satinfo.db", {"satellite"}),
    b"AIRM": ("map", "Map", airmap, T_DATA, True, None, {"map", "other"}),
    b"AIR1": ("airports", "Airports and frequencies", airports, T_DATA, True, "airports.db", {"map", "other"}),
    b"RPTR": ("repeaters", "Repeaters", repeaters, T_REPEATERS, True, "repeaters.db", {"other"}),
    b"PLAC": ("places", "Places", places, T_POI, True, "places.db", {"other", "map"}),
    b"FDB1": ("freqdb", "Frequency DB", freqdb, T_FREQDB, False, "freq.fdb", {"other"}),
}
FORBIDDEN = {b"CPK1": "an app package: use the app upload form", b"MZ": "a Windows program", b"\x7fELF": "a program",
             b"PK\x03\x04": "a zip inside the zip", b"#!": "a script"}
TEXT_EXT = (".txt", ".csv", ".json", ".tle", ".cw", ".md", ".ini", ".cfg", ".xml", ".adi", ".adif")


# main format -> the formats that may travel with it in one entry (a .zip with both files): the Manager writes them together
COMPANIONS = {"fmlist": {"fmguide"}}


def fit_name(name):
    """a disk0 name: printable ASCII, at most one folder level ("dir/name", dir = a-z 0-9 _ -, up to 11), at most 27 characters (keeps the extension)"""
    n = "".join(c if " " <= c < "\x7f" and c not in '\\:*?"<>|' else "_" for c in (name or "").strip()).strip("/ ")
    if n.count("/") > 1:
        parts = n.split("/"); n = parts[-2] + "/" + parts[-1]
    if "/" in n and not re.match(r"^[a-z0-9_-]{1,11}/[^/]", n): n = n.rsplit("/", 1)[1]
    if len(n) > NAME_LEN:
        stem, dot, ext = n.rpartition(".")
        ext = "." + ext if dot and len(ext) <= 7 else ""
        n = (n[:-len(ext)] if ext else n)[:NAME_LEN - len(ext)] + ext
    return n


def map_name(name):
    s = (name or "").lower().strip()
    s = s[5:] if s.startswith("maps/") else s
    s = s[:-3] if s.endswith(".db") else s
    s = re.sub(r"[^a-z0-9_-]", "", re.sub(r"\s+", "_", s))[:20]
    return f"maps/{s or 'map'}.db"


def check(data, file_name, category, target=""):
    if category not in CATEGORIES: raise DataError(f"unknown category {category!r}")
    if not data: raise DataError("the file is empty")
    if len(data) > MAX_FILE: raise DataError(f"the file is {len(data) // 1024} KB; disk0 takes files up to {MAX_FILE // 1024} KB")
    for m, why in FORBIDDEN.items():
        if data.startswith(m): raise DataError(f"{file_name} is {why}")
    target = (target or "").strip()
    fmt = BINARY.get(bytes(data[:4]))
    if fmt:
        key, label, fn, typ, comp, fixed, cats = fmt
        records, summary = fn(data)
        if category not in cats:
            raise DataError(f"{file_name} is a {label} ({fixed or 'maps/*.db'}); list it under " + " or ".join(CATEGORY_LABEL[c] for c in sorted(cats)))
        if key == "map": tgt = "airmap.db" if (target or file_name).lower() == "airmap.db" else map_name(target or file_name)
        else: tgt = fixed
        return {"format": key, "label": label, "target": tgt, "type": typ, "compress": comp, "records": records, "summary": summary}
    low = file_name.lower()
    t = _text(data)
    if t is not None and re.search(r"(?m)^1 [ 0-9]{5}", t) and re.search(r"(?m)^2 [ 0-9]{5}", t):
        records, summary = tle(data)
        if category != "satellite": raise DataError(f"{file_name} is a TLE satellite list: list it under Satellites / TLE")
        tgt = fit_name(target or "sats.tle")
        if not tgt.lower().endswith((".tle", ".txt")): tgt = fit_name(tgt.rsplit(".", 1)[0] + ".tle")
        return {"format": "tle", "label": "TLE satellite list", "target": tgt, "type": T_TLE, "compress": False, "records": records, "summary": summary}
    if low.endswith(".cw") or target.lower().endswith(".cw"):
        records, summary = cw(data)
        tgt = fit_name(target or file_name)
        if not tgt.lower().endswith(".cw"): tgt = fit_name(tgt + ".cw")
        return {"format": "cw", "label": "CW messages", "target": tgt, "type": T_CW, "compress": False, "records": records, "summary": summary}
    if category in ("fm", "shortwave", "map"):
        raise DataError(f"{file_name} is not a format the radio reads as a {CATEGORY_LABEL[category]}: make it with the CEC RT-950 Manager "
                        "(FM stations / Shortwave stations / Maps page) and share the disk0 file, or list it under Other")
    if category == "satellite": raise DataError(f"{file_name} is neither a TLE list nor satinfo.db")
    tgt = fit_name(target or file_name)
    if not tgt or tgt.startswith(".") or tgt.endswith("/"): raise DataError("give the file a disk0 name")
    reserved = {v[5] for v in BINARY.values() if v[5]} | {".dirs", "sats.tle"}
    if tgt in reserved: raise DataError(f"{tgt} is the name of a radio data file; this file is not in its format")
    if t is not None:
        nl = len(t.splitlines())
        return {"format": "text", "label": "Text file", "target": tgt, "type": T_DATA, "compress": False, "records": nl, "summary": f"text, {nl} lines"}
    if low.endswith(TEXT_EXT): raise DataError(f"{file_name} should be text but is not UTF-8 text")
    return {"format": "binary", "label": "Data file", "target": tgt, "type": T_DATA, "compress": False, "records": 0,
            "summary": f"binary data, {len(data)} bytes"}
