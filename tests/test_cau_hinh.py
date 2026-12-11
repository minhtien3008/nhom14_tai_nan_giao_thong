"""Kiem thu hoi quy cho lop CauHinh."""

import copy
from pathlib import Path
from typing import Any

import pandas as pd
import pytest
import yaml

from tai_nan_giao_thong.cau_hinh import CauHinh
from tai_nan_giao_thong.lop_co_so import LoiCauHinh


def tao_du_lieu_hop_le() -> dict[str, Any]:
    """Tao ban sao tu dien cau hinh hop le tu cau_hinh.yaml mac dinh."""
    return copy.deepcopy(CauHinh.mac_dinh()._du_lieu)


def test_cau_hinh_tu_tep_va_truy_xuat_hop_le(tmp_path: Path) -> None:
    """Doc tep YAML hop le va truy xuat qua __getitem__, __contains__, lay."""
    tep = tmp_path / "cau_hinh.yaml"
    tep.write_text(yaml.safe_dump(tao_du_lieu_hop_le()), encoding="utf-8")

    ch = CauHinh.tu_tep(tep)
    assert ch["nam"] == 2024
    assert isinstance(ch["cau_hoi"], str) and "KSI" in ch["cau_hoi"]
    assert "api" in ch
    assert "khong_co" not in ch
    assert ch.lay("khong_co", 99) == 99

    with pytest.raises(LoiCauHinh, match="khong_co"):
        _ = ch["khong_co"]


def test_cau_hinh_mac_dinh_khop_luoc_do_17_cot_va_giu_na() -> None:
    """Cau hinh mac dinh tao dung 17 cot dau ra theo thu tu luoc do 2 va giu NA."""
    ch = CauHinh.mac_dinh()
    kieu = ch["lam_sach"]["kieu_cot_dau_ra"]
    doi_ten = ch["lam_sach"]["doi_ten_cot"]
    ten_sau_doi = [doi_ten.get(cot, cot) for cot in kieu]

    assert ten_sau_doi == [
        "ma_nguoi",
        "ma_vu",
        "ma_xe",
        "loai_nguoi",
        "muc_thuong",
        "la_ksi",
        "tuoi",
        "gioi_tinh",
        "thanh_pho",
        "thoi_diem",
        "gio",
        "anh_sang",
        "thoi_tiet",
        "loai_bao_cao",
        "loai_don_vi",
        "loai_xe",
        "nam_xe",
    ]
    bang_mau = pd.DataFrame({cot: [pd.NA] for cot in kieu}).astype(kieu)
    ket_qua = bang_mau.rename(columns=doi_ten)
    assert list(ket_qua.columns) == ten_sau_doi
    assert ket_qua.isna().all().all()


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


def test_cot_tai_va_cot_bat_buoc_sai_kieu_phat_loi_cau_hinh() -> None:
    """Phan tu long nhau hoac khong phai chuoi trong cot_tai/cot_bat_buoc phai bi chan."""
    du_lieu_long = tao_du_lieu_hop_le()
    du_lieu_long["cot_tai"]["nguoi"] = [["person_id"]]
    with pytest.raises(LoiCauHinh, match=r"cot_tai\.nguoi\[0\]"):
        CauHinh(du_lieu_long)

    du_lieu_so = tao_du_lieu_hop_le()
    vi_tri = len(du_lieu_so["cot_tai"]["nguoi"])
    du_lieu_so["cot_tai"]["nguoi"].append(17)
    with pytest.raises(LoiCauHinh, match=rf"cot_tai\.nguoi\[{vi_tri}\]"):
        CauHinh(du_lieu_so)

    du_lieu_bb = tao_du_lieu_hop_le()
    du_lieu_bb["cot_bat_buoc"]["nguoi"] = ["cot_thieu", 17]
    with pytest.raises(LoiCauHinh, match=r"cot_bat_buoc\.nguoi\[1\]"):
        CauHinh(du_lieu_bb)


@pytest.mark.parametrize(
    "khoa_lon", ["duong_dan", "api", "lam_sach", "phan_tich", "bieu_do"]
)
def test_khoi_cau_hinh_bang_null_phat_loi_cau_hinh(khoa_lon: str) -> None:
    """Dat bat ky khoi cau hinh nao thanh null phai phat LoiCauHinh kem ten khoa."""
    du_lieu = tao_du_lieu_hop_le()
    du_lieu[khoa_lon] = None

    with pytest.raises(LoiCauHinh, match=khoa_lon):
        CauHinh(du_lieu)


def test_api_va_duong_dan_sai_phat_loi_cau_hinh() -> None:
    """api.ma_bang rong, api.url_goc sai hoac thieu duong_dan phai phat LoiCauHinh."""
    du_lieu_rong = tao_du_lieu_hop_le()
    du_lieu_rong["api"]["ma_bang"] = {}
    with pytest.raises(LoiCauHinh, match=r"api\.ma_bang"):
        CauHinh(du_lieu_rong)

    for url_sai in ("ftp://data.cityofchicago.org", "https://", "https://[::1"):
        du_lieu_url = tao_du_lieu_hop_le()
        du_lieu_url["api"]["url_goc"] = url_sai
        with pytest.raises(LoiCauHinh, match=r"api\.url_goc"):
            CauHinh(du_lieu_url)

    du_lieu_dd = tao_du_lieu_hop_le()
    del du_lieu_dd["duong_dan"]["tep_tom_tat"]
    with pytest.raises(LoiCauHinh, match=r"duong_dan\.tep_tom_tat"):
        CauHinh(du_lieu_dd)


@pytest.mark.parametrize(
    ("khoa_min", "khoa_max", "gia_tri_min", "gia_tri_max"),
    [
        ("nam_xe_min", "nam_xe_max", 9999, 2025),
        ("tuoi_min", "tuoi_max", 80, 10),
        ("gio_min", "gio_max", 20, 5),
        ("gio_min", "gio_max", -1, 23),
        ("gio_min", "gio_max", 0, 24),
        ("vi_do_min", "vi_do_max", 45.0, 41.0),
        ("kinh_do_min", "kinh_do_max", -80.0, -88.0),
    ],
)
def test_mien_hop_le_sai_nguong_phat_loi_cau_hinh(
    khoa_min: str, khoa_max: str, gia_tri_min: float, gia_tri_max: float
) -> None:
    """Moi cap nguong sai trong lam_sach.mien_hop_le (gom gio_min/gio_max) deu bi chan."""
    du_lieu = tao_du_lieu_hop_le()
    du_lieu["lam_sach"]["mien_hop_le"][khoa_min] = gia_tri_min
    du_lieu["lam_sach"]["mien_hop_le"][khoa_max] = gia_tri_max

    with pytest.raises(LoiCauHinh, match=rf"lam_sach\.mien_hop_le\.{khoa_min}"):
        CauHinh(du_lieu)


def test_kieu_bool_bi_loai_khoi_truong_so_nguyen() -> None:
    """Gia tri True/False khong duoc chap nhan cho seed va gio_min/gio_max."""
    du_lieu = tao_du_lieu_hop_le()
    du_lieu["seed"] = True
    with pytest.raises(LoiCauHinh, match="seed"):
        CauHinh(du_lieu)

    du_lieu_gio = tao_du_lieu_hop_le()
    du_lieu_gio["lam_sach"]["mien_hop_le"]["gio_min"] = True
    with pytest.raises(LoiCauHinh, match="gio_min"):
        CauHinh(du_lieu_gio)


@pytest.mark.parametrize(
    ("sua_du_lieu", "mau_loi"),
    [
        (lambda d: d["lam_sach"].pop("cot_danh_muc"), r"cot_danh_muc"),
        (lambda d: d["lam_sach"]["cot_danh_muc"].pop("nguoi"), r"cot_danh_muc"),
        (
            lambda d: d["lam_sach"]["cot_danh_muc"]["nguoi"].append("person_id"),
            r"ma dinh danh",
        ),
        (
            lambda d: d["lam_sach"]["cot_danh_muc"]["va_cham"].append("khong_tai"),
            r"cot_tai\.va_cham",
        ),
        (
            lambda d: d["lam_sach"].update(tuoi_0_khong_hop_le_voi=[""]),
            r"tuoi_0_khong_hop_le_voi",
        ),
        (
            lambda d: d["lam_sach"].update(muc_thuong_hop_le=None),
            r"muc_thuong_hop_le",
        ),
        (
            lambda d: d["phan_tich"]["muc_thuong_ksi"].append("NHAN_LA"),
            r"muc_thuong_hop_le",
        ),
    ],
)
def test_lam_sach_khoa_moi_va_ksi_mau_thuan_phat_loi_cau_hinh(
    sua_du_lieu: Any, mau_loi: str
) -> None:
    """Kiem tra cot_danh_muc, tuoi_0_khong_hop_le_voi, muc_thuong_hop_le va KSI."""
    du_lieu = tao_du_lieu_hop_le()
    sua_du_lieu(du_lieu)
    with pytest.raises(LoiCauHinh, match=mau_loi):
        CauHinh(du_lieu)


@pytest.mark.parametrize(
    ("sua_du_lieu", "mau_loi"),
    [
        (lambda d: d["lam_sach"].pop("cot_ghep"), r"cot_ghep"),
        (lambda d: d["lam_sach"]["cot_ghep"].pop("va_cham"), r"cot_ghep"),
        (lambda d: d["lam_sach"]["cot_ghep"].update(nguoi=[]), r"cot_ghep\.nguoi"),
        (lambda d: d["lam_sach"]["cot_ghep"]["nguoi"].append("age"), r"trung lap"),
        (
            lambda d: d["lam_sach"]["cot_ghep"]["va_cham"].append("la_ksi"),
            r"cot_tai\.va_cham",
        ),
        (
            lambda d: d["lam_sach"]["cot_ghep"]["phuong_tien"].remove("vehicle_id"),
            r"khoa ghep",
        ),
        (
            lambda d: d["lam_sach"]["cot_ghep"]["phuong_tien"].append(
                "crash_record_id"
            ),
            r"giao nhau|trung ten",
        ),
        (
            lambda d: d["lam_sach"]["kieu_cot_dau_ra"].update(age="int64"),
            r"kieu giu NA",
        ),
        (
            lambda d: d["lam_sach"]["kieu_cot_dau_ra"].pop("city"),
            r"khong khop",
        ),
        (
            lambda d: d["lam_sach"]["kieu_cot_dau_ra"].update(cot_thua="string"),
            r"khong khop",
        ),
        (
            lambda d: d["lam_sach"]["doi_ten_cot"].update(city="ma_nguoi"),
            r"trung lap",
        ),
    ],
)
def test_cot_ghep_va_kieu_cot_dau_ra_khong_hop_le_phat_loi_cau_hinh(
    sua_du_lieu: Any, mau_loi: str
) -> None:
    """Chan moi sai lech o cot_ghep, kieu_cot_dau_ra va doi_ten_cot trung ten."""
    du_lieu = tao_du_lieu_hop_le()
    sua_du_lieu(du_lieu)
    with pytest.raises(LoiCauHinh, match=mau_loi):
        CauHinh(du_lieu)


@pytest.mark.parametrize(
    ("khoa", "gia_tri_sai"),
    [
        ("cot_bat_buoc_phan_nhom", []),
        ("nhom_nguoi_mac_dinh", ""),
        ("nhom_anh_sang_mac_dinh", None),
        ("nhom_nguoi_ap_dung_doi_xe", [123]),
    ],
)
def test_phan_tich_khoa_phan_nhom_moi_sai_phat_loi_cau_hinh(
    khoa: str, gia_tri_sai: Any
) -> None:
    """Bon khoa phan nhom moi trong phan_tich phai dung kieu va khong rong."""
    du_lieu = tao_du_lieu_hop_le()
    du_lieu["phan_tich"][khoa] = gia_tri_sai
    with pytest.raises(LoiCauHinh, match=rf"phan_tich\.{khoa}"):
        CauHinh(du_lieu)


@pytest.mark.parametrize(
    ("sua_du_lieu", "mau_loi"),
    [
        (
            lambda d: d["phan_tich"].pop("nhom_so_sanh"),
            r"phan_tich\.nhom_so_sanh",
        ),
        (
            lambda d: d["phan_tich"].update(doi_xe_so_sanh=["0-4", "15+"]),
            r"phan_tich\.doi_xe_so_sanh",
        ),
        (
            lambda d: d["phan_tich"]["anh_sang_so_sanh"].pop("dem"),
            r"phai co dung cac vai tro",
        ),
        (
            lambda d: d["phan_tich"]["nhom_so_sanh"].update(xe_may="khac"),
            r"phai co dung cac vai tro",
        ),
        (
            lambda d: d["phan_tich"]["nhom_so_sanh"].update(di_bo="PEDESTRIAN"),
            r"khong thuoc nhom da khai bao",
        ),
        (
            lambda d: d["phan_tich"]["anh_sang_so_sanh"].update(dem="khong_ro"),
            r"khong thuoc nhom da khai bao",
        ),
        (
            lambda d: d["phan_tich"]["doi_xe_so_sanh"].update(cu="20+"),
            r"khong thuoc nhom da khai bao",
        ),
        (
            lambda d: d["phan_tich"]["anh_sang_so_sanh"].update(ngay="dem"),
            r"cac nhom khac nhau",
        ),
        (
            lambda d: d["phan_tich"]["doi_xe_so_sanh"].update(moi="15+"),
            r"cac nhom khac nhau",
        ),
        (
            lambda d: d["phan_tich"]["nhom_so_sanh"].update(xe_dap="di_bo"),
            r"cac nhom khac nhau",
        ),
    ],
)
def test_phan_tich_khoa_so_sanh_sai_phat_loi_cau_hinh(
    sua_du_lieu: Any, mau_loi: str
) -> None:
    """Ba khoa *_so_sanh trong phan_tich phai du vai tro, dung nhom va phan biet."""
    du_lieu = tao_du_lieu_hop_le()
    sua_du_lieu(du_lieu)
    with pytest.raises(LoiCauHinh, match=mau_loi):
        CauHinh(du_lieu)


def test_nhom_nguoi_ap_dung_doi_xe_kiem_tra_nhan_thuoc_nhom_nguoi() -> None:
    """Khoa nhom_nguoi_ap_dung_doi_xe chap nhan ['tren_o_to'] va chan nhan la."""
    du_lieu_dung = tao_du_lieu_hop_le()
    du_lieu_dung["phan_tich"]["nhom_nguoi_ap_dung_doi_xe"] = ["tren_o_to"]
    ch = CauHinh(du_lieu_dung)
    assert ch["phan_tich"]["nhom_nguoi_ap_dung_doi_xe"] == ["tren_o_to"]

    du_lieu_sai = tao_du_lieu_hop_le()
    du_lieu_sai["phan_tich"]["nhom_nguoi_ap_dung_doi_xe"] = ["trne_o_to"]
    with pytest.raises(
        LoiCauHinh,
        match=r"phan_tich\.nhom_nguoi_ap_dung_doi_xe.*trne_o_to",
    ):
        CauHinh(du_lieu_sai)


@pytest.mark.parametrize(
    "cot_thieu",
    ["loai_nguoi", "anh_sang", "loai_xe", "nam_xe"],
)
def test_cot_bat_buoc_phan_nhom_thieu_tung_cot_phat_loi_cau_hinh(
    cot_thieu: str,
) -> None:
    """Danh sach day du 4 cot hop le; bo bat ky cot nao phai phat LoiCauHinh."""
    du_lieu_du = tao_du_lieu_hop_le()
    assert set(du_lieu_du["phan_tich"]["cot_bat_buoc_phan_nhom"]) >= {
        "loai_nguoi",
        "anh_sang",
        "loai_xe",
        "nam_xe",
    }
    CauHinh(du_lieu_du)

    du_lieu_thieu = tao_du_lieu_hop_le()
    du_lieu_thieu["phan_tich"]["cot_bat_buoc_phan_nhom"].remove(cot_thieu)
    with pytest.raises(
        LoiCauHinh,
        match=rf"phan_tich\.cot_bat_buoc_phan_nhom.*{cot_thieu}",
    ):
        CauHinh(du_lieu_thieu)


@pytest.mark.parametrize(
    ("sua_du_lieu", "mau_loi"),
    [
        (
            lambda d: d["drive"].update(khoa_la={"va_cham": "x"}),
            r"Khoi 'drive' chua khoa khong hop le",
        ),
        (
            lambda d: d["drive"]["sha256"].update(bang_la="a" * 64),
            r"drive\.sha256.*bang_la",
        ),
        (
            lambda d: d["drive"]["sha256"].update(va_cham="12345"),
            r"drive\.sha256\.va_cham.*64 ky tu",
        ),
        (
            lambda d: d["drive"]["sha256"].update(va_cham="g" * 64),
            r"drive\.sha256\.va_cham.*64 ky tu",
        ),
        (
            lambda d: d["drive"]["sha256"].update(va_cham=["a" * 64, "123"]),
            r"drive\.sha256\.va_cham.*64 ky tu",
        ),
        (
            lambda d: d["drive"]["sha256"].update(va_cham=["a" * 64]),
            r"So luong phan tu",
        ),
    ],
)
def test_drive_sha256_khong_hop_le_phat_loi_cau_hinh(
    sua_du_lieu: Any, mau_loi: str
) -> None:
    """Khoi drive.sha256 phai dung ten bang va la chuoi hex 64 ky tu."""
    du_lieu = tao_du_lieu_hop_le()
    sua_du_lieu(du_lieu)
    with pytest.raises(LoiCauHinh, match=mau_loi):
        CauHinh(du_lieu)


@pytest.mark.parametrize(
    "sua_du_lieu",
    [
        lambda d: d.pop("cau_hoi"),
        lambda d: d.update(cau_hoi="   "),
        lambda d: d.update(cau_hoi=None),
        lambda d: d.update(cau_hoi=2024),
    ],
)
def test_cau_hoi_thieu_hoac_sai_kieu_phat_loi_cau_hinh(sua_du_lieu: Any) -> None:
    """Khoa cau_hoi phai ton tai va la chuoi khong rong."""
    du_lieu = tao_du_lieu_hop_le()
    sua_du_lieu(du_lieu)
    with pytest.raises(LoiCauHinh, match="cau_hoi"):
        CauHinh(du_lieu)
