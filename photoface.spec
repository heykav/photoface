# -*- mode: python ; coding: utf-8 -*-
"""PyInstaller spec for photoface. Build with:

    pip install pyinstaller
    python scripts/download_models.py   # fails closed until hashes are pinned
    pyinstaller photoface.spec

Bundles the downloaded ONNX models into the executable itself (via `datas`)
so a packaged app needs no separate model-download step - `paths.models_dir()`
resolves to the PyInstaller extraction dir (`sys._MEIPASS`) at runtime, where
this places them under `models/`.

Verification status: the macOS .app path (COLLECT + BUNDLE below) was built
and launch-tested locally - it starts, detects it's frozen, and writes its
database under ~/.photoface/ as designed. The plain onedir COLLECT output
used for Windows/Linux follows standard PyInstaller practice for those
platforms but has not been built or run on either in this repo - CI's
release workflow is what actually exercises them, on real Windows/Linux
runners, before anything is attached to a release.
"""

import os
import sys

# Set by CI from the git tag (v1.2.3 -> 1.2.3); "0.0.0" for local builds.
VERSION = os.environ.get("PHOTOFACE_VERSION", "0.0.0")

a = Analysis(
    ["main.py"],
    pathex=[],
    binaries=[],
    # models + the license texts a redistributed build must carry
    # (photoface MIT, SFace Apache-2.0, Qt LGPL notice) - see README "License"
    datas=[("models", "models"), ("LICENSE", "."),
           ("packaging/THIRD-PARTY-NOTICES.txt", ".")],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    # never needed at runtime; keeps the bundle smaller
    excludes=["tkinter", "pytest", "hypothesis"],
    noarchive=False,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="photoface",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)

# onedir, not onefile: a macOS .app bundle needs its resources (including the
# bundled `models/` datas) laid out on disk under Contents/, which only the
# COLLECT + BUNDLE combination produces correctly - onefile mode packs
# everything into a single self-extracting binary instead, which is why an
# earlier version of this spec built successfully but silently shipped an
# app with no model files inside it at all.
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="photoface",
)

if sys.platform == "darwin":
    BUNDLE(
        coll,
        name="photoface.app",
        icon=None,
        bundle_identifier="com.photoface.app",
        version=VERSION,
        info_plist={
            "CFBundleShortVersionString": VERSION,
            "CFBundleVersion": VERSION,
            "NSHighResolutionCapable": True,
            "LSMinimumSystemVersion": "11.0",
            # Photos the user picks may live in Pictures/Desktop/Documents
            # or on external drives; macOS shows these strings when asking.
            "NSPhotoLibraryUsageDescription":
                "photoface reads photos you choose, on this Mac only.",
            "NSDesktopFolderUsageDescription":
                "photoface reads photos you choose, on this Mac only.",
            "NSDocumentsFolderUsageDescription":
                "photoface reads photos you choose, on this Mac only.",
            "NSRemovableVolumesUsageDescription":
                "photoface reads photos you choose, on this Mac only.",
        },
    )
# Windows/Linux: the COLLECT step above already produced dist/photoface/ as
# a plain onedir folder (photoface.exe + its libraries on Windows, photoface
# + its libraries on Linux) - that folder is the distributable as-is, no
# further bundling step is applicable on those platforms.
