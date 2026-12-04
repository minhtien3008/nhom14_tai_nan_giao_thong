"""Kiem thu cho lop NguonDuLieu trong lop_co_so."""

import copy
from pathlib import Path

import pandas as pd
import pytest

from tai_nan_giao_thong.cau_hinh import CauHinh
from tai_nan_giao_thong.lop_co_so import NguonDuLieu, ThieuCotError


class _NguonThu(NguonDuLieu):
    """Lop con toi gian chi khai bao ten_bang de kiem thu _doc_cac_trang_csv."""

    def __init__(self, ten_bang: str, thu_muc: Path, cau_hinh: CauHinh) -> None:
        self.ten_bang = ten_bang
        super().__init__(thu_muc, cau_hinh=cau_hinh)

    def doc(self) -> pd.DataFrame:
        return self._doc_cac_trang_csv()


def _cau_hinh_nho() -> CauHinh:
    """Lay cau hinh mac dinh va rut gon cot_tai de du lieu mau ngan gon."""
    du_lieu = copy.deepcopy(CauHinh.mac_dinh()._du_lieu)
    du_lieu["cot_tai"]["phuong_tien"] = [
        "crash_unit_id",
        "crash_record_id",
        "unit_no",
        "vehicle_type",
    ]
    du_lieu["cot_tai"]["nguoi"] = [
        "person_id",
        "crash_record_id",
        "person_type",
        "injury_classification",
        "city",
    ]
    return CauHinh(du_lieu)


def test_nguon_du_lieu_lay_cot_tai_tu_cau_hinh(tmp_path: Path) -> None:
    """Tu dong loc theo cot_tai trong CauHinh va cap nhat len, repr."""
    (tmp_path / "trang_001.csv").write_text(
        "crash_unit_id,crash_record_id,unit_no,vehicle_type,cot_thua\n"
        "001,R1,1,PASSENGER,X\n",
        encoding="utf-8",
    )
    nguon = _NguonThu("phuong_tien", tmp_path, _cau_hinh_nho())
    df = nguon.doc()

    assert list(df.columns) == [
        "crash_unit_id",
        "crash_record_id",
        "unit_no",
        "vehicle_type",
    ]
    assert len(nguon) == 1
    assert repr(nguon) == f"_NguonThu('{tmp_path.as_posix()}', 1 dong)"


def test_trang_sau_thieu_cot_phat_thieu_cot_error(tmp_path: Path) -> None:
    """Trang thu hai thieu cot trong cot_tai phai phat ThieuCotError kem ten tep."""
    (tmp_path / "trang_001.csv").write_text(
        "crash_unit_id,crash_record_id,unit_no,vehicle_type\n1,R1,1,PASSENGER\n",
        encoding="utf-8",
    )
    (tmp_path / "trang_002.csv").write_text(
        "crash_unit_id,crash_record_id,unit_no\n2,R2,1\n",
        encoding="utf-8",
    )
    nguon = _NguonThu("phuong_tien", tmp_path, _cau_hinh_nho())
    with pytest.raises(ThieuCotError, match=r"vehicle_type.*trang_002\.csv"):
        nguon.doc()


def test_giu_nhan_na_nhung_chuyen_o_trong_thanh_nan(tmp_path: Path) -> None:
    """Giu nguyen chuoi 'NA'/'N/A' khi nap; chi o rong '' moi thanh NaN."""
    (tmp_path / "trang_001.csv").write_text(
        "person_id,crash_record_id,person_type,injury_classification,city\n"
        "P1,R1,DRIVER,FATAL,NA\n"
        "P2,R1,PASSENGER,FATAL,N/A\n"
        "P3,R1,PASSENGER,FATAL,\n",
        encoding="utf-8",
    )
    df = _NguonThu("nguoi", tmp_path, _cau_hinh_nho()).doc()
    assert list(df["city"].iloc[:2]) == ["NA", "N/A"]
    assert pd.isna(df.loc[2, "city"])
