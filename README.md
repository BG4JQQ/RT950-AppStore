# RT-950 App Store

Community apps for the **RT-950 Pro** radio with the **CEC Dock firmware**: browse them on the store page, install them with the
**CEC RT-950 Manager** (Apps → catalogue **App Store**), share your own.

## Upload an app

1. Build your package with the CEC Dock SDK (`make` → `build/yourapp.cpk`). `package.json` decides how it is listed:
   `"categories"`, `"desc"` (one line), `"description"` (40-1000 bytes), `"version"`.
2. Put the `.cpk` into a `.zip` (GitHub issues do not take `.cpk` attachments).
3. Open **[Upload an app](../../issues/new?template=upload-app.yml)**, drop the zip and up to 6 screenshots, submit.

A GitHub Action checks the package (format, CRC, size, the radio's slot limits), files it under `apps/<name>/<version>/`, makes the
icon PNG from the package, rebuilds `catalog.json` and the page, and answers in the issue. An app belongs to the account that
uploaded it first; only that account (or the store owner) can publish new versions of it.

## Share data

Data files for the radio's disk0 - FM station lists, satellite TLE sets / channels, shortwave schedules by region, maps made with
the Manager, repeaters, places, a frequency DB, CW messages, other files - are shared the same way:

1. Easiest: CEC RT-950 Manager → **Shared data** → *Share a file*: it zips the file and opens the form below filled in.
2. Or open **[Share data](../../issues/new?template=upload-data.yml)** by hand: title, category, region, description, and one file
   (a `.zip` holding it - GitHub takes no `.db` files - or a `.txt` / `.csv` / `.tle.txt` as it is), up to 512 KB. An FM list
   (`fmlist.db`) may have its programme guide (`fmprog.db`) in the same `.zip`: the Manager writes both.

`tools/publish_data.py` (Action `publish-data.yml`) checks the file with `tools/datafile.py` (known formats are parsed: `FML1`,
`SWDB` + CRC, `SATI`, `AIRM`, `AIR1`, `RPTR`, `PLAC`, `FDB1`, TLE checksums, CW lines; programs / app packages are refused), files it
under `data/<slug>/<version>/` and records the disk0 name, type and storage (LZ4 or not) the Manager writes it with. `data.json`
lists them; the page shows them under **Data**, the Manager on its *Shared data* page. Same rules as apps: an entry belongs to the
account that shared it first (same title = same entry); hide one with `"hidden": true` in `data/<slug>/data.json`.
Test: `python tools/test_publish_data.py` (sample uploads in a scratch copy, no network).

## How it works

| Path | What |
|---|---|
| `index.html`, `assets/` | the store page (static, reads `catalog.json`) |
| `catalog.json`, `feed.xml` | built by `tools/build_catalog.py` from `apps/` (the Manager reads `catalog.json` too) |
| `apps/<slug>/app.json` | owner, versions, screenshots, notes |
| `apps/<slug>/<version>/` | the `.cpk`, `icon.png`, screenshots |
| `tools/cpk.py` | reads a package (no code is run), draws its icon |
| `tools/publish.py` | an upload issue → a published version |
| `tools/seed.py` | publish packages from a PC as the owner |
| `data/<slug>/data.json`, `data/<slug>/<version>/` | shared data: owner, versions, the file |
| `data.json` | built by `tools/build_catalog.py` from `data/` |
| `tools/datafile.py`, `tools/publish_data.py` | data file checks, a "Share data" issue → a published file |
| `.github/workflows/` | `publish.yml` / `publish-data.yml` (issues), `site.yml` (GitHub Pages) |

Taking an app down: set `"hidden": true` in its `app.json` (or delete its folder) and push.

Python standard library only; nothing to install.
