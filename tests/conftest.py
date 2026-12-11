"""Cau hinh chung cho pytest: sys.path va cac fixture doc bo du lieu mau."""

import json
import sys
from pathlib import Path

import pandas as pd
import pytest


def pytest_configure(config) -> None:
    """Them src/ vao dau sys.path truoc khi pytest thu thap cac tep test_*.py."""
    thu_muc_src = Path(__file__).resolve().parent.parent / "src"

    duong_dan = str(thu_muc_src)
    if duong_dan not in sys.path:
        sys.path.insert(0, duong_dan)


@pytest.fixture
def thu_muc_mau() -> Path:
    """Thu muc tests/du_lieu_mau."""
    return Path(__file__).resolve().parent / "du_lieu_mau"


@pytest.fixture
def dap_so_tinh_tay(thu_muc_mau: Path) -> dict:
    """Dap so tinh tay cua bo du lieu mau."""
    tep = thu_muc_mau / "dap_so_tinh_tay.json"
    return json.loads(tep.read_text(encoding="utf-8"))


@pytest.fixture
def ba_bang_mau_tho(thu_muc_mau: Path) -> dict[str, pd.DataFrame]:
    """Ba bang mau dang chuoi, noi cac trang CSV cua tung bang."""
    return {
        ten_bang: pd.concat(
            [
                pd.read_csv(tep, dtype=str, keep_default_na=False, na_values=[""])
                for tep in sorted((thu_muc_mau / ten_bang).glob("trang_*.csv"))
            ],
            ignore_index=True,
        )
        for ten_bang in ("va_cham", "phuong_tien", "nguoi")
    }
