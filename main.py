#!/usr/bin/env python3
"""photoface - desktop entry point.

`photoface --self-test` checks a packaged build without opening a window:
it verifies the bundled models, runs detection on a blank image, prints
"photoface self-test OK" and exits 0 (non-zero on any failure). CI runs it
on every installer it builds.
"""
from __future__ import annotations

import sys


def _say(msg: str, err: bool = False) -> None:
    # a windowed Windows build has no console: sys.stdout/stderr are None
    stream = sys.stderr if err else sys.stdout
    if stream is not None:
        print(msg, file=stream)


def self_test() -> int:
    import numpy as np

    from analyzer import FaceEngine
    from paths import is_frozen, models_dir

    try:
        engine = FaceEngine()
        faces = engine.detect_and_embed(np.zeros((480, 640, 3), dtype=np.uint8))
    except Exception as e:  # noqa: BLE001
        _say(f"photoface self-test FAILED: {e}", err=True)
        return 1
    _say(f"models: {models_dir()}  frozen: {is_frozen()}  faces on blank image: {len(faces)}")
    _say("photoface self-test OK")
    return 0


def main() -> int:
    if "--self-test" in sys.argv[1:]:
        return self_test()

    from PySide6.QtWidgets import QApplication

    from gui.main_window import MainWindow
    from gui.theme import STYLESHEET

    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    app.setApplicationName("photoface")
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
