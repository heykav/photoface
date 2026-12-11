"""The faster first scan: one reduced-size decode per photo, look-ahead
loading on a thread pool, and boxes still stored in full-size coordinates."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import pytest
from PIL import Image

from analyzer import Analyzer, DetectedFace, compute_phash, load_photo
from database import Database
from exif_utils import extract_exif
from stubs import StubEngine, make_photos


@pytest.fixture
def db(tmp_path):
    d = Database(tmp_path / "t.db")
    yield d
    d.close()


def _big_jpeg(path: Path, size=(4000, 3000), orientation=None):
    img = Image.new("RGB", size, (120, 80, 40))
    exif = Image.Exif()
    if orientation:
        exif[0x0112] = orientation
    img.save(path, "JPEG", quality=85, exif=exif.tobytes())
    return path


def test_large_jpeg_is_decoded_reduced_but_reports_full_size(tmp_path):
    p = _big_jpeg(tmp_path / "big.jpg")
    photo = load_photo(p, max_dim=2048)
    assert (photo.width, photo.height) == (4000, 3000)
    h, w = photo.image_bgr.shape[:2]
    assert max(w, h) <= 2048 and max(w, h) >= 1000
    assert photo.scale == pytest.approx(w / 4000)


def test_small_photo_is_not_upscaled(tmp_path):
    p = make_photos(tmp_path / "s", reds=(10,))[0]
    photo = load_photo(p)
    assert photo.scale == 1.0 and photo.image_bgr.shape[:2] == (32, 32)


def test_exif_rotation_swaps_reported_size(tmp_path):
    p = _big_jpeg(tmp_path / "rot.jpg", size=(3000, 2000), orientation=6)
    photo = load_photo(p, max_dim=1024)
    assert (photo.width, photo.height) == (2000, 3000)
    h, w = photo.image_bgr.shape[:2]
    assert h > w


def test_same_exif_and_hash_as_the_standalone_helpers(tmp_path):
    p = make_photos(tmp_path / "s", reds=(200,))[0]
    photo = load_photo(p)
    assert (photo.date, photo.lat, photo.lon) == extract_exif(p)
    assert photo.phash == compute_phash(p)


def test_unreadable_file_returns_none(tmp_path):
    bad = tmp_path / "bad.jpg"
    bad.write_bytes(b"not a jpeg")
    assert load_photo(bad) is None


class _FixedBoxEngine:
    """Reports one face at a fixed place in whatever image it is given."""

    def detect_and_embed(self, image_bgr):
        h, w = image_bgr.shape[:2]
        emb = np.ones(128, dtype=np.float32) / np.sqrt(128)
        return [DetectedFace(w * 0.25, h * 0.5, w * 0.1, h * 0.1, emb, 0.9)]


def test_boxes_are_stored_in_full_size_coordinates(tmp_path, db):
    folder = tmp_path / "photos"
    folder.mkdir()
    _big_jpeg(folder / "big.jpg")
    Analyzer(db, _FixedBoxEngine()).analyze_folder(folder)
    (photo,) = db.all_photos()
    assert (photo["width"], photo["height"]) == (4000, 3000)
    (face,) = db.all_faces()
    assert face["x"] == pytest.approx(1000, rel=0.01)
    assert face["y"] == pytest.approx(1500, rel=0.01)
    assert face["w"] == pytest.approx(400, rel=0.01)


@pytest.mark.parametrize("workers", [1, 4])
def test_results_do_not_depend_on_worker_count(tmp_path, workers):
    folder = tmp_path / "photos"
    make_photos(folder, reds=(10, 200, 90, 10, 200, 90, 10, 150))
    d = Database(tmp_path / f"w{workers}.db")
    try:
        Analyzer(d, StubEngine(), workers=workers).analyze_folder(folder)
        assert len(d.all_photos()) == 8 and len(d.all_faces()) == 8
        assert [Path(r["path"]).name for r in d.all_photos()] == \
            sorted(p.name for p in folder.glob("*.jpg"))
    finally:
        d.close()


def test_unchanged_library_opens_no_photo(tmp_path, db, monkeypatch):
    folder = tmp_path / "photos"
    make_photos(folder)
    an = Analyzer(db, StubEngine())
    an.analyze_folder(folder)
    import analyzer as mod
    monkeypatch.setattr(mod, "load_photo", lambda *_a, **_k: pytest.fail("opened"))
    an.analyze_folder(folder)


def test_cancel_stops_early(tmp_path, db):
    folder = tmp_path / "photos"
    make_photos(folder, reds=tuple(range(0, 240, 10)))
    seen = []
    Analyzer(db, StubEngine(), workers=2).analyze_folder(
        folder, progress=lambda d, t, p: seen.append(d),
        cancel_check=lambda: len(seen) >= 3)
    assert len(db.all_photos()) == 3
