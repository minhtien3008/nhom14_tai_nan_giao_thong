"""Cau hinh chung cho pytest: them thu muc src/ vao sys.path de nhap duoc goi tai_nan_giao_thong."""

import sys
from pathlib import Path


def pytest_configure(config) -> None:
    """Them src/ vao dau sys.path truoc khi pytest thu thap cac tep test_*.py."""
    thu_muc_src = Path(__file__).resolve().parent.parent / "src"

    duong_dan = str(thu_muc_src)
    if duong_dan not in sys.path:
        sys.path.insert(0, duong_dan)
