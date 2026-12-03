"""Kiem thu hoi quy cho lop CauHinh."""

import copy
from pathlib import Path
from typing import Any

import pytest
import yaml

from tai_nan_giao_thong.cau_hinh import CauHinh
from tai_nan_giao_thong.lop_co_so import LoiCauHinh


def tao_du_lieu_hop_le() -> dict[str, Any]:
    """Tao ban sao tu dien cau hinh hop le dung cho cac ca kiem thu."""
    return {
        "nhom": "14",
        "thanh_vien": ["24280035", "24280108", "24280014", "24280075"],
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
            "phuong_tien": ["crash_unit_id", "crash_record_id", "unit_no"],
            "nguoi": [
                "person_id",
                "crash_record_id",
                "person_type",
                "injury_classification",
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
            "moc_doi_xe": [
                {"ten": "0-4", "tu": 0, "den": 4},
                {"ten": "15+", "tu": 15, "den": None},
            ],
        },
        "bieu_do": {
            "dpi": 150,
            "danh_sach": ["h1_ksi_theo_nhom_anh_sang.png"],
        },
    }


def test_cau_hinh_tu_tep_va_truy_xuat_hop_le(tmp_path: Path) -> None:
    """Doc tep YAML hop le va truy xuat qua __getitem__, __contains__, lay."""
    tep = tmp_path / "cau_hinh.yaml"
    tep.write_text(yaml.safe_dump(tao_du_lieu_hop_le()), encoding="utf-8")

    ch = CauHinh.tu_tep(tep)
    assert ch["nam"] == 2024
    assert "api" in ch
    assert "khong_co" not in ch
    assert ch.lay("khong_co", 99) == 99

    with pytest.raises(LoiCauHinh, match="khong_co"):
        _ = ch["khong_co"]


def test_tu_tep_byte_khong_hop_le_utf8(tmp_path: Path) -> None:
    """Tep chua byte sai UTF-8 phai chuyen thanh LoiCauHinh kem ten tep va UTF-8."""
    tep = tmp_path / "sai_ma.yaml"
    tep.write_bytes(b"nhom: \xff\xfe\x00")

    with pytest.raises(LoiCauHinh, match="sai_ma.yaml.*UTF-8"):
        CauHinh.tu_tep(tep)


def test_tu_tep_gia_tri_yaml_gay_value_error_phat_loi_cau_hinh(tmp_path: Path) -> None:
    """Noi dung YAML lam safe_load nem ValueError (nhu ngay sai) phai ra LoiCauHinh."""
    tep = tmp_path / "ngay_sai.yaml"
    tep.write_text("ngay_loi: 2024-02-31T10:00:00Z\n", encoding="utf-8")

    with pytest.raises(LoiCauHinh, match="ngay_sai.yaml"):
        CauHinh.tu_tep(tep)


def test_cot_tai_danh_sach_long_nhau_phat_loi_cau_hinh() -> None:
    """Phan tu la danh sach long [[person_id]] phai phat LoiCauHinh thay vi TypeError."""
    du_lieu = tao_du_lieu_hop_le()
    du_lieu["cot_tai"]["nguoi"] = [["person_id"]]

    with pytest.raises(LoiCauHinh, match=r"cot_tai\.nguoi\[0\]"):
        CauHinh(du_lieu)


def test_cot_tai_chua_ten_cot_dang_so_phat_loi_cau_hinh() -> None:
    """Them so nguyen vao cot_tai du cot bat buoc van du van phai bi chan."""
    du_lieu = tao_du_lieu_hop_le()
    du_lieu["cot_tai"]["nguoi"].append(17)

    with pytest.raises(LoiCauHinh, match=r"cot_tai\.nguoi\[4\]"):
        CauHinh(du_lieu)


def test_cot_bat_buoc_tron_chuoi_va_so_phat_loi_cau_hinh() -> None:
    """Danh sach tron kieu [cot_thieu, 17] phai phat LoiCauHinh truoc khi sorted."""
    du_lieu = tao_du_lieu_hop_le()
    du_lieu["cot_bat_buoc"]["nguoi"] = ["cot_thieu", 17]

    with pytest.raises(LoiCauHinh, match=r"cot_bat_buoc\.nguoi\[1\]"):
        CauHinh(du_lieu)


@pytest.mark.parametrize(
    "khoa_lon", ["duong_dan", "api", "lam_sach", "phan_tich", "bieu_do"]
)
def test_khoi_cau_hinh_bang_null_phat_loi_cau_hinh(khoa_lon: str) -> None:
    """Dat bat ky khoi cau hinh nao thanh null phai phat LoiCauHinh kem ten khoa."""
    du_lieu = tao_du_lieu_hop_le()
    du_lieu[khoa_lon] = None

    with pytest.raises(LoiCauHinh, match=khoa_lon):
        CauHinh(du_lieu)


def test_api_ma_bang_rong_hoac_url_sai_phat_loi_cau_hinh() -> None:
    """api.ma_bang rong {} hoac api.url_goc thieu http(s)/hostname phai bi tu choi."""
    du_lieu_rong = tao_du_lieu_hop_le()
    du_lieu_rong["api"]["ma_bang"] = {}
    with pytest.raises(LoiCauHinh, match=r"api\.ma_bang"):
        CauHinh(du_lieu_rong)

    for url_sai in ("ftp://data.cityofchicago.org", "https://", "https://[::1"):
        du_lieu_url = copy.deepcopy(tao_du_lieu_hop_le())
        du_lieu_url["api"]["url_goc"] = url_sai
        with pytest.raises(LoiCauHinh, match=r"api\.url_goc"):
            CauHinh(du_lieu_url)


def test_duong_dan_thieu_khoa_con_phat_loi_cau_hinh() -> None:
    """Thieu mot duong dan bat buoc trong khoi duong_dan phai phat LoiCauHinh."""
    du_lieu = tao_du_lieu_hop_le()
    del du_lieu["duong_dan"]["tep_tom_tat"]

    with pytest.raises(LoiCauHinh, match=r"duong_dan\.tep_tom_tat"):
        CauHinh(du_lieu)


@pytest.mark.parametrize(
    ("khoa_min", "khoa_max", "gia_tri_min", "gia_tri_max"),
    [
        ("nam_xe_min", "nam_xe_max", 9999, 2025),
        ("tuoi_min", "tuoi_max", 80, 10),
        ("vi_do_min", "vi_do_max", 45.0, 41.0),
        ("kinh_do_min", "kinh_do_max", -80.0, -88.0),
    ],
)
def test_mien_hop_le_min_lon_hon_max_phat_loi_cau_hinh(
    khoa_min: str, khoa_max: str, gia_tri_min: float, gia_tri_max: float
) -> None:
    """Moi cap nguong co min > max trong lam_sach.mien_hop_le deu phai phat LoiCauHinh."""
    du_lieu = tao_du_lieu_hop_le()
    du_lieu["lam_sach"]["mien_hop_le"][khoa_min] = gia_tri_min
    du_lieu["lam_sach"]["mien_hop_le"][khoa_max] = gia_tri_max

    with pytest.raises(LoiCauHinh, match=rf"lam_sach\.mien_hop_le\.{khoa_min}"):
        CauHinh(du_lieu)


def test_kieu_bool_bi_loai_khoi_truong_so_nguyen() -> None:
    """Gia tri True/False khong duoc chap nhan cho cac khoa so nguyen."""
    du_lieu = tao_du_lieu_hop_le()
    du_lieu["seed"] = True

    with pytest.raises(LoiCauHinh, match="seed"):
        CauHinh(du_lieu)
