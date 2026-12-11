from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QThread, Signal

from analyzer import Analyzer


class AnalyzeWorker(QThread):
    progress = Signal(int, int, str)   # done, total, current_path
    finished_ok = Signal()
    failed = Signal(str)

    def __init__(self, analyzer: Analyzer, folder: Path, parent=None):
        super().__init__(parent)
        self._analyzer = analyzer
        self._folder = folder
        self._cancelled = False

    def cancel(self) -> None:
        self._cancelled = True

    def run(self) -> None:
        try:
            self._analyzer.analyze_folder(
                self._folder,
                progress=lambda done, total, path: self.progress.emit(done, total, path),
                cancel_check=lambda: self._cancelled,
            )
            if not self._cancelled:
                self._analyzer.recluster_all()
            self.finished_ok.emit()
        except Exception as e:  # noqa: BLE001
            self.failed.emit(str(e))


class ExportWorker(QThread):
    """Copies per-person albums off the UI thread (see exporter.py)."""
    progress = Signal(int, int, str)
    finished_ok = Signal(object)       # exporter.ExportResult
    failed = Signal(str)

    def __init__(self, db, destination: Path, person_ids, parent=None):
        super().__init__(parent)
        self._db = db
        self._destination = destination
        self._person_ids = person_ids
        self._cancelled = False

    def cancel(self) -> None:
        self._cancelled = True

    def run(self) -> None:
        from exporter import export_person_albums
        try:
            result = export_person_albums(
                self._db, self._destination, self._person_ids,
                progress=lambda d, t, p: self.progress.emit(d, t, p),
                cancel_check=lambda: self._cancelled,
            )
            self.finished_ok.emit(result)
        except Exception as e:  # noqa: BLE001
            self.failed.emit(str(e))
