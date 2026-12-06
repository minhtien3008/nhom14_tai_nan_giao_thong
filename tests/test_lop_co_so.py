"""Kiem thu hoi quy cho lop NguonDuLieu trong lop_co_so."""

from pathlib import Path
from typing import Any

import pandas as pd
import pytest

from tai_nan_giao_thong.cau_hinh import CauHinh
from tai_nan_giao_thong.lop_co_so import LoiNguonDuLieu, NguonDuLieu, ThieuCotError


def _tao_du_lieu_hop_le() -> dict[str, Any]:
    """Tao tu dien cau hinh hop le toi thieu phuc vu kiem thu NguonDuLieu."""
    return {
        "nhom": "14",
        "thanh_vien": ["24280014"],
        "seed": 20262,
        "nam": 2024,
        "duong_dan": {
            "thu_muc_tho": "data/raw/chicago",
            "thu_muc_tam": "data/interim",
            "thu_muc_sach": "data/processed",
            "thu_muc_bang": "ket_qua/bang",
            "thu_muc_hinh": "ket_qua/hinh",
            "tep_tom_tat": "ket_qua/tom_tat.json",
            "tep_nhat_ky": "ket_qua/nhat_ky.log",
        },
        "api": {
            "url_goc": "https://data.cityofchicago.org/resource",
            "kich_thuoc_trang": 50000,
            "thoi_gian_cho": 120,
            "so_lan_thu_lai": 3,
            "ma_bang": {
                "va_cham": "85ca-t3if",
                "phuong_tien": "68nd-jvt3",
                "nguoi": "u6pd-qa9d",
            },
        },
        "cot_tai": {
            "va_cham": ["crash_record_id", "crash_date", "lighting_condition"],
            "phuong_tien": [
                "crash_unit_id",
                "crash_record_id",
                "unit_no",
                "vehicle_type",
            ],
            "nguoi": [
                "person_id",
                "crash_record_id",
                "person_type",
                "injury_classification",
                "city",
            ],
        },
        "cot_bat_buoc": {
            "va_cham": ["crash_record_id", "crash_date", "lighting_condition"],
            "phuong_tien": ["crash_unit_id", "crash_record_id", "unit_no"],
            "nguoi": [
                "person_id",
                "crash_record_id",
                "person_type",
                "injury_classification",
            ],
        },
        "lam_sach": {
            "gia_tri_gac": {
                "va_cham": {"lighting_condition": ["UNKNOWN"]},
                "phuong_tien": {"vehicle_type": ["UNKNOWN/NA"]},
                "nguoi": {"sex": ["X"]},
            },
            "mien_hop_le": {
                "nam_xe_min": 1950,
                "nam_xe_max": 2025,
                "tuoi_min": 0,
                "tuoi_max": 110,
                "boi_so_toc_do": 5,
                "vi_do_min": 41.6,
                "vi_do_max": 42.1,
                "kinh_do_min": -88.0,
                "kinh_do_max": -87.5,
            },
            "bien_the_thanh_pho": {"CHGO": "CHICAGO"},
            "doi_ten_cot": {"person_id": "ma_nguoi"},
        },
        "phan_tich": {
            "muc_thuong_ksi": ["FATAL", "INCAPACITATING INJURY"],
            "so_nguoi_toi_thieu": 300,
            "nhom_nguoi": {"PEDESTRIAN": "di_bo"},
            "nhom_anh_sang": {"DAYLIGHT": "ngay"},
            "loai_xe_con": ["PASSENGER"],
            "moc_doi_xe": [{"ten": "0-4", "tu": 0, "den": 4}],
        },
        "bieu_do": {"dpi": 150, "danh_sach": ["h1.png"]},
    }


class NguonPhuongTienGia(NguonDuLieu):
    """Lop con gia lap chi khai bao ten_bang de kiem tra doc cot_tai tu CauHinh."""

    ten_bang = "phuong_tien"
    cot_bat_buoc = ("crash_unit_id", "crash_record_id", "unit_no")

    def doc(self) -> pd.DataFrame:
        """Goi truc tiep _doc_cac_trang_csv ma khong gan tay cot_can_doc."""
        return self._doc_cac_trang_csv()


class NguonNguoiGia(NguonDuLieu):
    """Lop con gia lap cho bang nguoi de kiem tra giu nhan 'NA'/'N/A'."""

    ten_bang = "nguoi"

    def doc(self) -> pd.DataFrame:
        """Goi truc tiep _doc_cac_trang_csv."""
        return self._doc_cac_trang_csv()


def test_doc_cac_trang_csv_lay_cot_tai_tu_cau_hinh(tmp_path: Path) -> None:
    """Khi cot_can_doc la None, NguonDuLieu phai loc dung cot_tai trong CauHinh."""
    du_lieu_ch = _tao_du_lieu_hop_le()
    du_lieu_ch["cot_tai"]["phuong_tien"] = [
        "crash_unit_id",
        "crash_record_id",
        "unit_no",
        "vehicle_type",
    ]
    ch = CauHinh(du_lieu_ch)

    (tmp_path / "trang_001.csv").write_text(
        "crash_unit_id,crash_record_id,unit_no,vehicle_type,cot_thua_1,cot_thua_2\n"
        "001,REC1,1,PASSENGER,A,B\n",
        encoding="utf-8",
    )

    nguon = NguonPhuongTienGia(tmp_path, cau_hinh=ch)
    df = nguon.doc()

    assert list(df.columns) == [
        "crash_unit_id",
        "crash_record_id",
        "unit_no",
        "vehicle_type",
    ]
    assert len(nguon) == 1
    assert df.iloc[0]["crash_unit_id"] == "001"
    assert repr(nguon) == f"NguonPhuongTienGia('{tmp_path.as_posix()}', 1 dong)"


def test_trang_thu_hai_thieu_cot_trong_cot_tai_phat_thieu_cot_error(
    tmp_path: Path,
) -> None:
    """Trang sau thieu bat ky cot nao trong cot_tai phai phat ThieuCotError kem ten tep."""
    du_lieu_ch = _tao_du_lieu_hop_le()
    du_lieu_ch["cot_tai"]["phuong_tien"] = [
        "crash_unit_id",
        "crash_record_id",
        "unit_no",
        "vehicle_type",
    ]
    ch = CauHinh(du_lieu_ch)

    (tmp_path / "trang_001.csv").write_text(
        "crash_unit_id,crash_record_id,unit_no,vehicle_type\n1,REC1,1,PASSENGER\n",
        encoding="utf-8",
    )
    tep_loi = tmp_path / "trang_002.csv"
    tep_loi.write_text(
        "crash_unit_id,crash_record_id,unit_no\n2,REC2,1\n",
        encoding="utf-8",
    )

    nguon = NguonPhuongTienGia(tmp_path, cau_hinh=ch)
    with pytest.raises(ThieuCotError, match=r"vehicle_type.*trang_002\.csv"):
        nguon.doc()


def test_giu_nguyen_chuoi_na_nhung_chuyen_o_trong_thanh_nan(tmp_path: Path) -> None:
    """Chuoi 'NA' va 'N/A' phai duoc giu nguyen dang chuoi; chi o rong '' thanh NaN."""
    du_lieu_ch = _tao_du_lieu_hop_le()
    du_lieu_ch["cot_tai"]["nguoi"] = [
        "person_id",
        "crash_record_id",
        "person_type",
        "injury_classification",
        "city",
    ]
    ch = CauHinh(du_lieu_ch)

    (tmp_path / "trang_001.csv").write_text(
        "person_id,crash_record_id,person_type,injury_classification,city\n"
        "P1,R1,DRIVER,NO INDICATION OF INJURY,NA\n"
        "P2,R1,PASSENGER,NO INDICATION OF INJURY,N/A\n"
        "P3,R1,PASSENGER,NO INDICATION OF INJURY,\n",
        encoding="utf-8",
    )

    df = NguonNguoiGia(tmp_path, cau_hinh=ch).doc()
    assert df.loc[0, "city"] == "NA"
    assert df.loc[1, "city"] == "N/A"
    assert pd.isna(df.loc[2, "city"])


def test_thu_muc_khong_ton_tai_hoac_rong_phat_loi_nguon_du_lieu(
    tmp_path: Path,
) -> None:
    """Thu muc khong ton tai hoac khong co tep CSV phai phat LoiNguonDuLieu."""
    ch = CauHinh(_tao_du_lieu_hop_le())

    with pytest.raises(LoiNguonDuLieu):
        NguonPhuongTienGia(tmp_path / "khong_ton_tai", cau_hinh=ch).doc()

    with pytest.raises(LoiNguonDuLieu):
        NguonPhuongTienGia(tmp_path, cau_hinh=ch).doc()
