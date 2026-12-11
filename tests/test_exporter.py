"""Per-person album export: copies only, originals untouched, safe re-runs."""
import hashlib
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pytest

from analyzer import Analyzer
from database import Database
from exporter import export_person_albums, safe_folder_name
from stubs import StubEngine, make_photos


@pytest.fixture
def library(tmp_path):
    db = Database(tmp_path / "t.db")
    photos = tmp_path / "photos"
    make_photos(photos)                 # identities: 3x red 10, 2x red 200, 1x red 90
    an = Analyzer(db, StubEngine())
    an.analyze_folder(photos)
    an.recluster_all()
    yield db, photos
    db.close()


def _digest(folder: Path) -> dict:
    return {p.name: (hashlib.sha256(p.read_bytes()).hexdigest(), p.stat().st_mtime)
            for p in sorted(folder.iterdir())}


def test_one_folder_per_person_with_their_photos(tmp_path, library):
    db, photos = library
    before = _digest(photos)
    out = tmp_path / "albums"
    res = export_person_albums(db, out)
    persons = db.all_persons()
    assert res.albums == len(persons) == 3
    sizes = sorted(len(list((out / p["name"]).iterdir())) for p in persons)
    assert sizes == [1, 2, 3]
    assert res.copied == 6 and res.skipped == 0 and not res.missing
    assert _digest(photos) == before        # originals unchanged
    # copies keep timestamps
    for album in out.iterdir():
        for f in album.iterdir():
            assert f.stat().st_mtime == pytest.approx((photos / f.name).stat().st_mtime)


def test_only_chosen_people(tmp_path, library):
    db, _ = library
    pid = db.all_persons()[0]["id"]
    res = export_person_albums(db, tmp_path / "out", [pid])
    assert res.albums == 1
    assert [d.name for d in (tmp_path / "out").iterdir()] == [db.all_persons()[0]["name"]]


def test_rerun_skips_and_never_overwrites(tmp_path, library):
    db, _ = library
    out = tmp_path / "albums"
    export_person_albums(db, out)
    again = export_person_albums(db, out)
    assert again.copied == 0 and again.skipped == 6
    # a different file with a clashing name is kept; the copy gets a suffix
    album = next(out.iterdir())
    victim = next(album.iterdir())
    victim.write_bytes(b"user's own file")
    third = export_person_albums(db, out)
    assert victim.read_bytes() == b"user's own file"
    assert third.copied == 1
    assert (album / f"{victim.stem} (2){victim.suffix}").exists()


def test_missing_original_is_reported_not_fatal(tmp_path, library):
    db, photos = library
    next(photos.iterdir()).unlink()
    res = export_person_albums(db, tmp_path / "out")
    assert len(res.missing) == 1 and res.copied == 5


def test_names_that_clash_or_are_unsafe(tmp_path, library):
    db, _ = library
    a, b, c = db.all_persons()
    db.rename_person(a["id"], "Mum")
    db.rename_person(b["id"], "mum")
    db.rename_person(c["id"], 'a/b:c*?')
    export_person_albums(db, tmp_path / "out")
    names = sorted(d.name for d in (tmp_path / "out").iterdir())
    assert names == sorted(["Mum", "mum (2)", "a_b_c__"]) or \
        names == sorted(["mum", "Mum (2)", "a_b_c__"])


@pytest.mark.parametrize("raw,expected", [
    ("Alice", "Alice"), ("  ", "Person"), ("...", "Person"), ("CON", "_CON"),
    ("trailing. ", "trailing"), ("x" * 300, "x" * 120),
])
def test_safe_folder_name(raw, expected):
    assert safe_folder_name(raw) == expected


def test_cancel(tmp_path, library):
    db, _ = library
    res = export_person_albums(db, tmp_path / "out", cancel_check=lambda: True)
    assert res.copied == 0
