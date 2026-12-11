"""Kiem thu cho mo-dun bieu_do."""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import pytest
import yaml
from PIL import Image

from tai_nan_giao_thong import cau_hinh as mo_dun_cau_hinh
from tai_nan_giao_thong.bieu_do import (
    BieuDoKsiTheoAnhSang,
    BieuDoKsiTheoDoiXe,
    BieuDoKsiTheoGio,
    BoVeBieuDo,
    ve_bieu_do,
)
from tai_nan_giao_thong.cau_hinh import CauHinh
from tai_nan_giao_thong.lop_co_so import BangRongError, LoiDoAn, ThieuCotError
from tai_nan_giao_thong.phan_tich import BoPhanTich


# Kiem thu chi xuat PNG, dung Agg de chay duoc khi may khong co Tk.
plt.switch_backend("Agg")


def _tao_bang(cac_dong: list[tuple]) -> pd.DataFrame:
    bang = pd.DataFrame(
        cac_dong,
        columns=[
            "loai_nguoi",
            "anh_sang",
            "loai_xe",
            "nam_xe",
            "la_ksi",
            "gio",
        ],
    )
    for cot in ["loai_nguoi", "anh_sang", "loai_xe"]:
        bang[cot] = bang[cot].astype("category")
    bang["nam_xe"] = bang["nam_xe"].astype("Int64")
    bang["la_ksi"] = bang["la_ksi"].astype("boolean")
    bang["gio"] = bang["gio"].astype("Int8")
    return bang


@pytest.fixture
def cau_hinh_mau(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> CauHinh:
    tep_goc = Path(__file__).resolve().parents[1] / "cau_hinh.yaml"
    du_lieu = yaml.safe_load(tep_goc.read_text(encoding="utf-8"))
    du_lieu["phan_tich"]["so_nguoi_toi_thieu"] = 2
    tep = tmp_path / "cau_hinh.yaml"
    tep.write_text(yaml.safe_dump(du_lieu, allow_unicode=True), encoding="utf-8")
    monkeypatch.setattr(mo_dun_cau_hinh, "DUONG_DAN_MAC_DINH", tep)
    return CauHinh.mac_dinh()


@pytest.fixture
def nguoi_ghep(cau_hinh_mau: CauHinh) -> pd.DataFrame:
    nam = cau_hinh_mau["nam"]
    bang = _tao_bang(
        [
            ("PEDESTRIAN", "DAYLIGHT", None, None, True, 12),
            ("PEDESTRIAN", "DAYLIGHT", None, None, False, 12),
            ("PEDESTRIAN", "DARKNESS", None, None, True, 22),
            ("PEDESTRIAN", "DARKNESS", None, None, False, 22),
            ("BICYCLE", "DAYLIGHT", None, None, True, 8),
            ("BICYCLE", "DAYLIGHT", None, None, False, 8),
            ("BICYCLE", "DARKNESS", None, None, False, 19),
            ("BICYCLE", "DARKNESS", None, None, False, 19),
            ("DRIVER", "DAYLIGHT", "PASSENGER", nam - 1, True, 12),
            ("DRIVER", "DAYLIGHT", "PASSENGER", nam - 1, False, 12),
            ("PASSENGER", "DARKNESS", "PICKUP", nam - 16, True, 22),
            ("PASSENGER", "DARKNESS", "PICKUP", nam - 16, False, 22),
            ("DRIVER", None, "PASSENGER", None, None, None),
        ]
    )
    bang.index = pd.Index([7] * len(bang), name="gio")
    bang.attrs["thong_tin_lam_sach"] = {"so_dong_sach": len(bang)}
    return bang


def test_ve_bieu_do_tao_du_tep_png(nguoi_ghep: pd.DataFrame, tmp_path: Path) -> None:
    truoc = nguoi_ghep.copy(deep=True)
    cac_tep = ve_bieu_do(nguoi_ghep, tmp_path / "hinh")
    assert [tep.name for tep in cac_tep] == [
        "h1_ksi_theo_nhom_anh_sang.png",
        "h2_ksi_theo_doi_xe.png",
        "h3_ksi_theo_gio.png",
    ]
    for tep in cac_tep:
        with Image.open(tep) as hinh:
            assert hinh.format == "PNG"
            assert hinh.width > 100 and hinh.height > 100
            assert hinh.info["dpi"][0] >= 149.9
    pd.testing.assert_frame_equal(nguoi_ghep, truoc)
    assert nguoi_ghep.attrs == truoc.attrs
    assert plt.get_fignums() == []


def test_ve_bieu_do_bang_rong(nguoi_ghep: pd.DataFrame, tmp_path: Path) -> None:
    dich = tmp_path / "hinh"
    with pytest.raises(BangRongError):
        ve_bieu_do(nguoi_ghep.iloc[:0], dich)
    assert not dich.exists()


@pytest.mark.parametrize("cot", ["loai_nguoi", "anh_sang", "loai_xe", "nam_xe", "la_ksi", "gio"])
def test_ve_bieu_do_thieu_cot(
    nguoi_ghep: pd.DataFrame,
    tmp_path: Path,
    cot: str,
) -> None:
    dich = tmp_path / "hinh"
    with pytest.raises(ThieuCotError, match=cot):
        ve_bieu_do(nguoi_ghep.drop(columns=cot), dich)
    assert not dich.exists()


def test_ve_bieu_do_chi_ghi_vao_thu_muc_ra(
    nguoi_ghep: pd.DataFrame,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.chdir(tmp_path)
    truoc = {p for p in tmp_path.rglob("*") if p.is_file()}
    dich = tmp_path / "thu_muc_chon" / "hinh"
    cac_tep = ve_bieu_do(nguoi_ghep, dich)
    moi = {p for p in tmp_path.rglob("*") if p.is_file()} - truoc
    assert moi == set(cac_tep)
    assert all(p.parent == dich for p in moi)


def test_ve_bieu_do_muc_thuong_toan_thieu(
    nguoi_ghep: pd.DataFrame,
    tmp_path: Path,
) -> None:
    nguoi_ghep["la_ksi"] = pd.array([pd.NA] * len(nguoi_ghep), dtype="boolean")
    assert len(ve_bieu_do(nguoi_ghep, tmp_path / "hinh")) == 3


def test_ve_bieu_do_khong_co_nguoi_tren_xe_con(
    nguoi_ghep: pd.DataFrame,
    tmp_path: Path,
) -> None:
    di_bo = nguoi_ghep.loc[nguoi_ghep["loai_nguoi"].eq("PEDESTRIAN")]
    assert len(ve_bieu_do(di_bo, tmp_path / "hinh")) == 3


def test_ve_bieu_do_doc_dpi_va_thu_tu_tu_yaml(
    nguoi_ghep: pd.DataFrame,
    cau_hinh_mau: CauHinh,
    tmp_path: Path,
) -> None:
    tep = cau_hinh_mau.duong_dan
    du_lieu = yaml.safe_load(tep.read_text(encoding="utf-8"))
    du_lieu["bieu_do"] = {
        "dpi": 180,
        "danh_sach": [BieuDoKsiTheoGio.ten_tep, BieuDoKsiTheoAnhSang.ten_tep],
    }
    tep.write_text(yaml.safe_dump(du_lieu, allow_unicode=True), encoding="utf-8")
    cac_tep = ve_bieu_do(nguoi_ghep, tmp_path / "hinh")
    assert [p.name for p in cac_tep] == du_lieu["bieu_do"]["danh_sach"]
    with Image.open(cac_tep[0]) as hinh:
        assert hinh.info["dpi"][0] == pytest.approx(180, abs=0.1)


def test_ve_bieu_do_ten_khong_ho_tro(
    nguoi_ghep: pd.DataFrame,
    cau_hinh_mau: CauHinh,
    tmp_path: Path,
) -> None:
    tep = cau_hinh_mau.duong_dan
    du_lieu = yaml.safe_load(tep.read_text(encoding="utf-8"))
    du_lieu["bieu_do"]["danh_sach"] = ["khong_ho_tro.png"]
    tep.write_text(yaml.safe_dump(du_lieu), encoding="utf-8")
    with pytest.raises(LoiDoAn, match="khong_ho_tro.png"):
        ve_bieu_do(nguoi_ghep, tmp_path / "hinh")


def test_h1_phan_biet_ty_le_0_va_thieu(cau_hinh_mau: CauHinh) -> None:
    bang = pd.DataFrame(
        [
            ["di_bo", "ngay", 2, 0, 0.0, True],
            ["di_bo", "dem", 1, 1, 100.0, False],
        ],
        columns=[
            "nhom_nguoi",
            "nhom_anh_sang",
            "so_nguoi",
            "so_ksi",
            "ty_le_ksi_pct",
            "du_nguong",
        ],
    )
    hinh, truc = plt.subplots()
    try:
        BieuDoKsiTheoAnhSang(cau_hinh_mau).ve(truc, bang)
        assert truc.patches[0].get_height() == 0
        assert pd.isna(truc.patches[1].get_height())
        assert pd.isna(truc.patches[3].get_height())
        nhan = [text.get_text() for text in truc.texts]
        assert "0/2" in nhan and "1/1*" in nhan
        assert nhan.count("NA") == 4
        assert truc.get_ylim()[0] == 0
    finally:
        plt.close(hinh)


def test_h2_muc_chung_dung_nguoi_tren_xe_con(
    cau_hinh_mau: CauHinh,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    nam = cau_hinh_mau["nam"]
    bang = _tao_bang(
        [
            ("DRIVER", "DAYLIGHT", "PASSENGER", nam - 1, False, 12),
            ("DRIVER", "DAYLIGHT", "PASSENGER", nam - 16, True, 12),
            ("DRIVER", "DAYLIGHT", "PASSENGER", nam - 16, False, 12),
            ("DRIVER", "DAYLIGHT", "PASSENGER", nam - 16, False, 12),
            ("DRIVER", "DAYLIGHT", "PASSENGER", nam - 16, False, 12),
            ("DRIVER", None, "PASSENGER", None, True, 12),
            ("DRIVER", "DAYLIGHT", "PASSENGER", None, None, 12),
            ("DRIVER", "DAYLIGHT", "BUS", nam - 16, True, 12),
            ("PEDESTRIAN", "DAYLIGHT", None, None, True, 12),
        ]
    )
    goc = BieuDoKsiTheoDoiXe.ve
    muc_chung = []

    def ghi_nhan(self, truc, bang_tong_hop):
        goc(self, truc, bang_tong_hop)
        muc_chung.extend(truc.lines[0].get_ydata())

    monkeypatch.setattr(BieuDoKsiTheoDoiXe, "ve", ghi_nhan)
    bo = BoVeBieuDo(BoPhanTich(cau_hinh_mau), [BieuDoKsiTheoDoiXe(cau_hinh_mau)])
    bo.ve(bang, tmp_path / "hinh")
    # 2 KSI / 6 nguoi tren xe con biet muc thuong; gom ca nguoi thieu nam xe.
    assert muc_chung == pytest.approx([100 * 2 / 6] * 2)


def test_h3_hai_o_rieng_va_khong_bien_thieu_thanh_0(cau_hinh_mau: CauHinh) -> None:
    bang = _tao_bang(
        [
            ("PEDESTRIAN", "DAYLIGHT", None, None, True, 0),
            ("PEDESTRIAN", "DAYLIGHT", None, None, False, 0),
            ("PEDESTRIAN", "DAYLIGHT", None, None, None, 1),
            ("PEDESTRIAN", "DARKNESS", None, None, True, 2),
            ("PEDESTRIAN", "DAYLIGHT", None, None, True, None),
        ]
    )
    tong_hop = BoPhanTich(cau_hinh_mau).tong_hop(bang, ["nhom_nguoi", "gio"])
    hinh, truc = plt.subplots(2, 1, sharex=True)
    try:
        BieuDoKsiTheoGio(cau_hinh_mau).ve((truc[0], truc[1]), tong_hop)
        assert len(hinh.axes) == 2
        assert truc[0].lines[0].get_ydata()[0] == 50
        assert pd.isna(truc[0].lines[0].get_ydata()[1])
        assert pd.isna(truc[0].lines[0].get_ydata()[2])
        assert truc[0].lines[1].get_ydata()[2] == 100
        assert truc[1].lines[0].get_ydata()[:3].tolist() == [2, 0, 1]
        assert sum(truc[1].lines[0].get_ydata()) == 3
        assert truc[0].get_ylim()[0] == truc[1].get_ylim()[0] == 0
    finally:
        plt.close(hinh)


def test_ve_bieu_do_dong_hinh_khi_gap_loi(
    nguoi_ghep: pd.DataFrame,
    cau_hinh_mau: CauHinh,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def bao_loi(self, truc, bang_tong_hop):
        raise LoiDoAn("loi ve mau")

    monkeypatch.setattr(BieuDoKsiTheoAnhSang, "ve", bao_loi)
    with pytest.raises(LoiDoAn, match="loi ve mau"):
        ve_bieu_do(nguoi_ghep, tmp_path / "hinh")
    assert plt.get_fignums() == []
