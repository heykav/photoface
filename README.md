<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/img/hero-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/img/hero-light.svg">
    <img alt="photoface banner in a terminal window: six faceless avatar tokens regroup into three people, with the tagline 'Find the people in your photo library. Without uploading a single photo.' (illustration, not real people)" src="docs/img/hero-light.svg" width="100%">
  </picture>
</p>

<p align="center">
  <a href="#install"><img src="https://img.shields.io/badge/Run%20locally-Install-161715?style=for-the-badge&labelColor=0d0e0c" alt="Run photoface locally"></a>
  &nbsp;&nbsp;
  <a href="https://github.com/heykav/photoface/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-view-161715?style=for-the-badge&labelColor=0d0e0c" alt="View the license"></a>
  &nbsp;&nbsp;
  <a href="https://github.com/heykav"><img src="https://img.shields.io/badge/More%20by-heykav-161715?style=for-the-badge&labelColor=0d0e0c" alt="More projects by heykav"></a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/showreel.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/img/showreel-light.svg">
  <img src="docs/img/showreel.svg" width="100%" alt="An animated terminal that walks through photoface's pipeline stage by stage, beside an animated sketch of what it does. Decorative, not output.">
</picture>



# photoface

[![tests](https://github.com/heykav/photoface/actions/workflows/tests.yml/badge.svg)](https://github.com/heykav/photoface/actions/workflows/tests.yml)

A local-first desktop app (PySide6) that groups the people in a folder of
photos, without sending a single photo anywhere. Point it at a folder;
it detects faces (OpenCV YuNet), embeds them (SFace), clusters them into
people, and lets you browse by person, tag, place, or possible duplicate -
correcting the grouping by hand where it gets it wrong.

## Install

Download the installer for your computer from the latest
[release](https://github.com/heykav/photoface/releases) (or, for test builds,
from the **Artifacts** of a run of the
[build workflow](https://github.com/heykav/photoface/actions/workflows/build.yml)):

| System | File | How to install |
|---|---|---|
| macOS 11+ (Apple Silicon) | `photoface-macOS.dmg` | Open it and drag **photoface** to **Applications**. |
| Windows 10/11 (64-bit) | `photoface-Windows-setup.exe` | Run it. Installs for your user only, no admin rights needed. |
| Linux (x86-64) | `photoface-Linux.tar.gz` | Unpack and run `photoface/photoface`. |

The face models are inside the installer, so the app never downloads
anything. **The builds are not signed yet**, so the first launch warns you:
on macOS right-click the app and choose **Open** (or **System Settings >
Privacy & Security > Open Anyway**); on Windows choose **More info > Run
anyway**. Check a download against the release's `SHA256SUMS.txt` if you
want to be sure it is the file CI built. How the owner can add signing and
notarization: [docs/SIGNING.md](docs/SIGNING.md).

## What this is / is not

**It is** a private, offline browser and sorter for a personal photo folder,
with manual corrections that the automatic clustering respects ("pinned"
faces never move).

**It is not** a photo editor, a cloud service, or a face *identification*
system: it clusters faces that look alike within your library and never
names anyone on its own. Clustering quality depends on the SFace model and
on photo quality - expect some mistakes (that is what the manual pinning is
for). It does not modify, move, rename or delete your original photos.

## Privacy

- **All processing is local.** Detection, embedding, clustering, hashing and
  EXIF reading run on your machine. The code contains no telemetry, upload,
  or account logic (audited: the only network-capable code is listed below).
- **Network use, exhaustively:** (1) `scripts/download_models.py` downloads
  the two ONNX models from GitHub (opencv/opencv_zoo) once; (2) clicking
  "open in OpenStreetMap" in the lightbox opens your browser at
  openstreetmap.org with that photo's coordinates in the URL - only when you
  click it. The app never calls the download code itself.
- **What leaves the machine:** no photo, thumbnail, face crop, embedding,
  file name or path is ever sent anywhere. The model download is a plain
  HTTPS GET to GitHub that carries nothing about your photos (GitHub sees
  your IP address and a Python user agent). The only photo-derived data
  that can leave is one photo's GPS latitude/longitude, in the
  OpenStreetMap URL, when you click that button.
- **What is stored, and where** (nothing else is written):
  - `photoface.db` (SQLite): photo paths, size/mtime, dimensions, capture
    date and GPS from EXIF, a perceptual hash, face boxes, 128-number face
    embeddings, person names/colours, tags. Next to the code when run from
    source; `~/.photoface/` for a packaged build. Face embeddings are
    biometric-like data: delete this file to erase them.
  - `photoface.db.bak-v<N>`: a copy made before a schema upgrade.
  - `thumbcache/`: downsized JPEG thumbnails of your photos.
  - `models/`: the ONNX models (and `*.sha256` records).
  - Qt `QSettings` (view options, last folder path).
- Your original photos are only ever opened read-only.

## Screenshots

![The real photoface window on macOS: the photo grid with coloured face boxes, the People sidebar listing six people, and the new "Export albums..." button in the top bar. Synthetic demo photos.](docs/img/real-app-window.png)

*The real app, running on macOS (a capture of the actual window, not a
render). The photos are the synthetic demo library described below - no real
person is shown - and its people were grouped by the stand-in engine, since
faceless avatar tokens give the real face models nothing to find. To open the
same library yourself:*
`python scripts/make_screenshots.py --library demo && PHOTOFACE_DATA_DIR=demo python main.py`

**All images below are synthetic demo data.** No real person's photo is
shown: the "photos" are procedurally drawn, faceless avatar tokens, and the
face embeddings are synthetic (a stand-in engine replaces the YuNet/SFace
models, which were not available where these were made). Everything else -
scanning, EXIF/GPS parsing, greedy and average-linkage clustering, SQLite, and
the real Qt widgets - is the app's own code. They show how the interface
behaves, not how accurate real face recognition is. Regenerate them with
`python scripts/make_screenshots.py` (seeded; see the script's docstring).

| | |
|---|---|
| ![People sidebar with six clustered synthetic people and the photo gallery with coloured face boxes. Synthetic demo data.](docs/img/people-overview.png) | ![Gallery filtered to one synthetic person, showing only that person's photos. Synthetic demo data.](docs/img/person-grid.png) |
| **People and gallery.** Six synthetic identities recovered as six people, with per-person face boxes and tag dots. | **One person's photos.** Selecting a person in the sidebar filters the grid. |
| ![Gallery filtered to possible duplicates, showing two pairs and a triple of near-identical synthetic photos. Synthetic demo data.](docs/img/duplicates.png) | ![Lightbox showing a synthetic two-person photo with named face boxes, capture date and a synthetic GPS position in the footer. Synthetic demo data.](docs/img/lightbox-exif.png) |
| **Possible duplicates.** Re-exports of the same shot surface together (perceptual-hash groups). | **Lightbox and EXIF.** Named face boxes, capture date, and a synthetic GPS position. |

Two earlier captures (also synthetic placeholder photos) are kept in
[`screenshots/`](screenshots/): [gallery](screenshots/gallery.png) and
[lightbox](screenshots/lightbox.png).

## How it works

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/pipeline-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/img/pipeline-light.svg">
  <img alt="Pipeline diagram: 1 scan the folder, 2 detect faces with YuNet, 3 embed with SFace, 4 greedy online clustering, 5 average-linkage recluster, 6 pinned corrections preserved, 7 stored in SQLite. Everything runs on the user's machine; the only network use is the one-time model download." src="docs/img/pipeline-light.svg" width="100%">
</picture>

The banner and pipeline diagram are animated SVGs (tokens regroup, arrows flow). The resting frame is the finished state, and `prefers-reduced-motion` turns the motion off. Both are drawn by `scripts/make_docs_art.py`.

## Features

- Recursively scans a folder for jpg/jpeg/png/webp/bmp/tiff images.
- Face detection with OpenCV **YuNet**, face embeddings with **SFace**
  (both fetched from the OpenCV Zoo).
- Two-stage clustering: a fast greedy incremental pass while analysis runs,
  then a full average-linkage re-clustering pass (`Recluster now` in the
  sidebar, or automatically after each analysis run).
- Manual face edits (move to another person, split off a new person, delete
  a false detection) are **pinned** - reclustering never moves a pinned
  face to a different person again, and two different pinned identities are
  never merged into each other.
- **People search**: type in the box above the People list to show only
  people whose name contains the text (any case); selections are kept.
- **First run**: an empty library shows a short welcome with the three steps
  (choose a folder, Analyze, rename/export) and the privacy promise; an empty
  *filtered* view says which it is, so "no results" is never confused with
  "no photos".
- People sidebar: rename, merge, or delete a person; multi-select filters
  the gallery with AND semantics (photos where all selected people appear).
- **Tags**: right-click any photo (in the gallery) to add a tag or remove an
  existing one; each tag gets its own stable color (derived from its name)
  shown as a dot on the card; the tags sidebar list filters the gallery
  alongside the person filter, combined with AND.
- **Possible-duplicates detection**: every photo gets a perceptual hash
  (dHash) at analysis time; a sidebar toggle filters the gallery down to
  photos whose hash is within a small distance of another photo's - re-saves,
  light edits, or re-exports of the same shot - grouped with a union-find
  pass so a whole chain of near-duplicates surfaces together, not just pairs.
- Full-size lightbox viewer: mouse-wheel zoom centered on the cursor,
  click-drag pan, ←/→ or on-screen buttons to move through the *current
  filtered* set, Esc/background-click/✕ to close.
- **Gallery keyboard navigation**: arrow keys move the selection (grid-aware,
  using the current column count), Enter opens the selected photo, Esc clears
  the person filter.
- EXIF: capture date shown in the lightbox and used for date sorting; GPS
  coordinates shown, with copy-to-clipboard and "open in OpenStreetMap";
  a sidebar toggle filters the gallery to geotagged photos only.
- **Folder watching**: optionally watches the analyzed folder (and every
  subfolder) and automatically re-analyzes, debounced 2s after changes go
  quiet so a big copy operation triggers one re-scan, not dozens.
- **Export albums**: copy each person's photos into a folder of their own
  (`Export albums…` in the top bar exports the selected people, or everyone;
  right-click a person for just them). Originals are only read, copies keep
  their dates, re-running an export skips what is already there, and an
  existing file is never overwritten (a clash gets a " (2)" suffix). A
  destination inside the analyzed folder is refused, so copies are not
  re-scanned as new photos.
- **Fast first scan**: each photo is opened once and, for JPEGs, decoded
  straight at reduced size (libjpeg draft mode, never below 2048 px on the
  long side) for detection, EXIF and hashing together; decoding runs on a
  thread pool ahead of the detector. On an M-series Mac, 120 synthetic
  12-megapixel JPEGs took 4.7 s instead of 16.5 s (about 3.5x faster) with
  the real models. Re-scanning an unchanged library reads no photo at all.
- Thumbnails are cached on disk (keyed by path + mtime), so a large library
  re-opens fast instead of re-decoding every photo.
- Settings dialog: preview aspect (3:4 or 4:3), face-box visibility on
  thumbnails, sort order, clustering similarity threshold, folder watching,
  log verbosity - all persisted between launches via `QSettings`.
- SQLite persistence; unchanged files (same mtime + size) are skipped on
  re-analysis instead of being re-detected from scratch. Schema changes
  (e.g. adding the duplicate-detection hash column) migrate forward
  automatically for an existing database (versioned via `PRAGMA user_version`,
  backed up first, and a database from a newer photoface is refused).

## Run from source

Requires Python 3.10+.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/download_models.py   # fetches + checks the models; see "Model integrity"
python main.py
```

Type or browse to a folder in the top bar and press **Analyze**. On Linux,
PySide6 needs the system libraries `libegl1 libgl1 libxkbcommon0`
(headless/CI use: `QT_QPA_PLATFORM=offscreen`).

### Model integrity

`download_models.py` writes each model to a temporary `*.part` file, checks
its SHA-256 (and size, when pinned), and only then renames it into place.
On any failure - offline, HTTP error, empty file, size or hash mismatch -
the temporary file is deleted and nothing is installed; an existing model
that fails its check is removed before re-downloading. The app re-checks
the models each time it loads them and refuses to use them if a check
fails.

The policy is **fail closed**: a model is only accepted when its expected
SHA-256 is known, either pinned in `model_files.MODELS` or recorded earlier
by an explicit trust-on-first-use step.

**Both models are pinned** in `model_files.MODELS` to the SHA-256 and size
in the Git LFS pointers of opencv/opencv_zoo (`main`), so a plain
`python scripts/download_models.py` verifies them with no extra step. For a
model that is not pinned (for example, if you swap in another version), you
can accept it explicitly:

```bash
python scripts/download_models.py --trust-on-first-use
# or: PHOTOFACE_TRUST_ON_FIRST_USE=1 python scripts/download_models.py
```

This downloads the models (or hashes files you copied into `models/` by
hand), prints each SHA-256 and size, and records the hash in
`models/<name>.sha256`; every later run verifies against that record.
Compare the printed hashes with the LFS pointers of the two files in
https://github.com/opencv/opencv_zoo and paste them into `model_files.py`
to pin them. `--strict` refuses unpinned models even with trust-on-first-use.
The build workflow never uses trust-on-first-use.

## Tests

```bash
pip install -r requirements-dev.txt
QT_QPA_PLATFORM=offscreen pytest
```

195 tests, none needing the ONNX models or a display (a stub engine and
synthetic embeddings stand in): clustering properties and quality on
synthetic data (determinism, pinned faces never move, idempotence, empty and
single-member inputs, purity/completeness), database migrations and crash
rollback, "originals are never modified", EXIF/GPS edge cases, model-download
integrity, duplicate detection, and headless smoke tests of the real
`MainWindow`. CI (`.github/workflows/tests.yml`) runs them on Python
3.10-3.12 with Qt's offscreen platform, plus a lint job.

## How clustering behaves

Cosine similarity of SFace embeddings; default threshold 0.363 (the OpenCV
Zoo's published "same person" cutoff, adjustable in Settings - higher means
fewer false merges, lower means fewer split identities). The result is
deterministic for a given input order, pinned faces never change person,
reclustering twice changes nothing, and existing people (including renamed
ones) are reused rather than recreated. It runs as one database transaction.

Measured on *synthetic* 128-d embeddings only (`tests/synth.py`; real SFace
accuracy is not measured here because the models could not be downloaded in
the development sandbox): well-separated identities are recovered exactly
(purity 1.00, completeness 1.00); very noisy identities fragment (purity
1.00, completeness 0.34); identities whose centroids nearly coincide
collapse into one (purity 0.33) - no threshold fixes data that ambiguous.

## Project layout

| Path                         | Purpose                                          |
|------------------------------|---------------------------------------------------|
| `main.py`                    | Desktop entry point (QApplication + theme)        |
| `gui/`                       | PySide6 UI: main window, gallery, sidebar, lightbox, settings |
| `analyzer.py`                | Folder scanning, EXIF, perceptual hashing, face detection/embedding, ties clustering to the DB |
| `clustering.py`              | Greedy incremental assignment + average-linkage re-clustering + stable person mapping |
| `database.py`                | SQLite schema, versioned migrations, transactions, query helpers |
| `exif_utils.py`              | Defensive EXIF date / GPS parsing                 |
| `model_files.py`             | Model locations, pinned hashes, verified download |
| `exporter.py`                | Per-person album export (copies only)             |
| `packaging/`                 | DMG script, Windows installer script, third-party notices |
| `docs/SIGNING.md`            | How to sign and notarize the installers           |
| `paths.py`                   | Path resolution (source vs. a future frozen bundle) |
| `scripts/download_models.py` | Downloads YuNet and SFace ONNX models from the OpenCV Zoo |
| `scripts/make_screenshots.py` | Regenerates `docs/img/*.png` from a synthetic demo library (no models, no real photos) |
| `scripts/make_docs_art.py`   | Regenerates the banner/diagram SVGs and the 1280x640 social-preview PNG in `docs/img/` |
| `docs/img/`                  | README artwork (all synthetic; `social-preview.png` is for GitHub's repo social preview) |
| `tests/`                     | Pytest suite: clustering, database, data safety, EXIF, hashing, model download, headless GUI |
| `.github/workflows/tests.yml`| CI: runs the test suite on Python 3.10-3.12, plus a lint job |

## Storage

- `photoface.db` next to the code when running from source (see `paths.py`
  for where a packaged build would put it instead).
- Thumbnail cache and downloaded models live in `thumbcache/` and `models/`.
- View settings (aspect, face-box visibility, sort order, clustering
  threshold, folder watching, log verbosity) are stored with Qt `QSettings`
  under the `photoface` organization/app name.

## Packaged installers

`.github/workflows/build.yml` builds the installers with PyInstaller
(`photoface.spec`), then a `.dmg` on macOS (`packaging/make_dmg.sh`), an
Inno Setup installer on Windows (`packaging/windows/photoface.iss`) and a
`.tar.gz` on Linux. Every build is launched with `photoface --self-test`
(bundled models verified, loaded and run on a test image) before upload;
on Windows CI also installs silently, self-tests the installed copy and
uninstalls it. It runs when you start it by hand (**Actions > build > Run
workflow**), on pull requests that touch packaging, and on `v*` tags, where
it also creates a **draft** release (never published automatically). Build
the Mac app locally with:

```bash
pip install pyinstaller
python scripts/download_models.py
pyinstaller photoface.spec
dist/photoface.app/Contents/MacOS/photoface --self-test
packaging/make_dmg.sh dist photoface-macOS.dmg
```

A packaged build keeps its database, thumbnails and log in `~/.photoface/`
(`%USERPROFILE%\.photoface` on Windows); set `PHOTOFACE_DATA_DIR` to use
another folder. Uninstalling leaves that folder alone. The installers carry
`LICENSE` and `THIRD-PARTY-NOTICES.txt` (model and Qt licenses).

## Not yet built (ideas for a v2)

- A dedicated "review duplicates" flow (e.g. pick-one-to-keep, bulk delete)
  beyond just filtering the gallery down to the duplicate groups. Right now
  the app is honest about *which* photos are near-duplicates and gets out
  of the way of the decision about which one to keep — that's a conscious
  scope cut, not an oversight, but it's the first thing worth building next.
- Deeper automated GUI interaction tests. `tests/test_gui_smoke.py` runs
  headless smoke tests of the real `MainWindow` (gallery, people and tag
  filters, recluster, lightbox construction); interactions such as lightbox
  zoom/pan and gallery keyboard navigation are not covered by automated
  tests.

## License

The code in this repository is MIT licensed (see [LICENSE](LICENSE)).

The repository does not contain the model weights; they are downloaded
from the OpenCV Zoo and carry their own licenses. The model licenses below
are those stated in opencv/opencv_zoo, which could not be reached from the
environment this was written in, so check the `LICENSE` file next to each
model there before redistributing. The dependency licenses are taken from
the installed packages' metadata.

| Component | License | Notes |
|---|---|---|
| YuNet (`face_detection_yunet_2023mar.onnx`) | MIT | |
| SFace (`face_recognition_sface_2021dec.onnx`) | Apache-2.0 | Redistribution (e.g. a packaged build that bundles it) must include the Apache-2.0 license text. |
| PySide6 / Qt | LGPL-3.0 (or GPL, or commercial) | Packaged builds must follow the LGPL: Qt stays dynamically linked (the PyInstaller onedir build does this), ship the license text, and let users replace the Qt libraries. |
| opencv-python-headless | Apache-2.0 | The wheels bundle third-party libraries, including FFmpeg (LGPL-2.1); see `LICENSE-3RD-PARTY.txt` in the installed package. |
| NumPy | BSD-3-Clause (plus bundled permissive licenses) | |
| Pillow | MIT-CMU (HPND) | |

None of these restricts commercial use as far as their stated licenses go.
The licenses of the models' training data are not stated here and were not
reviewed. Face embeddings are biometric-like data; how you may process
photos of other people depends on the law where you live.

---

Made with ❤️ in India by [Krishna Anubhav](https://github.com/heykav).

## More from heykav

Other things I have built, in the same spirit: each README says what the code does not do.

<p align="center">
<a href="https://tend.krishnaanubhav.com"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/heykav/heykav/main/assets/cards/tend.svg"><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/heykav/heykav/main/assets/cards/tend-light.svg"><img src="https://raw.githubusercontent.com/heykav/heykav/main/assets/cards/tend.svg" width="49%" alt="Tend"></picture></a>
<a href="https://github.com/heykav/openresume-live"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/heykav/heykav/main/assets/cards/openresume-live.svg"><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/heykav/heykav/main/assets/cards/openresume-live-light.svg"><img src="https://raw.githubusercontent.com/heykav/heykav/main/assets/cards/openresume-live.svg" width="49%" alt="openresume-live"></picture></a>
<a href="https://github.com/heykav/fpga-sim-core"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/heykav/heykav/main/assets/cards/fpga-sim-core.svg"><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/heykav/heykav/main/assets/cards/fpga-sim-core-light.svg"><img src="https://raw.githubusercontent.com/heykav/heykav/main/assets/cards/fpga-sim-core.svg" width="49%" alt="fpga-sim-core"></picture></a>
<a href="https://github.com/heykav/authpilot"><picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/heykav/heykav/main/assets/cards/authpilot.svg"><source media="(prefers-color-scheme: light)" srcset="https://raw.githubusercontent.com/heykav/heykav/main/assets/cards/authpilot-light.svg"><img src="https://raw.githubusercontent.com/heykav/heykav/main/assets/cards/authpilot.svg" width="49%" alt="authpilot"></picture></a>
</p>

<p align="center"><a href="https://github.com/heykav">github.com/heykav</a> · <a href="https://krishnaanubhav.com">krishnaanubhav.com</a> · <a href="https://krishnaanubhav.com/newsletter/">Newsletter</a></p>
