"""Kiem thu cho mo-dun lam_sach."""

from pathlib import Path

import pandas as pd
import pytest
import yaml

import tai_nan_giao_thong.cau_hinh as mo_dun_cau_hinh
from tai_nan_giao_thong import lam_sach, thong_ke_lam_sach
from tai_nan_giao_thong.cau_hinh import CauHinh
from tai_nan_giao_thong.lam_sach import (
    BoGhepNguon,
    BoLamSachNguoi,
    BoLamSachPhuongTien,
    BoLamSachVaCham,
    BoThongKeLamSach,
)
from tai_nan_giao_thong.lop_co_so import (
    BangRongError,
    CotToanGiaTriThieuError,
    KhoaTrungError,
    LoiCauHinh,
    LoiDoAn,
    ThieuCotError,
)


@pytest.fixture
def du_lieu_cau_hinh() -> dict:
    """Cau hinh cho cac khoa da de xuat, khong phu thuoc tep ban giao ca nhan."""
    tep = Path(__file__).resolve().parents[1] / "cau_hinh.yaml"
    du_lieu = yaml.safe_load(tep.read_text(encoding="utf-8"))
    quy_tac = du_lieu["lam_sach"]
    quy_tac.update({
        "cot_danh_muc": {
            "va_cham": ["lighting_condition", "weather_condition", "report_type"],
            "phuong_tien": ["unit_type", "vehicle_type", "make"],
            "nguoi": ["person_type", "injury_classification", "sex", "city"],
        },
        "tuoi_0_khong_hop_le_voi": ["DRIVER"],
        "muc_thuong_hop_le": [
            "NO INDICATION OF INJURY", "NONINCAPACITATING INJURY",
            "REPORTED, NOT EVIDENT", "INCAPACITATING INJURY", "FATAL",
        ],
        "cot_ghep": {
            "nguoi": [
                "person_id", "crash_record_id", "vehicle_id", "person_type",
                "injury_classification", "la_ksi", "age", "sex", "city",
            ],
            "va_cham": [
                "crash_record_id", "crash_date", "crash_hour",
                "lighting_condition", "weather_condition", "report_type",
            ],
            "phuong_tien": ["vehicle_id", "unit_type", "vehicle_type", "vehicle_year"],
        },
        "kieu_cot_dau_ra": {
            "person_id": "string", "crash_record_id": "string",
            "vehicle_id": "string", "person_type": "category",
            "injury_classification": "category", "la_ksi": "boolean",
            "age": "Int64", "sex": "category", "city": "string",
            "crash_date": "datetime64[ns]", "crash_hour": "Int8",
            "lighting_condition": "category", "weather_condition": "category",
            "report_type": "category", "unit_type": "category",
            "vehicle_type": "category", "vehicle_year": "Int64",
        },
    })
    quy_tac["mien_hop_le"].update(gio_min=0, gio_max=23)
    return du_lieu


@pytest.fixture
def nguoi_tho() -> pd.DataFrame:
    return pd.DataFrame({
        "person_id": ["001", "002", "003"],
        "crash_record_id": ["vu1"] * 3,
        "vehicle_id": ["xe1", None, "xe_khong_co"],
        "person_type": [" driver ", "PASSENGER", "PASSENGER"],
        "injury_classification": [" fatal ", None, "NO INDICATION OF INJURY"],
        "age": ["0", "0", "20"],
        "sex": ["X", None, "F"],
        "city": [" chgo ", "CHICAGO", "UNKNOWN"],
        "zipcode": ["60601", None, None],
    }, dtype="string")


@pytest.fixture
def va_cham_tho() -> pd.DataFrame:
    """Hai vu hop le de thu cac loi toc do, toa do va index."""
    return pd.DataFrame({
        "crash_record_id": ["v1", "v2"],
        "crash_date": ["2024-01-01T12:00:00"] * 2,
        "crash_hour": ["12"] * 2,
        "lighting_condition": ["DAYLIGHT"] * 2,
        "weather_condition": ["CLEAR"] * 2,
        "report_type": ["ON SCENE"] * 2,
        "posted_speed_limit": ["30"] * 2,
        "latitude": ["41.8"] * 2,
        "longitude": ["-87.7"] * 2,
    }, dtype="string")


@pytest.fixture
def ba_bang_sach(du_lieu_cau_hinh, nguoi_tho) -> tuple[pd.DataFrame, ...]:
    nguoi = BoLamSachNguoi(CauHinh(du_lieu_cau_hinh)).lam_sach(nguoi_tho)
    vu = pd.DataFrame({
        "crash_record_id": ["vu1"], "crash_date": [pd.Timestamp("2024-01-01")],
        "crash_hour": [12], "lighting_condition": ["DAYLIGHT"],
        "weather_condition": ["CLEAR"], "report_type": ["ON SCENE"],
    })
    xe = pd.DataFrame({
        "vehicle_id": ["xe1", None], "unit_type": ["DRIVER", "PEDESTRIAN"],
        "vehicle_type": ["PASSENGER", "BICYCLE"], "vehicle_year": [2020, 2021],
    })
    return vu, xe, nguoi


@pytest.mark.parametrize("loai_khong_nhan", [["DRIVER"], ["PASSENGER"]])
def test_lam_sach_tuoi_0_theo_cau_hinh(du_lieu_cau_hinh, nguoi_tho, loai_khong_nhan):
    du_lieu_cau_hinh["lam_sach"]["tuoi_0_khong_hop_le_voi"] = loai_khong_nhan
    goc = nguoi_tho.copy(deep=True)
    sach = BoLamSachNguoi(CauHinh(du_lieu_cau_hinh)).lam_sach(nguoi_tho)
    assert pd.isna(sach.loc[0, "age"]) == ("DRIVER" in loai_khong_nhan)
    assert pd.isna(sach.loc[1, "age"]) == ("PASSENGER" in loai_khong_nhan)
    assert sach.loc[2, "age"] == 20
    assert sach.loc[0, "city"] == "CHICAGO"
    assert pd.isna(sach.loc[2, "city"])
    assert sach["la_ksi"].tolist() == [True, pd.NA, False]
    assert str(sach["age"].dtype) == "Int64"
    pd.testing.assert_frame_equal(nguoi_tho, goc)


def test_lam_sach_tuoi_khong_nguyen_thanh_na(du_lieu_cau_hinh, nguoi_tho):
    nguoi_tho["age"] = ["18.5", "abc", "20"]
    sach = BoLamSachNguoi(CauHinh(du_lieu_cau_hinh)).lam_sach(nguoi_tho)
    assert sach["age"].isna().tolist() == [True, True, False]


def test_lam_sach_nhan_muc_thuong_moi_can_duyet(du_lieu_cau_hinh, nguoi_tho):
    nguoi_tho.loc[0, "injury_classification"] = "NHAN_MOI"
    with pytest.raises(LoiDoAn, match="NHAN_MOI"):
        BoLamSachNguoi(CauHinh(du_lieu_cau_hinh)).lam_sach(nguoi_tho)

    du_lieu_cau_hinh["lam_sach"]["muc_thuong_hop_le"].append("NHAN_MOI")
    du_lieu_cau_hinh["phan_tich"]["muc_thuong_ksi"].append("NHAN_MOI")
    sach = BoLamSachNguoi(CauHinh(du_lieu_cau_hinh)).lam_sach(nguoi_tho)
    assert sach.loc[0, "la_ksi"]


def test_lam_sach_giu_hanh_khach_giong_nhau(du_lieu_cau_hinh, nguoi_tho):
    """Hai hanh khach chi khac person_id van la hai nguoi rieng biet."""
    nguoi = nguoi_tho.iloc[[2, 2]].reset_index(drop=True)
    nguoi["person_id"] = pd.Series(["004", "005"], dtype="string")

    sach = BoLamSachNguoi(CauHinh(du_lieu_cau_hinh)).lam_sach(nguoi)

    assert len(sach) == 2
    assert sach["person_id"].tolist() == ["004", "005"]
    assert sach["person_type"].tolist() == ["PASSENGER", "PASSENGER"]


def test_ghep_kieu_va_thu_tu_17_cot(du_lieu_cau_hinh, ba_bang_sach):
    bo_ghep = BoGhepNguon(CauHinh(du_lieu_cau_hinh))
    goc = [bang.copy(deep=True) for bang in ba_bang_sach]
    ket_qua = bo_ghep.ghep(*ba_bang_sach)
    assert ket_qua.columns.tolist() == [
        "ma_nguoi", "ma_vu", "ma_xe", "loai_nguoi", "muc_thuong", "la_ksi",
        "tuoi", "gioi_tinh", "thanh_pho", "thoi_diem", "gio", "anh_sang",
        "thoi_tiet", "loai_bao_cao", "loai_don_vi", "loai_xe", "nam_xe",
    ]
    assert [str(kieu) for kieu in ket_qua.dtypes] == [
        "string", "string", "string", "category", "category", "boolean",
        "Int64", "category", "string", "datetime64[ns]", "Int8", "category",
        "category", "category", "category", "category", "Int64",
    ]
    assert len(ket_qua) == 3
    assert ket_qua["ma_nguoi"].tolist() == ["001", "002", "003"]
    assert ket_qua["nam_xe"].isna().tolist() == [False, True, True]
    assert ket_qua["la_ksi"].isna().tolist() == [False, True, False]
    assert bo_ghep.so_dong_khong_khop == {"khong_co_ma_xe": 1, "khong_tim_thay_xe": 1}
    pd.testing.assert_frame_equal(ket_qua, bo_ghep.ghep(*ba_bang_sach))
    for bang, ban_goc in zip(ba_bang_sach, goc):
        pd.testing.assert_frame_equal(bang, ban_goc)


@pytest.mark.parametrize("chi_so_bang, cot_khoa, cot_khac, gia_tri_moi", [
    (0, "crash_record_id", "crash_hour", 13),
    (1, "vehicle_id", "vehicle_year", 2022),
])
def test_ghep_khoa_trung(
    du_lieu_cau_hinh, ba_bang_sach, chi_so_bang, cot_khoa, cot_khac, gia_tri_moi,
):
    """Khoa trung ben phai phai bao loi thay vi nhan dong nguoi."""
    cac_bang = list(ba_bang_sach)
    bang = cac_bang[chi_so_bang]
    dong_trung = bang.iloc[[0]].copy()
    dong_trung[cot_khac] = gia_tri_moi
    cac_bang[chi_so_bang] = pd.concat([bang, dong_trung], ignore_index=True)

    with pytest.raises(KhoaTrungError, match=cot_khoa):
        BoGhepNguon(CauHinh(du_lieu_cau_hinh)).ghep(*cac_bang)


def test_ghep_doc_cot_va_kieu_tu_cau_hinh(du_lieu_cau_hinh, ba_bang_sach):
    quy_tac = du_lieu_cau_hinh["lam_sach"]
    quy_tac["cot_ghep"]["nguoi"].append("zipcode")
    quy_tac["kieu_cot_dau_ra"] = {
        "zipcode": "string", **quy_tac["kieu_cot_dau_ra"],
    }
    quy_tac["kieu_cot_dau_ra"]["person_type"] = "string"
    quy_tac["doi_ten_cot"]["zipcode"] = "ma_buu_chinh"
    bo_ghep = BoGhepNguon(CauHinh(du_lieu_cau_hinh))
    ket_qua = bo_ghep.ghep(*ba_bang_sach)
    assert ket_qua.columns[0] == "ma_buu_chinh"
    assert ket_qua.loc[0, "ma_buu_chinh"] == "60601"
    assert str(ket_qua["loai_nguoi"].dtype) == "string"

    quy_tac["cot_ghep"]["nguoi"].append("cot_khong_co")
    with pytest.raises(ThieuCotError, match="cot_khong_co"):
        bo_ghep.ghep(*ba_bang_sach)


def test_gio_lam_sach_va_thong_ke_cung_doc_cau_hinh(du_lieu_cau_hinh):
    du_lieu_cau_hinh["lam_sach"]["mien_hop_le"].update(gio_min=8, gio_max=20)
    cau_hinh = CauHinh(du_lieu_cau_hinh)
    tho = pd.DataFrame({
        "crash_record_id": ["v1", "v2", "v3", "v4"],
        "crash_date": ["2024-01-01T12:00:00"] * 4,
        "crash_hour": ["7", "8", "20", "20.5"],
        "lighting_condition": ["DAYLIGHT"] * 4,
        "weather_condition": ["CLEAR"] * 4, "report_type": ["ON SCENE"] * 4,
        "posted_speed_limit": ["30"] * 4,
        "latitude": ["41.8"] * 4, "longitude": ["-87.7"] * 4,
    }, dtype="string")
    sach = BoLamSachVaCham(cau_hinh).lam_sach(tho)
    assert sach["crash_hour"].isna().tolist() == [True, False, False, True]
    assert BoThongKeLamSach(cau_hinh).thong_ke(tho, sach)["kieu_sai"] == 2


def test_lam_sach_toc_do_am_index_trung(du_lieu_cau_hinh, va_cham_tho):
    """Khong de gia tri hop le lan sang dong am khi hai dong cung index."""
    va_cham_tho["posted_speed_limit"] = ["-5", "30"]
    va_cham_tho.index = [0, 0]
    goc = va_cham_tho.copy(deep=True)
    cau_hinh = CauHinh(du_lieu_cau_hinh)
    sach = BoLamSachVaCham(cau_hinh).lam_sach(va_cham_tho)
    assert pd.isna(sach.iloc[0]["posted_speed_limit"])
    assert sach.iloc[1]["posted_speed_limit"] == 30
    assert BoThongKeLamSach(cau_hinh).thong_ke(va_cham_tho, sach)["kieu_sai"] == 1
    pd.testing.assert_frame_equal(va_cham_tho, goc)


@pytest.mark.parametrize("cot_sai", ["latitude", "longitude"])
def test_lam_sach_toa_do_sai_xoa_ca_cap(du_lieu_cau_hinh, va_cham_tho, cot_sai):
    """Mot chieu ngoai khung Chicago thi ca hai toa do cua vu deu thanh NA."""
    va_cham_tho.loc[0, cot_sai] = "0"
    sach = BoLamSachVaCham(CauHinh(du_lieu_cau_hinh)).lam_sach(va_cham_tho)
    assert sach.loc[0, ["latitude", "longitude"]].isna().all()
    assert sach.loc[1, "latitude"] == 41.8
    assert sach.loc[1, "longitude"] == -87.7


def test_lam_sach_thieu_cot_khac_voi_cot_toan_na(du_lieu_cau_hinh, nguoi_tho):
    """Cot age phai ton tai nhung duoc phep toan NA."""
    bo = BoLamSachNguoi(CauHinh(du_lieu_cau_hinh))
    with pytest.raises(ThieuCotError, match="age"):
        bo.lam_sach(nguoi_tho.drop(columns="age"))
    nguoi_tho["age"] = pd.Series(pd.NA, index=nguoi_tho.index, dtype="string")
    assert bo.lam_sach(nguoi_tho)["age"].isna().all()


def test_thong_ke_lam_sach_khop_so_tinh_tay(du_lieu_cau_hinh, nguoi_tho):
    """Bon thong ke tren ba nguoi: dem ca o thieu, gac va nhan duoc doi."""
    cau_hinh = CauHinh(du_lieu_cau_hinh)
    sach = BoLamSachNguoi(cau_hinh).lam_sach(nguoi_tho)
    assert BoThongKeLamSach(cau_hinh).thong_ke(nguoi_tho, sach) == {
        "gia_tri_thieu": 7, "ban_ghi_trung": 0,
        "kieu_sai": 1, "danh_muc_chuan_hoa": 3,
    }


@pytest.fixture
def tep_cau_hinh_mac_dinh(tmp_path, monkeypatch, du_lieu_cau_hinh):
    """Doc YAML that voi du cac khoa dang cho tich hop vao cau hinh chung."""
    tep = tmp_path / "cau_hinh.yaml"
    tep.write_text(yaml.safe_dump(du_lieu_cau_hinh), encoding="utf-8")
    monkeypatch.setattr(mo_dun_cau_hinh, "DUONG_DAN_MAC_DINH", tep)
    monkeypatch.chdir(tmp_path)
    return tep


@pytest.fixture
def phuong_tien_tho():
    """Hai dong cung xe khac ma dong, mot xe co nam sai va hang UNKNOWN."""
    return pd.DataFrame({
        "crash_unit_id": ["001", "002", "003"],
        "crash_record_id": ["vu1", "vu1", "vu2"],
        "unit_no": ["1", "1", "1"],
        "vehicle_id": ["xe1", "xe1", "xe2"],
        "unit_type": ["DRIVER"] * 3,
        "vehicle_type": [" passenger ", " passenger ", "PASSENGER"],
        "vehicle_year": ["2020", "2020", "9999"],
        "make": [" toyota ", "TOYOTA", "UNKNOWN"],
    }, dtype="string")


@pytest.mark.parametrize("ma_xe_co_nguoi, ma_dong_giu", [
    ("xe_a", "001"),
    ("xe_b", "002"),
])
def test_lam_sach_xe_trung_khoa_giu_dong_co_nguoi(
    du_lieu_cau_hinh, phuong_tien_tho, nguoi_tho, ma_xe_co_nguoi, ma_dong_giu,
):
    """Cung khoa vu/don vi nhung khac vehicle_id: uu tien xe co nguoi."""
    xe = phuong_tien_tho.iloc[:2].copy()
    xe["vehicle_id"] = pd.Series(["xe_a", "xe_b"], dtype="string")
    nguoi = nguoi_tho.iloc[:1].copy()
    nguoi["vehicle_id"] = ma_xe_co_nguoi
    bo = BoLamSachPhuongTien(
        CauHinh(du_lieu_cau_hinh), ma_xe_co_nguoi=set(nguoi["vehicle_id"]),
    )

    sach = bo.lam_sach(xe)

    assert len(sach) == 1
    assert sach["vehicle_id"].tolist() == [ma_xe_co_nguoi]
    assert sach["crash_unit_id"].tolist() == [ma_dong_giu]
    assert bo.nhom_trung["duoc_giu"].tolist() == [
        ma_dong_giu == "001", ma_dong_giu == "002",
    ]


@pytest.mark.parametrize("so_xe", [2, 3])
def test_lam_sach_xe_trung_giu_moi_ma_duoc_tham_chieu_khi_ghep(
    du_lieu_cau_hinh, phuong_tien_tho, nguoi_tho, ba_bang_sach, so_xe,
):
    """Cac xe giong thuoc tinh van la cac khoa lien ket rieng."""
    cau_hinh = CauHinh(du_lieu_cau_hinh)
    xe = phuong_tien_tho.iloc[[0] * so_xe].reset_index(drop=True)
    ma_xe = [f"xe_{i}" for i in range(so_xe)]
    xe["crash_unit_id"] = pd.array([f"00{i + 1}" for i in range(so_xe)], dtype="string")
    xe["vehicle_id"] = pd.array(ma_xe, dtype="string")
    nguoi = nguoi_tho.copy()
    # Hai nguoi co the cung tham chieu mot xe; khong duoc nhan dong khi ghep.
    ma_xe_cua_nguoi = [*ma_xe, ma_xe[0]][:len(nguoi)]
    nguoi["vehicle_id"] = pd.array(ma_xe_cua_nguoi, dtype="string")
    bo_xe = BoLamSachPhuongTien(cau_hinh, ma_xe_co_nguoi=set(ma_xe_cua_nguoi))
    bo_ghep = BoGhepNguon(cau_hinh)
    va_cham, _, _ = ba_bang_sach

    sach = bo_xe.lam_sach(xe)
    nguoi_sach = BoLamSachNguoi(cau_hinh).lam_sach(nguoi)
    ket_qua = bo_ghep.ghep(va_cham, sach, nguoi_sach)

    assert sach["vehicle_id"].tolist() == ma_xe
    assert sach["vehicle_id"].is_unique
    assert bo_xe.nhom_trung["duoc_giu"].tolist() == [True] * so_xe
    assert bo_xe.nhom_trung["ly_do_xu_ly"].tolist() == ["giu_nhom_can_doi_chieu"] * so_xe
    assert ket_qua.shape == (len(nguoi), 17)
    assert ket_qua["ma_nguoi"].tolist() == nguoi["person_id"].tolist()
    assert ket_qua["ma_xe"].tolist() == ma_xe_cua_nguoi
    assert ket_qua["nam_xe"].tolist() == [2020] * len(nguoi)
    assert bo_ghep.bang_khong_khop.empty


def test_lam_sach_xe_trung_phan_biet_dong_khi_chi_so_lap(
    du_lieu_cau_hinh, phuong_tien_tho,
):
    """Giu ca nhom mau thuan khong co nguoi va chi bo dong trung an toan."""
    cau_hinh = CauHinh(du_lieu_cau_hinh)
    xe = phuong_tien_tho.iloc[[0, 1, 2, 2]].copy()
    xe.index = pd.Index([7, 7, 7, 7], name="dong")
    xe["crash_unit_id"] = pd.array(["001", "002", "003", "004"], dtype="string")
    xe["vehicle_id"] = pd.array(["xe_a", "xe_b", "xe_c", "xe_d"], dtype="string")
    xe["vehicle_year"] = pd.array(["2020", "2020", "2021", "2022"], dtype="string")
    goc = xe.copy(deep=True)
    bo = BoLamSachPhuongTien(cau_hinh, ma_xe_co_nguoi={"xe_b"})

    sach = bo.lam_sach(xe)
    doi_chieu = bo.nhom_trung

    assert sach["vehicle_id"].tolist() == ["xe_b", "xe_c", "xe_d"]
    pd.testing.assert_index_equal(sach.index, xe.index[1:])
    pd.testing.assert_frame_equal(xe, goc)
    assert doi_chieu.columns.tolist() == [*xe.columns, "duoc_giu", "ly_do_xu_ly"]
    pd.testing.assert_index_equal(doi_chieu.index, xe.index)
    assert doi_chieu["crash_unit_id"].tolist() == ["001", "002", "003", "004"]
    assert str(doi_chieu["duoc_giu"].dtype) == "boolean"
    assert str(doi_chieu["ly_do_xu_ly"].dtype) == "string"
    assert doi_chieu["duoc_giu"].tolist() == [False, True, True, True]
    assert doi_chieu["ly_do_xu_ly"].tolist() == [
        "loai_dong_trung", "giu_dong_dai_dien",
        "giu_nhom_can_doi_chieu", "giu_nhom_can_doi_chieu",
    ]
    assert BoThongKeLamSach(cau_hinh).thong_ke(xe, sach)["ban_ghi_trung"] == 1
    sach_goc = sach.copy(deep=True)
    pd.testing.assert_frame_equal(bo.lam_sach(sach), sach_goc)
    pd.testing.assert_frame_equal(sach, sach_goc)
    assert bo.nhom_trung["vehicle_id"].tolist() == ["xe_c", "xe_d"]


@pytest.mark.parametrize("cung_nhom", [True, False])
def test_lam_sach_xe_tu_choi_ma_xe_van_trung(du_lieu_cau_hinh, phuong_tien_tho, cung_nhom):
    xe = phuong_tien_tho.iloc[:2].copy()
    xe.loc[1, "vehicle_year"] = "2021"
    if not cung_nhom:
        xe.loc[1, "unit_no"] = "2"
    bo = BoLamSachPhuongTien(CauHinh(du_lieu_cau_hinh), ma_xe_co_nguoi={"xe1"})

    with pytest.raises(KhoaTrungError, match="vehicle_id"):
        bo.lam_sach(xe)


@pytest.mark.parametrize("cot_khoa", ["crash_record_id", "unit_no"])
def test_lam_sach_xe_trung_khoa_nhom_thieu_van_bao_loi(
    du_lieu_cau_hinh, phuong_tien_tho, cot_khoa,
):
    xe = phuong_tien_tho.copy()
    xe.loc[[0, 1], cot_khoa] = pd.NA
    bo = BoLamSachPhuongTien(CauHinh(du_lieu_cau_hinh))

    with pytest.raises(KhoaTrungError, match="khoa thieu"):
        bo.lam_sach(xe)


def test_lam_sach_xe_khong_trung_van_co_tieu_de_doi_chieu(
    du_lieu_cau_hinh, phuong_tien_tho,
):
    bo = BoLamSachPhuongTien(CauHinh(du_lieu_cau_hinh))
    xe = phuong_tien_tho.iloc[[0, 2]].copy()

    bo.lam_sach(xe)

    doi_chieu = bo.nhom_trung
    assert doi_chieu.empty
    assert doi_chieu.to_csv(index=False).splitlines() == [
        ",".join([*xe.columns, "duoc_giu", "ly_do_xu_ly"]),
    ]


@pytest.mark.parametrize("loi_som", [True, False])
def test_lam_sach_xe_xoa_doi_chieu_cu_neu_lan_sau_gap_loi(
    du_lieu_cau_hinh, phuong_tien_tho, loi_som,
):
    bo = BoLamSachPhuongTien(CauHinh(du_lieu_cau_hinh))
    bo.lam_sach(phuong_tien_tho)
    assert len(bo.nhom_trung) == 2
    if loi_som:
        xe_loi = phuong_tien_tho.drop(columns="make")
        loai_loi = ThieuCotError
    else:
        xe_loi = phuong_tien_tho.iloc[[0, 2]].assign(vehicle_id="xe1")
        loai_loi = KhoaTrungError

    with pytest.raises(loai_loi):
        bo.lam_sach(xe_loi)

    assert bo.nhom_trung.empty
    assert bo.nhom_trung.columns.tolist() == [*phuong_tien_tho.columns, "duoc_giu", "ly_do_xu_ly"]


def test_chon_dong_giu_bao_loi_khi_thieu_cot_khoa(phuong_tien_tho):
    nhom = phuong_tien_tho.iloc[:2].drop(columns="unit_no")

    with pytest.raises(KhoaTrungError):
        BoLamSachPhuongTien.chon_dong_giu(nhom, {"xe1"})


@pytest.mark.parametrize("don_vi_loi", [pd.NA, "2"], ids=["thieu-khoa", "khac-nhom"])
def test_chon_dong_giu_bao_loi_khi_khoa_nhom_khong_hop_le(phuong_tien_tho, don_vi_loi):
    nhom = phuong_tien_tho.iloc[:2].copy()
    nhom.loc[1, "unit_no"] = don_vi_loi
    nhom.loc[1, "vehicle_id"] = "xe_khac"

    with pytest.raises(KhoaTrungError):
        BoLamSachPhuongTien.chon_dong_giu(nhom, {"xe1"})


@pytest.mark.parametrize("ten_bang", ["nguoi", "va_cham", "phuong_tien"])
def test_lam_sach_ham_roi_khong_sua_dau_vao_va_goi_hai_lan_bang_nhau(
    tep_cau_hinh_mac_dinh, request, ten_bang,
):
    tho = request.getfixturevalue(f"{ten_bang}_tho")
    goc = tho.copy(deep=True)
    sach = lam_sach(tho)
    pd.testing.assert_frame_equal(tho, goc)
    pd.testing.assert_frame_equal(lam_sach(sach), sach)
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


@pytest.mark.parametrize("co_cot", [False, True])
def test_lam_sach_ham_roi_bang_rong(tep_cau_hinh_mac_dinh, nguoi_tho, co_cot):
    tho = nguoi_tho.iloc[:0] if co_cot else pd.DataFrame()
    with pytest.raises(BangRongError):
        lam_sach(tho)


def test_lam_sach_ham_roi_thieu_cot_bat_buoc(tep_cau_hinh_mac_dinh, nguoi_tho):
    with pytest.raises(ThieuCotError, match="crash_record_id"):
        lam_sach(nguoi_tho.drop(columns="crash_record_id"))


def test_lam_sach_ham_roi_co_dong_nhung_khong_co_cot(tep_cau_hinh_mac_dinh):
    with pytest.raises(ThieuCotError):
        lam_sach(pd.DataFrame(index=[0]))


def test_lam_sach_ham_roi_cot_toan_gia_tri_thieu(tep_cau_hinh_mac_dinh, va_cham_tho):
    va_cham_tho["crash_date"] = pd.NA
    with pytest.raises(CotToanGiaTriThieuError, match="crash_date"):
        lam_sach(va_cham_tho)


@pytest.mark.parametrize("ten_bang, dap_so", [
    ("nguoi", (7, 0, 1, 3)),
    ("phuong_tien", (1, 1, 1, 3)),
    ("va_cham", (2, 0, 1, 1)),
])
def test_thong_ke_lam_sach_ham_roi_khop_so_tinh_tay(
    tep_cau_hinh_mac_dinh, request, ten_bang, dap_so,
):
    tho = request.getfixturevalue(f"{ten_bang}_tho")
    if ten_bang == "va_cham":
        tho["posted_speed_limit"] = ["0", "33"]
        tho.loc[0, "lighting_condition"] = " daylight "
        tho.loc[1, "weather_condition"] = "UNKNOWN"
    sach = lam_sach(tho)
    goc_truoc, goc_sau = tho.copy(deep=True), sach.copy(deep=True)
    ket_qua = thong_ke_lam_sach(tho, sach)
    assert ket_qua == dict(zip(
        ["gia_tri_thieu", "ban_ghi_trung", "kieu_sai", "danh_muc_chuan_hoa"], dap_so,
    ))
    pd.testing.assert_frame_equal(tho, goc_truoc)
    pd.testing.assert_frame_equal(sach, goc_sau)
    assert thong_ke_lam_sach(tho, sach) == ket_qua


def test_thong_ke_lam_sach_ham_roi_thieu_cot(tep_cau_hinh_mac_dinh, nguoi_tho):
    sach = lam_sach(nguoi_tho)
    with pytest.raises(ThieuCotError, match="age"):
        thong_ke_lam_sach(nguoi_tho.drop(columns="age"), sach)


@pytest.mark.parametrize("ham", [lam_sach, thong_ke_lam_sach])
def test_ham_roi_bao_loi_khi_thieu_tep_cau_hinh(tep_cau_hinh_mac_dinh, nguoi_tho, ham):
    tep_cau_hinh_mac_dinh.unlink()
    dau_vao = (nguoi_tho,) if ham is lam_sach else (nguoi_tho, nguoi_tho)
    with pytest.raises(LoiCauHinh, match="Khong tim thay tep cau hinh"):
        ham(*dau_vao)
