"""Export one album (a plain folder) per person.

For each chosen person, every photo they appear in is copied into
`<destination>/<person name>/`. The originals are only ever read; nothing is
moved, renamed or deleted, and nothing is written outside the destination.
Copies keep the original file's timestamps (shutil.copy2), so other photo
apps still sort them by date.

Re-running an export into the same destination is safe: a file that is
already there with the same size is skipped, and a different file with the
same name gets a " (2)", " (3)" ... suffix instead of overwriting anything.
"""
from __future__ import annotations

import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Iterable, List, Optional

from database import Database

_BAD_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f]')
_RESERVED = {"CON", "PRN", "AUX", "NUL",
             *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}


def safe_folder_name(name: str, fallback: str = "Person") -> str:
    """A folder name that is valid on macOS, Windows and Linux."""
    cleaned = _BAD_CHARS.sub("_", name).strip().rstrip(". ")
    if not cleaned or set(cleaned) <= {"."}:
        cleaned = fallback
    if cleaned.upper().split(".")[0] in _RESERVED:
        cleaned = "_" + cleaned
    return cleaned[:120]


@dataclass
class ExportResult:
    albums: int = 0
    copied: int = 0
    skipped: int = 0           # already present from an earlier export
    missing: List[str] = field(default_factory=list)   # original not found


def _target_for(src: Path, album: Path) -> Optional[Path]:
    """Where `src` goes in `album`; None if an identical-size copy is
    already there."""
    candidate = album / src.name
    n = 2
    while candidate.exists():
        try:
            if candidate.stat().st_size == src.stat().st_size:
                return None
        except OSError:
            pass
        candidate = album / f"{src.stem} ({n}){src.suffix}"
        n += 1
    return candidate


ProgressCB = Callable[[int, int, str], None]


def export_person_albums(db: Database, destination: Path,
                         person_ids: Optional[Iterable[int]] = None,
                         progress: Optional[ProgressCB] = None,
                         cancel_check: Optional[Callable[[], bool]] = None) -> ExportResult:
    """Copy each person's photos into `destination/<name>/`. `person_ids`
    None means every person. Returns counts; never raises for a single
    missing original (it is listed in `missing` instead)."""
    destination = Path(destination)
    persons = db.all_persons()
    if person_ids is not None:
        wanted = set(person_ids)
        persons = [p for p in persons if p["id"] in wanted]

    plan = []
    used_names: dict[str, int] = {}
    for p in persons:
        photos = db.filtered_photos(person_ids=[p["id"]], order_by="date")
        if not photos:
            continue
        folder = safe_folder_name(p["name"], fallback=f"Person {p['id']}")
        key = folder.casefold()   # macOS/Windows folders are case-insensitive
        if key in used_names:
            used_names[key] += 1
            folder = f"{folder} ({used_names[key]})"
        else:
            used_names[key] = 1
        plan.append((folder, [Path(r["path"]) for r in photos]))

    result = ExportResult()
    total = sum(len(paths) for _f, paths in plan)
    done = 0
    for folder, paths in plan:
        album = destination / folder
        album.mkdir(parents=True, exist_ok=True)
        result.albums += 1
        for src in paths:
            if cancel_check and cancel_check():
                return result
            done += 1
            if progress:
                progress(done, total, str(src))
            if not src.is_file():
                result.missing.append(str(src))
                continue
            target = _target_for(src, album)
            if target is None:
                result.skipped += 1
                continue
            shutil.copy2(src, target)
            result.copied += 1
    return result
