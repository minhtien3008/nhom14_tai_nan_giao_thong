"""Kiem thu cho mo-dun nap."""

import copy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest
import requests

from tai_nan_giao_thong.cau_hinh import CauHinh
from tai_nan_giao_thong.lop_co_so import LoiNguonDuLieu, ThieuCotError
from tai_nan_giao_thong.nap import BoTaiDuLieu, nap_du_lieu


def _cau_hinh_thu(tmp_path: Path) -> CauHinh:
    """Tao cau hinh kiem thu ngan gon dua tren cau_hinh.yaml mac dinh."""
    du_lieu = copy.deepcopy(CauHinh.mac_dinh()._du_lieu)
    du_lieu.pop("drive", None)
    du_lieu["duong_dan"]["thu_muc_tho"] = str(tmp_path / "raw")
    du_lieu["api"]["kich_thuoc_trang"] = 2
    du_lieu["cot_tai"] = {
        "va_cham": ["crash_record_id", "crash_date", "lighting_condition"],
        "phuong_tien": [
            "crash_unit_id",
            "crash_record_id",
            "unit_no",
            "vehicle_id",
            "vehicle_type",
        ],
        "nguoi": [
            "person_id",
            "crash_record_id",
            "vehicle_id",
            "person_type",
            "injury_classification",
            "city",
        ],
    }
    du_lieu["lam_sach"]["cot_danh_muc"] = {
        "va_cham": ["lighting_condition"],
        "phuong_tien": ["vehicle_type"],
        "nguoi": ["person_type", "injury_classification", "city"],
    }
    du_lieu["lam_sach"]["cot_ghep"] = {
        "va_cham": ["crash_record_id", "crash_date", "lighting_condition"],
        "phuong_tien": ["vehicle_id", "vehicle_type"],
        "nguoi": [
            "person_id",
            "crash_record_id",
            "vehicle_id",
            "person_type",
            "injury_classification",
            "la_ksi",
            "city",
        ],
    }
    hop_cot = (
        set(du_lieu["lam_sach"]["cot_ghep"]["va_cham"])
        | set(du_lieu["lam_sach"]["cot_ghep"]["phuong_tien"])
        | set(du_lieu["lam_sach"]["cot_ghep"]["nguoi"])
    )
    du_lieu["lam_sach"]["kieu_cot_dau_ra"] = {
        cot: kieu for cot, kieu in du_lieu["lam_sach"]["kieu_cot_dau_ra"].items() if cot in hop_cot
    }
    return CauHinh(du_lieu)


def test_nap_du_lieu_noi_du_trang(tmp_path: Path) -> None:
    """Noi doc du cac trang CSV theo thu tu va chi giu cac cot trong cot_tai."""
    thu_muc = tmp_path / "va_cham"
    thu_muc.mkdir()
    (thu_muc / "trang_001.csv").write_text(
        "crash_record_id,crash_date,lighting_condition,cot_thua\n"
        "R1,2024-01-01,DAYLIGHT,A\nR2,2024-01-02,DARKNESS,B\n",
        encoding="utf-8",
    )
    (thu_muc / "trang_002.csv").write_text(
        "crash_record_id,crash_date,lighting_condition,cot_thua\nR3,2024-01-03,DAYLIGHT,C\n",
        encoding="utf-8",
    )

    df = nap_du_lieu(thu_muc, _cau_hinh_thu(tmp_path))
    assert list(df.columns) == ["crash_record_id", "crash_date", "lighting_condition"]
    assert list(df["crash_record_id"]) == ["R1", "R2", "R3"]


def test_nap_du_lieu_doc_ma_dang_chuoi(tmp_path: Path) -> None:
    """Giu nguyen so 0 dau cua ma dinh danh va chuoi 'NA'; o rong thanh NaN."""
    thu_muc = tmp_path / "mau_bat_ky"
    thu_muc.mkdir()
    (thu_muc / "trang_001.csv").write_text(
        "person_id,crash_record_id,vehicle_id,person_type,injury_classification,city\n"
        "00012,00999,01856774,DRIVER,FATAL,NA\n"
        "00013,00999,,PEDESTRIAN,FATAL,\n",
        encoding="utf-8",
    )

    df = nap_du_lieu(thu_muc, _cau_hinh_thu(tmp_path))
    assert df.loc[0, "person_id"] == "00012"
    assert df.loc[0, "crash_record_id"] == "00999"
    assert df.loc[0, "city"] == "NA"
    assert pd.isna(df.loc[1, "city"])


def test_nap_du_lieu_thu_muc_khong_ton_tai(tmp_path: Path) -> None:
    """Thu muc khong ton tai phat LoiNguonDuLieu; tep khong ro bang phat ThieuCotError."""
    ch = _cau_hinh_thu(tmp_path)
    with pytest.raises(LoiNguonDuLieu):
        nap_du_lieu(tmp_path / "khong_co", ch)

    thu_muc_la = tmp_path / "la"
    thu_muc_la.mkdir()
    (thu_muc_la / "a.csv").write_text("cot_1,cot_2\n1,2\n", encoding="utf-8")
    with pytest.raises(ThieuCotError):
        nap_du_lieu(thu_muc_la, ch)


def test_tai_du_lieu_dung_khi_trang_cuoi_thieu(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Gui $select theo cot_tai khi goi API, dung o trang cuoi va dung lai bo dem."""
    trang_gia = {
        0: (
            "crash_record_id,crash_date,lighting_condition\n"
            "R1,2024-01-01,DAYLIGHT\n"
            "R2,2024-01-02,DARKNESS\n"
        ),
        2: "crash_record_id,crash_date,lighting_condition\nR3,2024-01-03,DAYLIGHT\n",
    }
    so_lan_goi = 0
    ds_select_da_gui: list[str] = []

    def gia_lap_get(url, params=None, timeout=None):
        nonlocal so_lan_goi
        so_lan_goi += 1
        ds_select_da_gui.append(params["$select"])
        return SimpleNamespace(status_code=200, text=trang_gia[params["$offset"]])

    monkeypatch.setattr(requests, "get", gia_lap_get)
    bo_tai = BoTaiDuLieu(_cau_hinh_thu(tmp_path))

    ds_tep = bo_tai.tai_bang("va_cham", nguon="api")
    assert [p.name for p in ds_tep] == ["trang_001.csv", "trang_002.csv"]
    assert so_lan_goi == 2
    assert ds_select_da_gui == [
        "crash_record_id,crash_date,lighting_condition",
        "crash_record_id,crash_date,lighting_condition",
    ]

    # Goi lai lan hai dung bo dem, khong tang so_lan_goi.
    assert bo_tai.tai_bang("va_cham", nguon="api") == ds_tep
    assert so_lan_goi == 2


def test_tai_du_lieu_tu_drive(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Tai tu Google Drive luu nguyen tep CSV, nap_du_lieu doc dung cot_tai."""
    du_lieu = copy.deepcopy(_cau_hinh_thu(tmp_path)._du_lieu)
    du_lieu["drive"] = {"ma_tep": {"va_cham": "ID_VC"}}
    noi_dung_goc = (
        "crash_record_id,crash_date,lighting_condition,cot_thua\nR1,2024-01-01,DAYLIGHT,BO_DI\n"
    )

    monkeypatch.setattr(
        requests,
        "get",
        lambda url, params=None, timeout=None: SimpleNamespace(
            status_code=200,
            text=noi_dung_goc,
        ),
    )
    ch = CauHinh(du_lieu)
    ds = BoTaiDuLieu(ch).tai_bang("va_cham")
    assert len(ds) == 1 and ds[0].name == "trang_001.csv"
    assert ds[0].read_text(encoding="utf-8") == noi_dung_goc

    df = nap_du_lieu(ds[0].parent, ch)
    assert list(df.columns) == ["crash_record_id", "crash_date", "lighting_condition"]

    du_lieu["duong_dan"]["thu_muc_tho"] = str(tmp_path / "raw_loi")
    monkeypatch.setattr(
        requests,
        "get",
        lambda url, params=None, timeout=None: SimpleNamespace(
            status_code=200, text="<!DOCTYPE html><html>Sign in</html>"
        ),
    )
    with pytest.raises(LoiNguonDuLieu, match="HTML"):
        BoTaiDuLieu(CauHinh(du_lieu)).tai_bang("va_cham")


def test_tai_du_lieu_tai_tiep_khi_trang_hai_mat_mang(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Trang 2 mat mang thi khong coi bo dem da du; lan sau tu tai tiep trang 2."""
    trang_1 = (
        "crash_record_id,crash_date,lighting_condition\n"
        "R1,2024-01-01,DAYLIGHT\n"
        "R2,2024-01-02,DARKNESS\n"
    )
    trang_2 = "crash_record_id,crash_date,lighting_condition\nR3,2024-01-03,DAYLIGHT\n"
    da_co_mang_lai = False
    offsets_da_goi: list[int] = []

    def gia_lap_get(url, params=None, timeout=None):
        offset = int(params["$offset"])
        offsets_da_goi.append(offset)
        if offset == 0:
            return SimpleNamespace(status_code=200, text=trang_1)
        if not da_co_mang_lai:
            raise requests.ConnectionError("Mat mang o trang 2")
        return SimpleNamespace(status_code=200, text=trang_2)

    monkeypatch.setattr(requests, "get", gia_lap_get)
    bo_tai = BoTaiDuLieu(_cau_hinh_thu(tmp_path))

    # Lan 1: trang 1 luu xong, trang 2 mat mang -> phat loi, chua co danh muc hoan tat.
    with pytest.raises(LoiNguonDuLieu):
        bo_tai.tai_bang("va_cham", nguon="api")
    assert not bo_tai.da_co_du_lieu
    assert not (bo_tai.thu_muc_tho / "va_cham" / BoTaiDuLieu.TEN_DANH_MUC).exists()

    # Lan 2: co mang lai -> giu trang 1, chi tai tiep offset=2 roi ghi danh muc.
    da_co_mang_lai = True
    offsets_da_goi.clear()
    ds = bo_tai.tai_bang("va_cham", nguon="api")
    assert [p.name for p in ds] == ["trang_001.csv", "trang_002.csv"]
    assert offsets_da_goi == [2]

    # Lan 3: da du danh muc -> dung bo dem, 0 lan goi mang.
    offsets_da_goi.clear()
    assert bo_tai.tai_bang("va_cham", nguon="api") == ds
    assert offsets_da_goi == []


def test_tai_du_lieu_drive_doi_sha256_hoac_hong_tep_tu_tai_lai_day_du(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Tai nhieu trang Drive, doi chieu SHA-256 tung trang va tai lai khi doi."""
    trang_1 = "crash_record_id,crash_date,lighting_condition\nR1,2024-01-01,DAYLIGHT\n"
    trang_2_v1 = "crash_record_id,crash_date,lighting_condition\nR2,2024-02-02,DARKNESS\n"
    trang_2_v2 = (
        "crash_record_id,crash_date,lighting_condition\n"
        "R2,2024-02-02,DARKNESS\n"
        "R3,2024-03-03,DAYLIGHT\n"
    )
    bam_1 = hashlib.sha256(trang_1.encode("utf-8")).hexdigest()
    bam_2_v1 = hashlib.sha256(trang_2_v1.encode("utf-8")).hexdigest()
    bam_2_v2 = hashlib.sha256(trang_2_v2.encode("utf-8")).hexdigest()

    kho_drive = {"ID_1": trang_1, "ID_2": trang_2_v1}
    so_lan_goi = 0

    def gia_lap_get(url, params=None, timeout=None):
        nonlocal so_lan_goi
        so_lan_goi += 1
        return SimpleNamespace(status_code=200, text=kho_drive[str(params["id"])])

    monkeypatch.setattr(requests, "get", gia_lap_get)

    du_lieu = copy.deepcopy(_cau_hinh_thu(tmp_path)._du_lieu)
    du_lieu["drive"] = {
        "ma_tep": {"va_cham": ["ID_1", "ID_2"]},
        "sha256": {"va_cham": [bam_1, bam_2_v1]},
    }

    # 1. Tai lan dau 2 trang khop SHA-256 -> lan sau dung bo dem khong goi mang.
    ch_1 = CauHinh(du_lieu)
    bo_tai_1 = BoTaiDuLieu(ch_1)
    ds_1 = bo_tai_1.tai_bang("va_cham")
    assert [p.name for p in ds_1] == ["trang_001.csv", "trang_002.csv"]
    assert so_lan_goi == 2
    assert bo_tai_1.tai_bang("va_cham") == ds_1
    assert so_lan_goi == 2
    assert list(nap_du_lieu(ds_1[0].parent, ch_1)["crash_record_id"]) == ["R1", "R2"]

    danh_muc_1 = json.loads(
        (bo_tai_1.thu_muc_tho / "va_cham" / BoTaiDuLieu.TEN_DANH_MUC).read_text(encoding="utf-8")
    )
    assert danh_muc_1["sha256_drive"] == [bam_1, bam_2_v1]
    assert set(danh_muc_1["sha256_tep"]) == {"trang_001.csv", "trang_002.csv"}

    # 2. Drive cap nhat trang 2 (doi sha256) va co tep du -> xoa sach va tai lai du.
    tep_rac = bo_tai_1.thu_muc_tho / "va_cham" / "trang_003.csv"
    tep_rac.write_text("crash_record_id\nCU\n", encoding="utf-8")
    kho_drive["ID_2"] = trang_2_v2
    du_lieu["drive"]["sha256"]["va_cham"] = [bam_1, bam_2_v2]

    ch_2 = CauHinh(du_lieu)
    bo_tai_2 = BoTaiDuLieu(ch_2)
    ds_2 = bo_tai_2.tai_bang("va_cham")
    assert so_lan_goi == 4
    assert not tep_rac.exists()
    assert list(nap_du_lieu(ds_2[0].parent, ch_2)["crash_record_id"]) == [
        "R1",
        "R2",
        "R3",
    ]

    # 3. Tep trang_002.csv tren dia bi sua/hong -> lech sha256_tep -> tu tai lai du.
    ds_2[1].write_text("crash_record_id,crash_date,lighting_condition\nSAI,1,2\n")
    bo_tai_2.tai_bang("va_cham")
    assert so_lan_goi == 6
    assert "R3,2024-03-03,DAYLIGHT" in ds_2[1].read_text(encoding="utf-8")

    # 4. Noi dung Drive tra ve khong khop drive.sha256 -> phat LoiNguonDuLieu.
    kho_drive["ID_2"] = trang_2_v1
    du_lieu["duong_dan"]["thu_muc_tho"] = str(tmp_path / "raw_lech_bam")
    with pytest.raises(LoiNguonDuLieu, match="SHA-256"):
        BoTaiDuLieu(CauHinh(du_lieu)).tai_bang("va_cham")
