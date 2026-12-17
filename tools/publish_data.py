"""
publish_data.py - turn a "Share data" issue into a published data file (run by .github/workflows/publish-data.yml).

The issue form (.github/ISSUE_TEMPLATE/upload-data.yml) has a title, a category, a region, a description, the file (a .zip holding one
file - GitHub takes no .db attachments - or a .txt / .csv / .tle file as it is), an optional disk0 file name and version. This script
downloads the file (GitHub addresses only), checks it (datafile.py: size, known formats are parsed, programs are refused; an FM list may bring its programme guide
fmprog.db in the same .zip: "extra" in data.json), files it
under data/<slug>/<version>/ and records the uploader: like apps, an entry belongs to the account that shared it first, and only that
account (or the store's owner) can publish new versions of it. Hide an entry with "hidden": true in data/<slug>/data.json.

Environment: GITHUB_EVENT_PATH, GITHUB_REPOSITORY, REPO_OWNER. Writes result.md and the step outputs ok, slug, version.
"""
import hashlib
import io
import json
import os
import re
import sys
import time
import urllib.parse
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datafile  # noqa: E402
from publish import Reject, slugify, sections, URL  # noqa: E402
import publish  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MAX_ZIP = 2 * 1024 * 1024
CAT_BY_LABEL = {v.lower(): k for k, v in datafile.CATEGORY_LABEL.items()}
VERSION = re.compile(r"^[0-9A-Za-z._-]{1,16}$")


def field(sec, name):
    return sec.get(name.lower(), "").strip()


def clean(s):
    s = (s or "").strip()
    return "" if s == "_No response_" else s


def fetch(url, limit):                    # a seam for tests (tools/test_publish_data.py)
    return publish.fetch(url, limit)


def get_files(text):
    """[(bytes, file name), ...] of the attachment: what a .zip holds (one file, or a file and its companion), or the file as it is"""
    links = re.findall(r"\[([^\]]*)\]\((https://[^)\s]+)\)", text)
    urls = [(n, u) for n, u in links] or [("", u.rstrip(".,")) for u in URL.findall(text)]
    if not urls: raise Reject("no file: drop the data file (in a .zip when GitHub does not take it as it is) into the **File** field")
    if len(urls) > 1: raise Reject("one file per entry: the **File** field has more than one attachment")
    label, url = urls[0]
    b = fetch(url, MAX_ZIP)
    name = urllib.parse.unquote(url.rsplit("/", 1)[-1]) or label
    if b[:4] == b"PK\x03\x04":
        try:
            z = zipfile.ZipFile(io.BytesIO(b))
        except zipfile.BadZipFile:
            raise Reject("the .zip is damaged")
        items = [i for i in z.infolist() if not i.is_dir() and not i.filename.startswith("__MACOSX") and not i.filename.endswith(".DS_Store")]
        if not 1 <= len(items) <= 2: raise Reject(f"the .zip must hold exactly one file, or fmlist.db with its fmprog.db (it has {len(items)})")
        if sum(i.file_size for i in items) > datafile.MAX_FILE: raise Reject(f"the file is larger than {datafile.MAX_FILE // 1024} KB (disk0 limit)")
        return [(z.read(i), i.filename.rsplit("/", 1)[-1]) for i in items]
    if label and "." in label and len(label) < 60: name = label
    for ext in (".tle.txt", ".cw.txt"):                              # GitHub wants .txt: "sats.tle.txt" -> "sats.tle"
        if name.lower().endswith(ext): name = name[:-4]
    return [(b, name)]


def check_files(files, category, target):
    """the checked files, the main one first: [(bytes, name, info), ...]; two files only as a known pair (datafile.COMPANIONS)"""
    out = [(d, n, datafile.check(d, n, category, target if len(files) == 1 else "")) for d, n in files]
    if len(out) == 1: return out
    for a, b in (out, out[::-1]):
        if b[2]["format"] in datafile.COMPANIONS.get(a[2]["format"], ()): return [a, b]
    raise datafile.DataError("two files in one entry are taken only for an FM list with its programme guide (fmlist.db + fmprog.db); share the others one by one")


def file_meta(base, data, name, info):
    return {"file": base, "name": name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest(), "format": info["format"], "label": info["label"],
            "target": info["target"], "type": info["type"], "compress": info["compress"], "records": info["records"], "summary": info["summary"]}


def next_version(meta):
    if not meta or not meta["versions"]: return "1"
    last = meta["versions"][0]["version"]
    m = re.match(r"^(.*?)(\d+)$", last)
    return f"{m.group(1)}{int(m.group(2)) + 1}" if m else last + ".1"


def publish_data(issue, owner):
    sec = sections(issue.get("body", ""))
    login = issue["user"]["login"]
    title = clean(field(sec, "title"))[:60]
    if len(title) < 3: raise Reject("give the entry a **Title** (3-60 characters)")
    cat_label = clean(field(sec, "category")).lower()
    category = CAT_BY_LABEL.get(cat_label) or (cat_label if cat_label in datafile.CATEGORIES else None)
    if not category: raise Reject("pick a **Category**")
    region = clean(field(sec, "region"))[:40]
    desc = clean(field(sec, "description"))
    if len(desc) < 20: raise Reject("the **Description** is too short: say what is in the file, where it comes from and for which area (20-1500 characters)")
    files = get_files(field(sec, "file"))
    target = clean(field(sec, "disk0 file name"))
    try:
        files = check_files(files, category, target)
    except datafile.DataError as e:
        raise Reject(f"the file is not taken: {e}")
    slug = slugify(title)
    ddir = os.path.join(ROOT, "data", slug)
    meta_path = os.path.join(ddir, "data.json")
    meta = json.load(open(meta_path, encoding="utf-8")) if os.path.exists(meta_path) else None
    is_owner = meta is None or login.lower() in (meta["owner"].lower(), owner.lower())
    if not is_owner:
        raise Reject(f"**{meta['title']}** belongs to @{meta['owner']}: only that account can publish new versions of it. "
                     "Give your entry another title if it is a different file.")
    ver = clean(field(sec, "version")) or next_version(meta)
    if not VERSION.match(ver): raise Reject("the **Version** may use 0-9 A-Z a-z . _ - (up to 16 characters)")
    vdir = os.path.join(ddir, ver)
    os.makedirs(vdir, exist_ok=True)
    for f in os.listdir(vdir): os.remove(os.path.join(vdir, f))      # the same version again (a fix by its owner): replaced
    metas = []
    for data, fname, info in files:
        base = re.sub(r"[^0-9A-Za-z._-]", "_", info["target"].rsplit("/", 1)[-1]) or "data.bin"
        open(os.path.join(vdir, base), "wb").write(data)
        metas.append(file_meta(base, data, fname, info))
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    v = {"version": ver, "published": now, "issue": issue["number"], "by": login, **metas[0], "notes": clean(field(sec, "what's new"))[:1500]}
    if len(metas) > 1: v["extra"] = metas[1:]                         # an older Manager reads only the main file
    if not meta: meta = {"slug": slug, "owner": login, "created": now, "versions": []}
    meta.update({"title": title, "category": category, "region": region, "desc": desc[:1500], "updated": now})
    meta["versions"] = [x for x in meta["versions"] if x["version"] != ver]
    meta["versions"].insert(0, v)
    json.dump(meta, open(meta_path, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    return meta, v


def main():
    ev = json.load(open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8"))
    issue = ev["issue"]
    owner = os.environ.get("REPO_OWNER", "")
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    site = f"https://{repo.split('/')[0].lower()}.github.io/{repo.split('/')[1]}/" if "/" in repo else ""
    out = open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a")
    try:
        meta, v = publish_data(issue, owner)
        msg = (f"### ✅ {meta['title']} {v['version']} is shared\n\n"
               f"| | |\n|---|---|\n| Category | {datafile.CATEGORY_LABEL[meta['category']]} |\n| Region | {meta['region'] or '-'} |\n"
               f"| Format | {v['label']} - {v['summary']} |\n| On the radio | disk0 `{v['target']}`{' (LZ4)' if v['compress'] else ''} |\n"
               + "".join(f"| With it | {x['label']} - {x['summary']}, disk0 `{x['target']}` |\n" for x in v.get("extra", [])) +
               f"| Size | {v['size']:,} bytes |\n| SHA-256 | `{v['sha256']}` |\n\n"
               f"It shows on the store in a minute or two: {site}#/data/{meta['slug']}\n\n"
               "Thank you! To publish a new version later, open another **Share data** issue with the same title.")
        out.write(f"ok=true\nslug={meta['slug']}\nversion={v['version']}\n")
    except Reject as e:
        msg = f"### ❌ Not shared\n\n{e}\n\nFix it and **edit this issue** (or open a new one): it is checked again automatically."
        out.write("ok=false\n")
    except Exception as e:                                                # a network error, a GitHub change ...
        msg = f"### ⚠️ Could not process this upload\n\n`{type(e).__name__}: {e}`\n\nThe store's owner has been notified (this issue stays open)."
        out.write("ok=false\n")
    print(msg)
    open(os.path.join(ROOT, "result.md"), "w", encoding="utf-8").write(msg)


if __name__ == "__main__":
    main()
