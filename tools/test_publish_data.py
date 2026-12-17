"""
test_publish_data.py - run the "Share data" publishing on sample uploads in a scratch copy (no network, the repository is not touched).

    python tools/test_publish_data.py [sample folder]

Checks: known formats (FM list, TLE, shortwave list, map, satinfo) are taken with the right disk0 name / type / compression, wrong
categories / programs / damaged files are refused, only the first uploader (or the store owner) publishes new versions, versions count
up, hidden entries leave data.json, the attachment must come from GitHub. Exit code 0 = all passed.
"""
import io
import json
import os
import shutil
import struct
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build_catalog  # noqa: E402
import datafile  # noqa: E402
import publish  # noqa: E402
import publish_data  # noqa: E402

FILES = {}
BASE = "https://github.com/user-attachments/files/"


def fake_fetch(url, limit):
    if not publish.ALLOWED.match(url): raise publish.Reject(f"only files attached to the issue (GitHub) are taken, not {url}")
    return FILES[url]


def attach(name, data, zipped=True):
    if zipped:
        bio = io.BytesIO()
        with zipfile.ZipFile(bio, "w") as z:
            for n, d in (data if isinstance(data, list) else [(name, data)]): z.writestr(n, d)
        data, name = bio.getvalue(), name + ".zip"
    url = f"{BASE}{len(FILES) + 1000}/{name}"
    FILES[url] = data
    return f"[{name}]({url})"


def issue(n, login, title, cat, file_md, region="Korea", desc="A sample data file for the RT-950 shared data test.", target="", version=""):
    body = (f"### Title\n\n{title}\n\n### Category\n\n{cat}\n\n### Region\n\n{region or '_No response_'}\n\n### Description\n\n{desc}\n\n"
            f"### File\n\n{file_md}\n\n### disk0 file name\n\n{target or '_No response_'}\n\n### Version\n\n{version or '_No response_'}\n\n"
            "### What's new\n\n_No response_\n\n### Rules\n\n- [X] I made this file")
    return {"number": n, "user": {"login": login}, "title": "[Data] " + title, "body": body}


def fmlist(n=3):
    st = [(89100, "KBS 1FM", "KO"), (95900, "MBC FM4U", "KO"), (102700, "AFN", "EN"), (107700, "SBS", "KO")][:n]
    b = b"FML1" + struct.pack("<HH", len(st), 32)
    for k, nm, inf in st: b += struct.pack("<I", k) + nm.encode().ljust(20, b"\0") + inf.encode().ljust(8, b"\0")
    return b


def fmguide(n=2, days=0x1F):
    b = b"FMP1" + bytes([1, 48]) + struct.pack("<Hh", n, 540) + b"ko" + struct.pack("<I", 1765000000)
    for i in range(n): b += struct.pack("<IBBHH", 89100 + 6800 * i, days, 1, 420, 540) + f"Morning {i}".encode().ljust(24, b"\0") + b"Kim".ljust(14, b"\0")
    return b


def swlist():
    langs = [b"English", b"Korean"]
    recs = [(6015, 0, 2400, 1, 0, 100, 0, b"KBS World"), (9580, 1200, 1300, 0, 0, 250, 0, b"Radio Test")]
    lang = b"".join(l.ljust(12, b"\0") for l in langs)
    rec = b"".join(struct.pack("<HHHBBBB", k, s, e, li, d, p, f) + nm[:18].ljust(19, b"\0") + b"KOR" for k, s, e, li, d, p, f, nm in recs)
    assert len(rec) == 32 * len(recs)
    crc = datafile.crc16(rec, datafile.crc16(lang))
    h = bytearray(b"\xff" * 64)
    h[0:4] = b"SWDB"; h[4:12] = struct.pack("<HHHH", 2, len(recs), len(langs), crc); h[12:24] = b"2026-12-12".ljust(12, b"\0")
    img = bytearray(b"\xff" * 0x200); img[0:64] = h; img[0x40:0x40 + len(lang)] = lang
    return bytes(img) + rec


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    samples = args[0] if args else os.path.join(os.path.dirname(os.path.dirname(HERE)), "CECDockerApp", "apps")
    tle = open(os.path.join(samples, "cecsat", "testdata", "sats.tle"), "rb").read()
    satinfo = open(os.path.join(samples, "cecsat", "testdata", "satinfo.db"), "rb").read()
    airmap = open(os.path.join(samples, "airband", "data", "airmap.db"), "rb").read()
    root = tempfile.mkdtemp(prefix="storetest_")
    publish_data.ROOT = build_catalog.ROOT = root
    publish_data.fetch = fake_fetch
    ok = fail = 0

    def run(label, iss, expect_ok, owner="phdlee", check=None):
        nonlocal ok, fail
        try:
            meta, v = publish_data.publish_data(iss, owner)
            good = expect_ok and (check is None or check(meta, v))
            why = "" if good else f"published: {v['target']} {v['version']} ({v['summary']})"
        except publish.Reject as e:
            good, why = not expect_ok, str(e)
        print(("PASS " if good else "FAIL ") + label + ("" if not why else f"  -> {why}"))
        if good: ok += 1
        else: fail += 1

    run("FM list (zip) -> fmlist.db, type 13, stored as it is", issue(1, "alice", "Seoul FM stations", "FM broadcast list", attach("fmlist.db", fmlist())), True,
        check=lambda m, v: v["target"] == "fmlist.db" and v["type"] == 13 and not v["compress"] and v["records"] == 3 and m["owner"] == "alice" and v["version"] == "1")
    run("same title by another account is refused", issue(2, "mallory", "Seoul FM stations", "FM broadcast list", attach("fmlist.db", fmlist(4))), False)
    run("the owner publishes version 2", issue(3, "alice", "Seoul FM stations", "FM broadcast list", attach("fmlist.db", fmlist(4))), True,
        check=lambda m, v: v["version"] == "2" and len(m["versions"]) == 2 and v["records"] == 4)
    run("the store owner may publish a new version", issue(4, "phdlee", "Seoul FM stations", "FM broadcast list", attach("fmlist.db", fmlist(2)), version="2b"), True,
        check=lambda m, v: v["version"] == "2b" and m["owner"] == "alice" and v["by"] == "phdlee")
    run("TLE as a .tle.txt attachment -> sats.tle, type 5", issue(5, "bob", "Amateur satellites", "Satellites / TLE", attach("sats.tle.txt", tle, zipped=False), region="Worldwide"), True,
        check=lambda m, v: v["target"] == "sats.tle" and v["type"] == 5 and v["name"] == "sats.tle")
    run("satinfo.db -> satinfo.db, type 8", issue(6, "bob", "Satellite channels", "Satellites / TLE", attach("satinfo.db", satinfo)), True,
        check=lambda m, v: v["target"] == "satinfo.db" and v["type"] == 8)
    run("shortwave list -> swlist.db, LZ4", issue(7, "carol", "Asia shortwave", "Shortwave stations", attach("swlist.db", swlist()), region="Asia"), True,
        check=lambda m, v: v["target"] == "swlist.db" and v["type"] == 6 and v["compress"] and v["records"] == 2)
    run("map with a disk0 name -> maps/seoul.db, LZ4", issue(8, "dave", "Seoul map", "Map", attach("seoul.db", airmap), target="Seoul"), True,
        check=lambda m, v: v["target"] == "maps/seoul.db" and v["compress"] and v["type"] == 2)
    run("airmap.db keeps its name", issue(9, "dave", "Airband map Korea", "Map", attach("airmap.db", airmap)), True,
        check=lambda m, v: v["target"] == "airmap.db")
    run("plain text under Other -> its own name, type 2", issue(10, "erin", "Club net times", "Other", attach("nets.txt", b"Sunday 21:00 net on 145.500\n", zipped=False), target="club/nets.txt"), True,
        check=lambda m, v: v["target"] == "club/nets.txt" and v["format"] == "text")
    run("FM list under Shortwave is refused", issue(11, "erin", "Wrong place", "Shortwave stations", attach("fmlist.db", fmlist())), False)
    run("an app package is refused", issue(12, "erin", "Sneaky app", "Other", attach("app.bin", b"CPK1" + b"\0" * 100)), False)
    run("a Windows program is refused", issue(13, "erin", "Sneaky exe", "Other", attach("tool.bin", b"MZ" + b"\0" * 100)), False)
    run("a zip with two files is refused", issue(14, "erin", "Two files", "Other", attach("two", [("a.txt", b"a"), ("b.txt", b"b")])), False)
    bad = tle.replace(b"\n2 ", b"\n2 ", 1); i = bad.index(b"\n1 ") + 30; bad = bad[:i] + (b"9" if bad[i:i + 1] != b"9" else b"8") + bad[i + 1:]
    run("a TLE with a checksum error is refused", issue(15, "bob", "Bad TLE", "Satellites / TLE", attach("bad.tle.txt", bad, zipped=False)), False)
    run("a damaged shortwave list (CRC) is refused", issue(16, "carol", "Bad SW", "Shortwave stations", attach("swlist.db", swlist()[:-1] + b"X")), False)
    run("a file over 512 KB is refused", issue(17, "erin", "Too big", "Other", attach("big.bin", b"\1" * (513 * 1024))), False)
    run("a random file under FM is refused", issue(18, "erin", "Not FM", "FM broadcast list", attach("x.csv", b"98.1,Test\n", zipped=False)), False)
    run("a text file may not take a radio file name", issue(19, "erin", "Fake list", "Other", attach("x.txt", b"hello\n", zipped=False), target="fmlist.db"), False)
    run("a file from outside GitHub is refused", issue(20, "erin", "Outside", "Other", "[x.txt](https://example.com/x.txt)"), False)
    run("a short description is refused", issue(21, "erin", "Short", "Other", attach("y.txt", b"y\n", zipped=False), desc="short"), False)

    run("FM list + programme guide in one zip -> fmlist.db with extra fmprog.db", issue(22, "alice", "London FM", "FM broadcast list",
        attach("fm", [("fmlist.db", fmlist()), ("fmprog.db", fmguide())]), target="fmlist.db"), True,
        check=lambda m, v: v["target"] == "fmlist.db" and v["type"] == 13 and len(v["extra"]) == 1 and v["extra"][0]["target"] == "fmprog.db"
        and v["extra"][0]["type"] == 2 and v["extra"][0]["records"] == 2)
    run("the guide first in the zip: the list is still the main file", issue(23, "alice", "London FM", "FM broadcast list",
        attach("fm", [("fmprog.db", fmguide(1)), ("fmlist.db", fmlist())])), True, check=lambda m, v: v["format"] == "fmlist" and v["extra"][0]["records"] == 1 and v["version"] == "2")
    run("a programme guide alone", issue(24, "alice", "London FM guide", "FM broadcast list", attach("fmprog.db", fmguide())), True,
        check=lambda m, v: v["target"] == "fmprog.db" and "extra" not in v)
    run("an FM list with a damaged guide is refused", issue(25, "alice", "Bad guide", "FM broadcast list", attach("fm", [("fmlist.db", fmlist()), ("fmprog.db", fmguide(days=0))])), False)
    run("an FM list with a program file is refused", issue(26, "alice", "Bad pair", "FM broadcast list", attach("fm", [("fmlist.db", fmlist()), ("x.bin", b"MZ123")])), False)
    run("two FM lists in one zip are refused", issue(27, "alice", "Two lists", "FM broadcast list", attach("fm", [("a.db", fmlist()), ("b.db", fmlist(2))])), False)

    # the catalogue: entries, the hidden one left out
    hp = os.path.join(root, "data", "club-net-times", "data.json")
    m = json.load(open(hp, encoding="utf-8")); m["hidden"] = True; json.dump(m, open(hp, "w", encoding="utf-8"))
    build_catalog.main("https://example.github.io/store/")
    d = json.load(open(os.path.join(root, "data.json"), encoding="utf-8"))
    slugs = {e["slug"]: e for e in d["data"]}
    import hashlib
    good = (set(slugs) == {"seoul-fm-stations", "amateur-satellites", "satellite-channels", "asia-shortwave", "seoul-map", "airband-map-korea", "london-fm", "london-fm-guide"}
            and slugs["seoul-fm-stations"]["version"] == "2b" and len(slugs["seoul-fm-stations"]["versions"]) == 3
            and all(hashlib.sha256(open(os.path.join(root, e["file"]), "rb").read()).hexdigest() == e["sha256"] for e in d["data"] + slugs["london-fm"]["extra"])
            and "extra" not in slugs["seoul-fm-stations"]
            and d["categories"]["fm"] == "FM broadcast list")
    print(("PASS " if good else "FAIL ") + f"data.json: {len(d['data'])} entries, hidden one left out, SHA-256 of every file matches")
    ok, fail = ok + good, fail + (not good)
    feed = open(os.path.join(root, "feed.xml"), encoding="utf-8").read()
    good = "#/data/seoul-fm-stations" in feed
    print(("PASS " if good else "FAIL ") + "feed.xml lists the shared data")
    ok, fail = ok + good, fail + (not good)
    print(f"\n{ok} passed, {fail} failed  (scratch store: {root})")
    if not fail and "--keep" not in sys.argv: shutil.rmtree(root, ignore_errors=True)
    sys.exit(1 if fail else 0)


if __name__ == "__main__":
    main()
