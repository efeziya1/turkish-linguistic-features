"""Ölçümü yapan tlf'nin kaynağı: bu depo, son commit (2026-12-23, Efe).

Her ölçüm çıktısına ``surum()`` değerini yazar (ör. ``0.4.0+7b18f4f``). Depoda kodda ya da
``scripts/``te commit'lenmemiş değişiklik varsa durur: sayı, bir commit'e bağlanamayan koddan çıkmasın.
``degisiklige_izin=True`` (``measure.py --allow-dirty``) yalnız betiği sınamak içindir; sürüm o zaman
``+dirty`` ekiyle yazılır.
"""
import subprocess
from pathlib import Path

import turkish_linguistic_features as tlf

DEPO = Path(__file__).resolve().parents[2]


def _git(*arg: str) -> str:
    return subprocess.run(["git", "-C", str(DEPO), *arg], capture_output=True, text=True,
                          encoding="utf-8", check=True).stdout.strip()


def surum(degisiklige_izin: bool = False) -> str:
    assert Path(tlf.__file__).resolve().is_relative_to(DEPO), f"tlf bu depodan kurulu değil: {tlf.__file__}"
    degisik = _git("status", "--porcelain", "--", "turkish_linguistic_features", "scripts")
    kimlik = f"{tlf.__version__}+{_git('rev-parse', '--short', 'HEAD')}"
    if degisik and not degisiklige_izin:
        raise SystemExit("tlf deposunda commit'lenmemiş değişiklik var:\n" + degisik)
    return kimlik + ("+dirty" if degisik else "")
