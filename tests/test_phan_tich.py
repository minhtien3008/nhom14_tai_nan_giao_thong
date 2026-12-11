"""Kiem thu cho mo-dun phan_tich."""

import json
from pathlib import Path

import pandas as pd
import pytest
import yaml

from tai_nan_giao_thong import cau_hinh as mo_dun_cau_hinh
from tai_nan_giao_thong.cau_hinh import CauHinh
from tai_nan_giao_thong.lam_sach import (
    BoGhepNguon,
    BoLamSachNguoi,
    BoLamSachPhuongTien,
    BoLamSachVaCham,
    BoThongKeLamSach,
)
from tai_nan_giao_thong.lop_co_so import BangRongError, LoiDoAn, ThieuCotError
from tai_nan_giao_thong.nap import nap_du_lieu
from tai_nan_giao_thong.phan_tich import (
    BoPhanNhom,
    BoPhanTich,
    tong_hop,
    tra_loi_cau_hoi,
)


def _tao_bang(cac_dong: list[tuple]) -> pd.DataFrame:
    """Tao bang nho voi cac cot can cho phan tich."""
    bang = pd.DataFrame(
        cac_dong,
        columns=["loai_nguoi", "anh_sang", "loai_xe", "nam_xe", "la_ksi"],
    )

    for cot in ["loai_nguoi", "anh_sang", "loai_xe"]:
        bang[cot] = bang[cot].astype("category")

    bang["nam_xe"] = bang["nam_xe"].astype("Int64")
    bang["la_ksi"] = bang["la_ksi"].astype("boolean")
    return bang


@pytest.fixture
def cau_hinh_mau(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> CauHinh:
    """Dung ban sao cau hinh voi nguong nho cho du lieu kiem thu."""
    tep_goc = Path(__file__).resolve().parents[1] / "cau_hinh.yaml"
    du_lieu = yaml.safe_load(tep_goc.read_text(encoding="utf-8"))
    du_lieu["phan_tich"]["so_nguoi_toi_thieu"] = 2

    tep_tam = tmp_path / "cau_hinh.yaml"
    tep_tam.write_text(
        yaml.safe_dump(du_lieu, allow_unicode=True, sort_keys=False),
        encoding="utf-8",
    )
    monkeypatch.setattr(mo_dun_cau_hinh, "DUONG_DAN_MAC_DINH", tep_tam)
    return CauHinh.mac_dinh()


@pytest.mark.parametrize(
    ("tuoi_xe", "nhom"),
    [
        (0, "0-4"),
        (4, "0-4"),
        (5, "5-9"),
        (9, "5-9"),
        (10, "10-14"),
        (14, "10-14"),
        (15, "15+"),
    ],
)
def test_phan_nhom_moc_doi_xe(
    cau_hinh_mau: CauHinh,
    tuoi_xe: int,
    nhom: str,
) -> None:
    """Kiem tra hai dau cua cac khoang tuoi xe."""
    nam_xe = cau_hinh_mau["nam"] - tuoi_xe
    bang = _tao_bang([("DRIVER", "DAYLIGHT", "PASSENGER", nam_xe, True)])

    ket_qua = BoPhanNhom(cau_hinh_mau).phan_nhom(bang)

    assert ket_qua.loc[0, "nhom_doi_xe"] == nhom


def test_phan_nhom_xe_doi_nam_ke_tiep(cau_hinh_mau: CauHinh) -> None:
    """Xe doi nam ke tiep van giu nguoi va de nhom doi xe la NA."""
    nam_xe = cau_hinh_mau["nam"] + 1
    bang = _tao_bang([("DRIVER", "DAYLIGHT", "PASSENGER", nam_xe, True)])

    ket_qua = BoPhanNhom(cau_hinh_mau).phan_nhom(bang)

    assert len(ket_qua) == 1
    assert ket_qua.loc[0, "loai_nguoi"] == "DRIVER"
    assert ket_qua.loc[0, "nam_xe"] == nam_xe
    assert pd.isna(ket_qua.loc[0, "nhom_doi_xe"])


def test_phan_nhom_anh_xa(cau_hinh_mau: CauHinh) -> None:
    """Anh xa dung nhom nguoi, anh sang va pham vi doi xe."""
    nam = cau_hinh_mau["nam"]
    bang = _tao_bang(
        [
            ("PEDESTRIAN", "DAYLIGHT", "PASSENGER", nam - 4, True),
            ("BICYCLE", "DARKNESS", "PASSENGER", nam - 15, False),
            ("DRIVER", "DARKNESS, LIGHTED ROAD", "PASSENGER", nam - 4, True),
            ("PASSENGER", "DAWN", "PICKUP", nam - 15, False),
            ("NON-MOTOR VEHICLE", "DUSK", None, None, False),
            ("DRIVER", None, "BUS", nam - 15, True),
            (None, "NHAN_CHUA_KHAI_BAO", "PASSENGER", nam - 4, None),
            ("DRIVER", "DAYLIGHT", None, nam - 4, False),
        ]
    )
    bang.index = [10, 20, 30, 40, 50, 60, 70, 80]
    truoc = bang.copy(deep=True)

    ket_qua = BoPhanNhom(cau_hinh_mau).phan_nhom(bang)

    assert ket_qua["nhom_nguoi"].tolist() == [
        "di_bo",
        "xe_dap",
        "tren_o_to",
        "tren_o_to",
        "khac",
        "tren_o_to",
        "khac",
        "tren_o_to",
    ]
    assert ket_qua["nhom_anh_sang"].tolist() == [
        "ngay",
        "dem",
        "dem",
        "chang_vang",
        "chang_vang",
        "khong_ro",
        "khong_ro",
        "ngay",
    ]
    assert ket_qua.loc[30, "nhom_doi_xe"] == "0-4"
    assert ket_qua.loc[40, "nhom_doi_xe"] == "15+"
    assert ket_qua.drop(index=[30, 40])["nhom_doi_xe"].isna().all()
    pd.testing.assert_index_equal(ket_qua.index, bang.index)
    pd.testing.assert_frame_equal(bang, truoc)
    pd.testing.assert_frame_equal(ket_qua[bang.columns], truoc)


def test_phan_nhom_nam_xe_toan_thieu(cau_hinh_mau: CauHinh) -> None:
    """Giu nguoi va cac nhom khac khi toan bo nam xe bi thieu."""
    bang = _tao_bang(
        [
            ("DRIVER", "DAYLIGHT", "PASSENGER", None, True),
            ("PASSENGER", "DARKNESS", "PICKUP", None, False),
            ("PEDESTRIAN", "DAYLIGHT", None, None, None),
        ]
    )
    truoc = bang.copy(deep=True)

    ket_qua = BoPhanNhom(cau_hinh_mau).phan_nhom(bang)

    assert len(ket_qua) == len(bang)
    assert ket_qua["nam_xe"].isna().all()
    assert ket_qua["nhom_doi_xe"].isna().all()
    assert ket_qua["nhom_nguoi"].tolist() == ["tren_o_to", "tren_o_to", "di_bo"]
    assert ket_qua["nhom_anh_sang"].tolist() == ["ngay", "dem", "ngay"]
    pd.testing.assert_frame_equal(bang, truoc)


@pytest.fixture
def bang_tong_hop(cau_hinh_mau: CauHinh) -> pd.DataFrame:
    """Tao cac nhom nho co ca KSI, khong KSI va thieu muc thuong."""
    nam = cau_hinh_mau["nam"]
    return _tao_bang(
        [
            ("PEDESTRIAN", "DAYLIGHT", None, None, True),
            ("PEDESTRIAN", "DAYLIGHT", None, None, False),
            ("PEDESTRIAN", "DAYLIGHT", None, None, None),
            ("PEDESTRIAN", "DARKNESS", None, None, False),
            ("PEDESTRIAN", "DARKNESS", None, None, None),
            ("DRIVER", "DAYLIGHT", "PASSENGER", nam - 4, True),
            ("DRIVER", "DAYLIGHT", "PASSENGER", nam - 4, True),
            ("BICYCLE", None, None, None, None),
        ]
    )


def test_tong_hop_theo_nhom_va_anh_sang(bang_tong_hop: pd.DataFrame) -> None:
    """Tinh dung KSI, nguong theo nguoi biet muc thuong va giu nguyen dau vao."""
    truoc = bang_tong_hop.copy(deep=True)
    ket_qua = tong_hop(bang_tong_hop, ["nhom_nguoi", "nhom_anh_sang"])

    assert ket_qua.columns.tolist() == [
        "nhom_nguoi",
        "nhom_anh_sang",
        "so_nguoi",
        "so_ksi",
        "ty_le_ksi_pct",
        "du_nguong",
    ]
    # Sap xep de so sanh tung cot, khong phu thuoc thu tu dong tra ve.
    ket_qua = ket_qua.sort_values(["nhom_nguoi", "nhom_anh_sang"], ignore_index=True)
    assert ket_qua[["nhom_nguoi", "nhom_anh_sang"]].values.tolist() == [
        ["di_bo", "dem"],
        ["di_bo", "ngay"],
        ["tren_o_to", "ngay"],
        ["xe_dap", "khong_ro"],
    ]
    assert ket_qua["so_nguoi"].tolist() == [1, 2, 2, 0]
    assert ket_qua["so_ksi"].tolist() == [0, 1, 2, 0]
    # Nhom dem co 2 dong nhung chi 1 nguoi biet muc thuong, nen chua du nguong 2.
    assert ket_qua["du_nguong"].tolist() == [False, True, True, False]
    assert ket_qua["ty_le_ksi_pct"].iloc[:3].tolist() == pytest.approx(
        [0.0, 50.0, 100.0]
    )
    assert pd.isna(ket_qua["ty_le_ksi_pct"].iloc[3])
    pd.testing.assert_frame_equal(bang_tong_hop, truoc)


def test_tong_hop_muc_thuong_toan_thieu(bang_tong_hop: pd.DataFrame) -> None:
    """Nhom toan NA co hai so dem bang 0 va ty le NA."""
    bang_tong_hop["la_ksi"] = pd.Series(
        pd.NA, index=bang_tong_hop.index, dtype="boolean"
    )

    ket_qua = tong_hop(bang_tong_hop, ["nhom_nguoi", "nhom_anh_sang"])

    assert len(ket_qua) == 4
    assert ket_qua["so_nguoi"].eq(0).all()
    assert ket_qua["so_ksi"].eq(0).all()
    assert ket_qua["ty_le_ksi_pct"].isna().all()
    assert not ket_qua["du_nguong"].any()


def test_tong_hop_giu_nhom_doi_xe_na(bang_tong_hop: pd.DataFrame) -> None:
    """Giu ca nhom khong xac dinh duoc doi xe khi tong hop."""
    ket_qua = tong_hop(bang_tong_hop, ["nhom_doi_xe"])

    assert len(ket_qua) == 2
    nhom_na = ket_qua.loc[ket_qua["nhom_doi_xe"].isna()]
    assert len(nhom_na) == 1
    dong_na = nhom_na.iloc[0]
    assert dong_na["so_nguoi"] == 3
    assert dong_na["so_ksi"] == 1
    assert dong_na["ty_le_ksi_pct"] == pytest.approx(100 / 3)

    nhom_moi = ket_qua.loc[ket_qua["nhom_doi_xe"].eq("0-4").fillna(False)]
    assert len(nhom_moi) == 1
    assert nhom_moi.iloc[0]["so_nguoi"] == 2
    assert nhom_moi.iloc[0]["so_ksi"] == 2


def test_tong_hop_bang_rong(bang_tong_hop: pd.DataFrame) -> None:
    """Bang khong co dong phat sinh BangRongError."""
    with pytest.raises(BangRongError):
        tong_hop(bang_tong_hop.iloc[:0], ["nhom_nguoi"])


@pytest.mark.parametrize(
    "cot_thieu",
    ["loai_nguoi", "anh_sang", "loai_xe", "nam_xe", "la_ksi"],
)
def test_tong_hop_thieu_cot(
    bang_tong_hop: pd.DataFrame,
    cot_thieu: str,
) -> None:
    """Thieu cot dau vao phat sinh ThieuCotError kem ten cot."""
    with pytest.raises(ThieuCotError, match=cot_thieu):
        tong_hop(bang_tong_hop.drop(columns=[cot_thieu]), ["nhom_nguoi"])


def test_tong_hop_cot_khong_ton_tai(bang_tong_hop: pd.DataFrame) -> None:
    """Bao loi khi ten cot trong theo khong ton tai."""
    with pytest.raises(ThieuCotError, match="cot_khong_co"):
        tong_hop(bang_tong_hop, ["cot_khong_co"])


@pytest.mark.parametrize("theo", [[], ["nhom_nguoi", "nhom_nguoi"]])
def test_tong_hop_theo_khong_hop_le(
    bang_tong_hop: pd.DataFrame,
    theo: list[str],
) -> None:
    """Danh sach gom nhom rong hoac lap cot phat sinh LoiDoAn."""
    with pytest.raises(LoiDoAn):
        tong_hop(bang_tong_hop, theo)


@pytest.fixture
def bang_tra_loi(cau_hinh_mau: CauHinh) -> pd.DataFrame:
    """Tao du lieu nho de doi chieu cac chi so tra loi cau hoi."""
    nam = cau_hinh_mau["nam"]
    return _tao_bang(
        [
            ("PEDESTRIAN", "DAYLIGHT", None, None, True),
            ("PEDESTRIAN", "DAYLIGHT", None, None, False),
            ("PEDESTRIAN", "DARKNESS", None, None, True),
            ("PEDESTRIAN", "DARKNESS", None, None, True),
            ("BICYCLE", "DAYLIGHT", None, None, True),
            ("BICYCLE", "DAYLIGHT", None, None, True),
            ("BICYCLE", "DARKNESS", None, None, False),
            ("BICYCLE", "DARKNESS", None, None, False),
            ("DRIVER", "DAYLIGHT", "PASSENGER", nam - 4, True),
            ("DRIVER", "DAYLIGHT", "PASSENGER", nam - 4, False),
            ("PASSENGER", "DARKNESS", "PICKUP", nam - 15, True),
            ("PASSENGER", "DARKNESS", "PICKUP", nam - 15, True),
            ("DRIVER", None, "PASSENGER", None, None),
            ("PEDESTRIAN", "DAYLIGHT", None, None, None),
            ("DRIVER", "DAYLIGHT", "BUS", None, None),
            ("DRIVER", "DUSK", "PASSENGER", None, None),
        ]
    )


def test_tra_loi_cau_hoi_khop_dap_so(bang_tra_loi: pd.DataFrame) -> None:
    """Tra du cac khoa, dung dap so va khong sua dau vao."""
    truoc = bang_tra_loi.copy(deep=True)
    mong_doi = {
        "ty_le_ksi_di_bo_ngay_pct": 50.0,
        "ty_le_ksi_di_bo_dem_pct": 100.0,
        "ty_le_ksi_xe_dap_ngay_pct": 100.0,
        "ty_le_ksi_xe_dap_dem_pct": 0.0,
        "ty_le_ksi_tren_o_to_ngay_pct": 50.0,
        "ty_le_ksi_tren_o_to_dem_pct": 100.0,
        "chenh_lech_di_bo_dem_ngay_diem_pct": 50.0,
        "ty_le_ksi_xe_duoi_5_nam_pct": 50.0,
        "ty_le_ksi_xe_15_nam_tro_len_pct": 100.0,
        "ty_so_xe_cu_so_voi_xe_moi": 2.0,
        "so_nguoi_loai_vi_anh_sang_khong_ro": 1,
        "so_nguoi_thieu_nam_xe": 2,
        "so_nguoi_thieu_muc_thuong": 4,
    }

    ket_qua = tra_loi_cau_hoi(bang_tra_loi)

    assert ket_qua == pytest.approx(mong_doi)
    assert tra_loi_cau_hoi(bang_tra_loi) == pytest.approx(mong_doi)
    pd.testing.assert_frame_equal(bang_tra_loi, truoc)
    json.dumps(ket_qua, allow_nan=False)


def test_tra_loi_cau_hoi_duoi_nguong(cau_hinh_mau: CauHinh) -> None:
    """Hai dong nhung chi mot nguoi biet muc thuong van duoi nguong."""
    bang = _tao_bang(
        [
            ("PEDESTRIAN", "DAYLIGHT", None, None, True),
            ("PEDESTRIAN", "DAYLIGHT", None, None, None),
        ]
    )
    ket_qua = tra_loi_cau_hoi(bang)

    cac_chi_so = [
        gia_tri for khoa, gia_tri in ket_qua.items() if not khoa.startswith("so_nguoi_")
    ]
    assert len(cac_chi_so) == 10
    assert all(gia_tri == "khong_du_du_lieu" for gia_tri in cac_chi_so)
    assert ket_qua["so_nguoi_thieu_muc_thuong"] == 1


def test_tra_loi_cau_hoi_thieu_nhom(
    cau_hinh_mau: CauHinh, bang_tra_loi: pd.DataFrame
) -> None:
    """Thieu xe dap va xe cu van giu duoc ket qua cua cac nhom con lai."""
    khong_phai_xe_dap = bang_tra_loi["loai_nguoi"].ne("BICYCLE")
    khong_phai_xe_cu = bang_tra_loi["nam_xe"].ne(cau_hinh_mau["nam"] - 15).fillna(True)
    bang = bang_tra_loi.loc[khong_phai_xe_dap & khong_phai_xe_cu]

    ket_qua = tra_loi_cau_hoi(bang)

    for khoa in [
        "ty_le_ksi_xe_dap_ngay_pct",
        "ty_le_ksi_xe_dap_dem_pct",
        "ty_le_ksi_xe_15_nam_tro_len_pct",
        "ty_so_xe_cu_so_voi_xe_moi",
    ]:
        assert ket_qua[khoa] == "khong_du_du_lieu"
    assert ket_qua["ty_le_ksi_di_bo_ngay_pct"] == pytest.approx(50.0)
    assert ket_qua["ty_le_ksi_xe_duoi_5_nam_pct"] == pytest.approx(50.0)


def test_tra_loi_cau_hoi_ty_le_xe_moi_bang_0(
    cau_hinh_mau: CauHinh, bang_tra_loi: pd.DataFrame
) -> None:
    """Ty le xe moi bang 0 thi ty so nhan khong_xac_dinh."""
    xe_moi = bang_tra_loi["nam_xe"].eq(cau_hinh_mau["nam"] - 4).fillna(False)
    bang_tra_loi.loc[xe_moi, "la_ksi"] = False

    ket_qua = tra_loi_cau_hoi(bang_tra_loi)

    assert ket_qua["ty_le_ksi_xe_duoi_5_nam_pct"] == pytest.approx(0.0)
    assert ket_qua["ty_le_ksi_xe_15_nam_tro_len_pct"] == pytest.approx(100.0)
    assert ket_qua["ty_so_xe_cu_so_voi_xe_moi"] == "khong_xac_dinh"


def test_tra_loi_cau_hoi_muc_thuong_toan_thieu(bang_tra_loi: pd.DataFrame) -> None:
    """Thieu toan bo muc thuong thi bao so thieu va khong tra NaN."""
    bang_tra_loi["la_ksi"] = pd.Series(pd.NA, index=bang_tra_loi.index, dtype="boolean")

    ket_qua = tra_loi_cau_hoi(bang_tra_loi)

    assert ket_qua["so_nguoi_thieu_muc_thuong"] == len(bang_tra_loi)
    assert all(
        gia_tri == "khong_du_du_lieu"
        for khoa, gia_tri in ket_qua.items()
        if not khoa.startswith("so_nguoi_")
    )
    json.dumps(ket_qua, allow_nan=False)


def test_tra_loi_cau_hoi_doi_xe_dung_moi_anh_sang(cau_hinh_mau: CauHinh) -> None:
    """So sanh doi xe van dung nguoi co anh sang khong ro hoac chang vang."""
    nam = cau_hinh_mau["nam"]
    bang = _tao_bang(
        [
            ("DRIVER", "DAYLIGHT", "PASSENGER", nam - 4, True),
            ("DRIVER", None, "PASSENGER", nam - 4, False),
            ("PASSENGER", "DUSK", "PICKUP", nam - 15, True),
            ("PASSENGER", "DAYLIGHT", "PICKUP", nam - 15, True),
        ]
    )

    ket_qua = tra_loi_cau_hoi(bang)

    assert ket_qua["ty_le_ksi_xe_duoi_5_nam_pct"] == pytest.approx(50.0)
    assert ket_qua["ty_le_ksi_xe_15_nam_tro_len_pct"] == pytest.approx(100.0)
    assert ket_qua["ty_so_xe_cu_so_voi_xe_moi"] == pytest.approx(2.0)
    assert ket_qua["ty_le_ksi_tren_o_to_ngay_pct"] == pytest.approx(100.0)
    assert ket_qua["so_nguoi_loai_vi_anh_sang_khong_ro"] == 1


def test_tra_loi_cau_hoi_bang_rong(bang_tra_loi: pd.DataFrame) -> None:
    """Bang rong phat sinh BangRongError."""
    with pytest.raises(BangRongError):
        tra_loi_cau_hoi(bang_tra_loi.iloc[:0])


@pytest.mark.parametrize(
    "cot_thieu",
    ["loai_nguoi", "anh_sang", "loai_xe", "nam_xe", "la_ksi"],
)
def test_tra_loi_cau_hoi_thieu_cot(bang_tra_loi: pd.DataFrame, cot_thieu: str) -> None:
    """Thieu cot dau vao phat sinh ThieuCotError kem ten cot."""
    with pytest.raises(ThieuCotError, match=cot_thieu):
        tra_loi_cau_hoi(bang_tra_loi.drop(columns=[cot_thieu]))


def test_tra_loi_cau_hoi_khop_so_tinh_tay() -> None:
    """Doi chieu pipeline tren CSV mau voi dap so tinh tay."""
    goc = Path(__file__).resolve().parents[1]
    thu_muc = goc / "tests" / "du_lieu_mau"
    dap_so = json.loads((thu_muc / "dap_so_tinh_tay.json").read_text(encoding="utf-8"))
    cau_hinh = CauHinh.tu_tep(goc / "cau_hinh.yaml")

    # Nap du ba bang bang cau hinh that.
    tho = {
        ten: nap_du_lieu(thu_muc / ten, cau_hinh)
        for ten in ["va_cham", "phuong_tien", "nguoi"]
    }
    cac_bo = {
        "va_cham": BoLamSachVaCham(cau_hinh),
        "phuong_tien": BoLamSachPhuongTien(
            cau_hinh, ma_xe_co_nguoi=set(tho["nguoi"]["vehicle_id"].dropna())
        ),
        "nguoi": BoLamSachNguoi(cau_hinh),
    }

    # Doi chieu so dong va bon thong ke cua tung bang.
    sach = {}
    bo_thong_ke = BoThongKeLamSach(cau_hinh)
    for ten, bo in cac_bo.items():
        sach[ten] = bo.lam_sach(tho[ten])
        assert len(tho[ten]) == dap_so["so_dong_tho"][ten]
        assert len(sach[ten]) == dap_so["so_dong_sach"][ten]
        assert (
            bo_thong_ke.thong_ke(tho[ten], sach[ten])
            == (dap_so["thong_ke_lam_sach"][ten])
        )

    # Ghep nguoi voi vu va xe.
    bo_ghep = BoGhepNguon(cau_hinh)
    nguoi_ghep = bo_ghep.ghep(sach["va_cham"], sach["phuong_tien"], sach["nguoi"])
    assert len(nguoi_ghep) == dap_so["so_dong_sau_ghep"]
    assert bo_ghep.so_dong_khong_khop == dap_so["so_dong_khong_khop"]

    # Doi chieu hai bang dem KSI.
    bo_phan_tich = BoPhanTich(cau_hinh)
    for muc, cot_nhom in [
        ("ksi_theo_nhom_anh_sang", ["nhom_nguoi", "nhom_anh_sang"]),
        ("ksi_theo_doi_xe", ["nhom_doi_xe"]),
    ]:
        cac_cot = cot_nhom + ["so_nguoi", "so_ksi"]
        thuc_te = bo_phan_tich.tong_hop(nguoi_ghep, cot_nhom)[cac_cot]
        mong_doi = pd.DataFrame(dap_so[muc]).astype(thuc_te.dtypes)
        pd.testing.assert_frame_equal(
            thuc_te.sort_values(cot_nhom, ignore_index=True),
            mong_doi.sort_values(cot_nhom, ignore_index=True),
        )

    assert bo_phan_tich.tra_loi_cau_hoi(nguoi_ghep) == dap_so["ket_qua"]
