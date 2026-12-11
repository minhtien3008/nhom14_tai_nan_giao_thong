"""Kiem thu cho mo-dun lam_sach."""

import pandas as pd
import pytest

from tai_nan_giao_thong import lam_sach, thong_ke_lam_sach
from tai_nan_giao_thong.cau_hinh import CauHinh
from tai_nan_giao_thong.lam_sach import BoGhepNguon, BoLamSachPhuongTien
from tai_nan_giao_thong.lop_co_so import (
    BangRongError,
    CotToanGiaTriThieuError,
    KhoaTrungError,
    ThieuCotError,
)


@pytest.fixture
def cau_hinh() -> CauHinh:
    return CauHinh.mac_dinh()


@pytest.fixture
def nguoi_tho() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "person_id": ["001", "002", "003"],
            "crash_record_id": ["vu1"] * 3,
            "vehicle_id": ["xe1", None, "xe_khong_co"],
            "person_type": [" driver ", "PASSENGER", "PASSENGER"],
            "injury_classification": [" fatal ", None, "NO INDICATION OF INJURY"],
            "age": ["0", "0", "20"],
            "sex": ["X", None, "F"],
            "city": [" chgo ", "CHICAGO", "UNKNOWN"],
            "zipcode": ["60601", None, None],
        },
        dtype="string",
    )


@pytest.fixture
def va_cham_tho() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "crash_record_id": ["v1", "v2"],
            "crash_date": ["2024-01-01T12:00:00"] * 2,
            "crash_hour": ["12"] * 2,
            "lighting_condition": ["DAYLIGHT"] * 2,
            "weather_condition": ["CLEAR"] * 2,
            "report_type": ["ON SCENE"] * 2,
            "posted_speed_limit": ["30"] * 2,
            "latitude": ["41.8"] * 2,
            "longitude": ["-87.7"] * 2,
        },
        dtype="string",
    )


@pytest.fixture
def phuong_tien_tho() -> pd.DataFrame:
    """Hai dong cung xe, mot xe co nam sai va hang UNKNOWN."""
    return pd.DataFrame(
        {
            "crash_unit_id": ["001", "002", "003"],
            "crash_record_id": ["vu1", "vu1", "vu2"],
            "unit_no": ["1", "1", "1"],
            "vehicle_id": ["xe1", "xe1", "xe2"],
            "unit_type": ["DRIVER"] * 3,
            "vehicle_type": [" passenger ", " passenger ", "PASSENGER"],
            "vehicle_year": ["2020", "2020", "9999"],
            "make": [" toyota ", "TOYOTA", "UNKNOWN"],
        },
        dtype="string",
    )


@pytest.fixture
def ba_bang_sach(nguoi_tho) -> tuple[pd.DataFrame, ...]:
    vu = pd.DataFrame(
        {
            "crash_record_id": ["vu1"],
            "crash_date": [pd.Timestamp("2024-01-01")],
            "crash_hour": [12],
            "lighting_condition": ["DAYLIGHT"],
            "weather_condition": ["CLEAR"],
            "report_type": ["ON SCENE"],
        }
    )
    xe = pd.DataFrame(
        {
            "vehicle_id": ["xe1", None],
            "unit_type": ["DRIVER", "PEDESTRIAN"],
            "vehicle_type": ["PASSENGER", "BICYCLE"],
            "vehicle_year": [2020, 2021],
        }
    )
    return vu, xe, lam_sach(nguoi_tho)


@pytest.mark.parametrize("ten_bang", ["nguoi", "va_cham", "phuong_tien"])
def test_lam_sach_khong_sua_dau_vao_va_goi_hai_lan_bang_nhau(request, ten_bang):
    tho = request.getfixturevalue(f"{ten_bang}_tho")
    tho_goc = tho.copy(deep=True)
    sach = lam_sach(tho)
    sach_goc = sach.copy(deep=True)

    pd.testing.assert_frame_equal(tho, tho_goc)
    pd.testing.assert_frame_equal(lam_sach(tho), sach_goc)
    pd.testing.assert_frame_equal(tho, tho_goc)
    pd.testing.assert_frame_equal(lam_sach(sach), sach_goc)
    pd.testing.assert_frame_equal(sach, sach_goc)

    if ten_bang == "nguoi":
        assert sach["la_ksi"].tolist() == [True, pd.NA, False]
        assert sach["city"].tolist() == ["CHICAGO", "CHICAGO", pd.NA]
        assert sach["age"].tolist() == [pd.NA, 0, 20]
    elif ten_bang == "va_cham":
        assert sach["crash_date"].tolist() == [pd.Timestamp("2024-01-01T12:00:00")] * 2
        assert str(sach["crash_hour"].dtype) == "Int8"
    else:
        assert sach["crash_unit_id"].tolist() == ["001", "003"]
        assert sach["vehicle_year"].tolist() == [2020, pd.NA]
        assert sach["vehicle_type"].tolist() == ["PASSENGER", "PASSENGER"]
        assert sach["make"].tolist() == ["TOYOTA", pd.NA]
        # Hai o vehicle_type va mot o make doi nhan tren bang tho, ke ca dong bi bo.
        assert thong_ke_lam_sach(tho, sach)["danh_muc_chuan_hoa"] == 3


def test_lam_sach_bang_rong():
    with pytest.raises(BangRongError):
        lam_sach(pd.DataFrame())


def test_lam_sach_thieu_cot_bat_buoc(nguoi_tho):
    with pytest.raises(ThieuCotError, match="crash_record_id"):
        lam_sach(nguoi_tho.drop(columns="crash_record_id"))


def test_lam_sach_cot_toan_gia_tri_thieu(va_cham_tho):
    va_cham_tho["crash_date"] = pd.NA
    with pytest.raises(CotToanGiaTriThieuError, match="crash_date"):
        lam_sach(va_cham_tho)


@pytest.mark.parametrize(
    "ten_bang",
    [
        # Thieu 1 report_type rong, toc do 0 va anh sang UNKNOWN.
        # Toc do co gia tri 2 va ca hai toa do (0, 0) deu sai.
        # Khong co dong trung hay nhan duoc doi.
        "va_cham",
        # 40 o rong: 9 vehicle_id, 1 unit_type, 9 vehicle_type, 12 vehicle_year,
        # 9 make. Them 1 vehicle_type UNKNOWN/NA va 2 make UNKNOWN la 43 o thieu.
        # Nam 9999 sai. Bo dong 1828197, giu 1828198 (xe 1741429). Khong doi nhan.
        "phuong_tien",
        # 31 o rong: 8 vehicle_id, 1 injury_classification, 8 age, 7 city,
        # 7 zipcode. Them 2 sex X la 33 o thieu. Tuoi 0 cua lai xe O1758318 sai.
        # Chi doi CHGO cua O1809169 thanh CHICAGO. Giu moi nguoi rieng biet.
        "nguoi",
    ],
)
def test_thong_ke_lam_sach_khop_so_tinh_tay_tren_csv(
    ten_bang,
    ba_bang_mau_tho,
    dap_so_tinh_tay,
):
    truoc = ba_bang_mau_tho[ten_bang]
    dap_so = dap_so_tinh_tay["thong_ke_lam_sach"][ten_bang]
    truoc_goc = truoc.copy(deep=True)

    sau = lam_sach(truoc)
    sau_goc = sau.copy(deep=True)
    ket_qua = thong_ke_lam_sach(truoc, sau)

    assert len(truoc) == dap_so_tinh_tay["so_dong_tho"][ten_bang]
    assert len(sau) == dap_so_tinh_tay["so_dong_sach"][ten_bang]
    assert ket_qua == dap_so
    assert all(type(so_dem) is int for so_dem in ket_qua.values())
    pd.testing.assert_frame_equal(truoc, truoc_goc)
    pd.testing.assert_frame_equal(sau, sau_goc)
    assert thong_ke_lam_sach(truoc, sau) == dap_so
    pd.testing.assert_frame_equal(truoc, truoc_goc)
    pd.testing.assert_frame_equal(sau, sau_goc)

    if ten_bang == "va_cham":
        assert sau["posted_speed_limit"].isna().sum() == 2
        assert sau[["latitude", "longitude"]].isna().all(axis=1).sum() == 1
    elif ten_bang == "phuong_tien":
        xe = sau.set_index("crash_unit_id")
        assert "1828197" not in xe.index
        assert xe.loc["1828198", "vehicle_id"] == "1741429"
        assert pd.isna(xe.loc["1799081", "vehicle_year"])
    else:
        nguoi = sau.set_index("person_id")
        assert nguoi.loc["O1809169", "city"] == "CHICAGO"
        assert pd.isna(nguoi.loc["O1758318", "age"])
        assert nguoi.loc["P413098", "age"] == 0
        assert pd.isna(nguoi.loc["P423079", "la_ksi"])


def test_thong_ke_lam_sach_thieu_cot(nguoi_tho):
    sach = lam_sach(nguoi_tho)
    with pytest.raises(ThieuCotError, match="age"):
        thong_ke_lam_sach(nguoi_tho.drop(columns="age"), sach)


@pytest.mark.parametrize(
    "ma_xe_co_nguoi, ma_dong_giu, duoc_giu",
    [
        ("xe_a", "001", [True, False]),
        ("xe_b", "002", [False, True]),
    ],
)
def test_lam_sach_xe_trung_khoa_giu_dong_co_nguoi(
    cau_hinh,
    phuong_tien_tho,
    nguoi_tho,
    ma_xe_co_nguoi,
    ma_dong_giu,
    duoc_giu,
):
    xe = phuong_tien_tho.iloc[:2].copy()
    xe["vehicle_id"] = pd.array(["xe_a", "xe_b"], dtype="string")
    xe["make"] = "TOYOTA"
    nguoi = nguoi_tho.iloc[:1].copy()
    nguoi["vehicle_id"] = ma_xe_co_nguoi
    bo_xe = BoLamSachPhuongTien(cau_hinh, ma_xe_co_nguoi=set(nguoi["vehicle_id"]))

    sach = bo_xe.lam_sach(xe)

    assert sach["vehicle_id"].tolist() == [ma_xe_co_nguoi]
    assert sach["crash_unit_id"].tolist() == [ma_dong_giu]
    doi_chieu = bo_xe.nhom_trung
    assert doi_chieu["crash_unit_id"].tolist() == ["001", "002"]
    assert doi_chieu["duoc_giu"].tolist() == duoc_giu


@pytest.mark.parametrize(
    "so_xe, nam_xe_nguon, ma_xe_cua_nguoi, nam_xe_ghep",
    [
        (2, [2020, 2020], ["xe_a", "xe_b", "xe_a"], [2020, 2020, 2020]),
        (3, [2020, 2021, 2022], ["xe_c", "xe_a", "xe_b"], [2022, 2020, 2021]),
    ],
    ids=["hai-xe-ba-nguoi", "ba-xe-ba-nguoi"],
)
def test_lam_sach_xe_trung_giu_moi_ma_duoc_tham_chieu_khi_ghep(
    cau_hinh,
    phuong_tien_tho,
    nguoi_tho,
    va_cham_tho,
    so_xe,
    nam_xe_nguon,
    ma_xe_cua_nguoi,
    nam_xe_ghep,
):
    # Ca hai xe co thuoc tinh giong nhau van giu hai ma ghep rieng.
    xe = phuong_tien_tho.iloc[[0] * so_xe].reset_index(drop=True)
    ma_xe = ["xe_a", "xe_b", "xe_c"][:so_xe]
    xe["vehicle_id"] = pd.array(ma_xe, dtype="string")
    xe["crash_unit_id"] = pd.array(["001", "002", "003"][:so_xe], dtype="string")
    xe["vehicle_year"] = pd.array(nam_xe_nguon, dtype="string")
    nguoi = nguoi_tho.copy()
    nguoi["vehicle_id"] = pd.array(ma_xe_cua_nguoi, dtype="string")
    va_cham = va_cham_tho.iloc[:1].copy()
    va_cham["crash_record_id"] = "vu1"
    bo_xe = BoLamSachPhuongTien(cau_hinh, ma_xe_co_nguoi=set(nguoi["vehicle_id"]))
    bo_ghep = BoGhepNguon(cau_hinh)

    sach = bo_xe.lam_sach(xe)
    ket_qua = bo_ghep.ghep(lam_sach(va_cham), sach, lam_sach(nguoi))

    assert sach["vehicle_id"].tolist() == ma_xe
    assert sach["vehicle_id"].is_unique
    doi_chieu = bo_xe.nhom_trung
    assert doi_chieu["duoc_giu"].tolist() == [True] * so_xe
    assert doi_chieu["ly_do_xu_ly"].tolist() == ["giu_nhom_can_doi_chieu"] * so_xe
    assert ket_qua.shape == (len(nguoi), 17)
    assert ket_qua["ma_nguoi"].tolist() == nguoi["person_id"].tolist()
    assert ket_qua["ma_xe"].tolist() == ma_xe_cua_nguoi
    assert ket_qua["nam_xe"].tolist() == nam_xe_ghep
    assert ket_qua["loai_xe"].tolist() == ["PASSENGER"] * len(nguoi)
    assert bo_ghep.bang_khong_khop.empty


def test_ghep_kieu_va_thu_tu_17_cot(cau_hinh, ba_bang_sach):
    bo_ghep = BoGhepNguon(cau_hinh)
    ket_qua = bo_ghep.ghep(*ba_bang_sach)
    assert ket_qua.columns.tolist() == [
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
    assert [str(kieu) for kieu in ket_qua.dtypes] == [
        "string",
        "string",
        "string",
        "category",
        "category",
        "boolean",
        "Int64",
        "category",
        "string",
        "datetime64[ns]",
        "Int8",
        "category",
        "category",
        "category",
        "category",
        "category",
        "Int64",
    ]
    assert ket_qua["ma_nguoi"].tolist() == ["001", "002", "003"]
    assert ket_qua["nam_xe"].tolist() == [2020, pd.NA, pd.NA]
    assert ket_qua["la_ksi"].tolist() == [True, pd.NA, False]
    assert bo_ghep.so_dong_khong_khop == {"khong_co_ma_xe": 1, "khong_tim_thay_xe": 1}


@pytest.mark.parametrize(
    "chi_so_bang, cot_khoa, cot_khac, gia_tri_moi",
    [
        (0, "crash_record_id", "crash_hour", 13),
        (1, "vehicle_id", "vehicle_year", 2022),
    ],
    ids=["khoa-vu", "khoa-xe"],
)
def test_ghep_khoa_trung(cau_hinh, ba_bang_sach, chi_so_bang, cot_khoa, cot_khac, gia_tri_moi):
    """Khoa trung ben phai phai bao loi thay vi nhan dong nguoi."""
    cac_bang = list(ba_bang_sach)
    bang = cac_bang[chi_so_bang]
    dong_trung = bang.iloc[[0]].copy()
    dong_trung[cot_khac] = gia_tri_moi
    cac_bang[chi_so_bang] = pd.concat([bang, dong_trung], ignore_index=True)

    with pytest.raises(KhoaTrungError, match=cot_khoa):
        BoGhepNguon(cau_hinh).ghep(*cac_bang)


def test_ghep_khop_so_tinh_tay_tren_csv(cau_hinh, ba_bang_mau_tho, dap_so_tinh_tay):
    """Ghep 3 bang mau CSV phai khop so dong, so khong khop va thu tu nguoi tinh tay."""
    nguoi_tho = ba_bang_mau_tho["nguoi"]
    bo_xe = BoLamSachPhuongTien(cau_hinh, ma_xe_co_nguoi=set(nguoi_tho["vehicle_id"].dropna()))
    vu = lam_sach(ba_bang_mau_tho["va_cham"])
    xe = bo_xe.lam_sach(ba_bang_mau_tho["phuong_tien"])
    nguoi = lam_sach(nguoi_tho)
    bo_ghep = BoGhepNguon(cau_hinh)

    ket_qua = bo_ghep.ghep(vu, xe, nguoi)

    assert len(ket_qua) == dap_so_tinh_tay["so_dong_sau_ghep"]
    assert bo_ghep.so_dong_khong_khop == dap_so_tinh_tay["so_dong_khong_khop"]
    assert ket_qua["ma_nguoi"].is_unique
    assert ket_qua["ma_nguoi"].tolist() == nguoi["person_id"].tolist()


def test_lam_sach_giu_hanh_khach_giong_nhau(nguoi_tho):
    """Hai hanh khach chi khac person_id la hai nguoi that, khong duoc coi la trung."""
    nguoi = nguoi_tho.iloc[[2, 2]].reset_index(drop=True)
    nguoi["person_id"] = pd.array(["003", "004"], dtype="string")
    nguoi["zipcode"] = "60601"

    sach = lam_sach(nguoi)

    assert nguoi["person_type"].tolist() == ["PASSENGER", "PASSENGER"]
    assert sach["person_id"].tolist() == ["003", "004"]
    assert sach["person_type"].tolist() == ["PASSENGER", "PASSENGER"]
    assert thong_ke_lam_sach(nguoi, sach)["ban_ghi_trung"] == 0


def test_ghep_giu_nguoi_khong_khop_va_cham(cau_hinh, ba_bang_sach, nguoi_tho):
    """Nguoi tro toi vu khong ton tai van duoc giu, anh sang NA va bi ghi la khong khop."""
    vu, xe, _ = ba_bang_sach
    nguoi = nguoi_tho.iloc[[0, 0]].reset_index(drop=True)
    nguoi["person_id"] = pd.array(["001", "004"], dtype="string")
    nguoi.loc[1, "crash_record_id"] = "vu_khong_ton_tai"
    nguoi_sach = lam_sach(nguoi)
    bo_ghep = BoGhepNguon(cau_hinh)

    ket_qua = bo_ghep.ghep(vu, xe, nguoi_sach)

    assert len(ket_qua) == len(nguoi_sach)
    assert bo_ghep.so_dong_khong_khop == {"khong_khop_va_cham": 1}
    assert ket_qua.loc[0, "anh_sang"] == "DAYLIGHT"
    assert pd.isna(ket_qua.loc[1, "anh_sang"])
    assert ket_qua["ma_nguoi"].tolist() == ["001", "004"]
