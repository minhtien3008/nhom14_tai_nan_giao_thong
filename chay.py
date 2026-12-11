"""Khung trinh dien cac giai doan phan tich tai nan Chicago."""
import json
import platform
import argparse
import logging
from contextlib import closing
from pathlib import Path
from pickle import UnpicklingError
from time import perf_counter
import pandas as pd

from src.tai_nan_giao_thong.cau_hinh import BA_BANG, CauHinh
from src.tai_nan_giao_thong.lam_sach import (
    BoGhepNguon,
    BoLamSachNguoi,
    BoLamSachPhuongTien,
    BoLamSachVaCham,
    BoThongKeLamSach,
)
from src.tai_nan_giao_thong.lop_co_so import LoiDoAn, ThieuCotError
from src.tai_nan_giao_thong.nap import BoTaiDuLieu,nap_du_lieu
from src.tai_nan_giao_thong.phan_tich import BoPhanTich
from src.tai_nan_giao_thong.bieu_do import BoVeBieuDo
TEP_NHAT_KY_MAC_DINH = Path("ket_qua") / "nhat_ky.log"


def _ghi_nhat_ky(tep: Path, noi_dung: str, muc: int = logging.INFO) -> None:
    tep.parent.mkdir(parents=True, exist_ok=True)
    logger = logging.Logger(__name__, level=logging.INFO)
    with closing(logging.FileHandler(tep, encoding="utf-8")) as handler:
        handler.setFormatter(
            logging.Formatter("%(asctime)s %(levelname)s %(message)s")
        )
        logger.addHandler(handler)
        logger.log(muc, noi_dung)


def _kiem_tra_tep(tep: Path, giai_doan_truoc: str) -> None:
    if not tep.is_file():
        raise LoiDoAn(f"Thieu {tep}. Hay chay --giai-doan {giai_doan_truoc} truoc.")


def _chuan_bi_bang_tho(bo_tai: BoTaiDuLieu, ten: str) -> Path:
    """Kiem tra du lieu tho va tra ve thu muc de doc."""
    thu_muc = bo_tai.thu_muc_tho / ten
    cac_csv = {tep for tep in thu_muc.glob("*.csv") if tep.is_file()}

    # Bao loi truoc khi bo tai co the xoa CSV trong luc tai lai.
    tep_la = sorted(tep.name for tep in cac_csv if not tep.match("trang_*.csv"))
    if tep_la:
        raise LoiDoAn(f"{thu_muc}: CSV ngoai bo du lieu: {', '.join(tep_la)}")

    tep_danh_muc = thu_muc / bo_tai.TEN_DANH_MUC
    tep_csv = thu_muc / "trang_001.csv"
    ma_bam_goc = bo_tai._lay_sha256_drive(ten)

    # Chap nhan CSV tai tay khi ma bam khop ban goc cua nhom.
    if (
        not tep_danh_muc.exists()
        and tep_csv in cac_csv
        and ma_bam_goc is not None
        and bo_tai._tinh_sha256_tep(tep_csv) == ma_bam_goc
    ):
        cac_tep = [tep_csv]
    else:
        cac_tep = bo_tai.tai_bang(ten)

    # nap_du_lieu doc moi CSV trong thu muc, nen phai chan ca trang du.
    thu_muc_bang = cac_tep[0].parent
    cac_csv = {tep for tep in thu_muc_bang.glob("*.csv") if tep.is_file()}
    if cac_csv != set(cac_tep):
        raise LoiDoAn(f"{thu_muc_bang}: danh sach CSV khong khop bo du lieu.")

    return thu_muc_bang


def _nap(cau_hinh: CauHinh) -> None:
    """Nap ba bang da kiem tra, luu pickle va ghi nhat ky."""
    duong_dan = cau_hinh["duong_dan"]
    thu_muc_tam = Path(duong_dan["thu_muc_tam"])
    tep_nhat_ky = Path(duong_dan["tep_nhat_ky"])

    bo_tai = BoTaiDuLieu(cau_hinh)
    cac_thu_muc = {
        ten: _chuan_bi_bang_tho(bo_tai, ten)
        for ten in BA_BANG
    }

    thu_muc_tam.mkdir(parents=True, exist_ok=True)
    for ten, thu_muc_bang in cac_thu_muc.items():
        bang = nap_du_lieu(thu_muc_bang, cau_hinh=cau_hinh)
        bang.to_pickle(thu_muc_tam / f"{ten}_tho.pkl")
        _ghi_nhat_ky(
            tep_nhat_ky,
            f"Nap {ten}: vao={len(bang)}, ra={len(bang)}, loai=0",
        )

def _lam_sach(cau_hinh: CauHinh) -> None:
    """Doc ba bang tho, goi bo lam sach va ghep, roi xuat ket qua.

    Voi moi bang, ghi so dong truoc va sau lam sach cung bon thong ke.
    Sau khi ghep, ghi so dong nguoi truoc va sau ghep va so dong
    khong khop theo tung ly do.
    """
    duong_dan = cau_hinh["duong_dan"]
    thu_muc_tam = Path(duong_dan["thu_muc_tam"])
    thu_muc_bang = Path(duong_dan["thu_muc_bang"])
    thu_muc_sach = Path(duong_dan["thu_muc_sach"])
    tep_nhat_ky = Path(duong_dan["tep_nhat_ky"])

    bang_tho = {}
    for ten in ("va_cham", "phuong_tien", "nguoi"):
        tep = thu_muc_tam / f"{ten}_tho.pkl"
        _kiem_tra_tep(tep, "nap")
        try:
            bang = pd.read_pickle(tep)
        except (UnpicklingError, EOFError, ValueError) as loi:
            raise LoiDoAn(f"Khong doc duoc bang trong {tep}: {loi}") from loi
        if not isinstance(bang, pd.DataFrame):
            raise LoiDoAn(f"{tep} khong chua DataFrame.")
        bang_tho[ten] = bang

    nguoi_tho = bang_tho["nguoi"]
    if "vehicle_id" not in nguoi_tho.columns:
        raise ThieuCotError(f"{thu_muc_tam / 'nguoi_tho.pkl'} thieu cot vehicle_id.")
    ma_xe = nguoi_tho["vehicle_id"].dropna().astype("string").str.strip()
    ma_xe_co_nguoi = set(ma_xe[ma_xe.ne("")])

    bo_xe = BoLamSachPhuongTien(cau_hinh, ma_xe_co_nguoi=ma_xe_co_nguoi)
    bang_sach = {
        "va_cham": BoLamSachVaCham(cau_hinh).lam_sach(bang_tho["va_cham"]),
        "phuong_tien": bo_xe.lam_sach(bang_tho["phuong_tien"]),
        "nguoi": BoLamSachNguoi(cau_hinh).lam_sach(nguoi_tho),
    }
    bo_ghep = BoGhepNguon(cau_hinh)
    nguoi_ghep = bo_ghep.ghep(
        bang_sach["va_cham"], bang_sach["phuong_tien"], bang_sach["nguoi"]
    )

    thong_ke_tong = {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }
    bo_thong_ke = BoThongKeLamSach(cau_hinh)
    for ten, sau in bang_sach.items():
        truoc = bang_tho[ten]
        thong_ke = bo_thong_ke.thong_ke(truoc, sau)
        for khoa in thong_ke_tong:
            thong_ke_tong[khoa] += int(thong_ke[khoa])
        _ghi_nhat_ky(
            tep_nhat_ky,
            f"Thong ke lam sach {ten}: vao={len(truoc)}, ra={len(sau)}, "
            f"thong ke={thong_ke}",
        )

    _ghi_nhat_ky(
        tep_nhat_ky,
        f"Ghep nguoi: vao={len(bang_sach['nguoi'])}, ra={len(nguoi_ghep)}, "
        f"khong khop theo ly do={bo_ghep.so_dong_khong_khop}",
    )

    thu_muc_bang.mkdir(parents=True, exist_ok=True)
    bo_xe.nhom_trung.to_csv(thu_muc_bang / "b0_xe_trung_khoa.csv", index=False)
    bo_ghep.bang_khong_khop.to_csv(
        thu_muc_bang / "b0_dong_khong_khop.csv", index=False
    )
    thu_muc_sach.mkdir(parents=True, exist_ok=True)

    nguoi_ghep.attrs["thong_tin_lam_sach"] = {
        "so_dong_tho": len(bang_tho["nguoi"]),
        "so_dong_sach": len(nguoi_ghep),
        "thong_ke_lam_sach": thong_ke_tong,
    }
    nguoi_ghep.to_pickle(thu_muc_sach / "nguoi_ghep.pkl")


def _phan_tich(cau_hinh: CauHinh) -> None:
    """Doc du lieu sach, xuat hai bang CSV va tep tom tat JSON."""
    bat_dau = perf_counter()
    duong_dan = cau_hinh["duong_dan"]

    tep_vao = Path(duong_dan["thu_muc_sach"]) / "nguoi_ghep.pkl"
    thu_muc_bang = Path(duong_dan["thu_muc_bang"])
    tep_tom_tat = Path(duong_dan["tep_tom_tat"])
    tep_nhat_ky = Path(duong_dan["tep_nhat_ky"])

    # 1. Doc bang nguoi sau lam sach va ghep.
    _kiem_tra_tep(tep_vao, "lam-sach")

    try:
        nguoi_ghep = pd.read_pickle(tep_vao)
    except (UnpicklingError, EOFError, ValueError) as loi:
        raise LoiDoAn(f"Khong doc duoc {tep_vao}: {loi}") from loi

    if not isinstance(nguoi_ghep, pd.DataFrame):
        raise LoiDoAn(f"{tep_vao} khong chua DataFrame.")

    # 2. Lay thong tin da luu o buoc lam sach.
    thong_tin = nguoi_ghep.attrs.get("thong_tin_lam_sach")
    khoa_can = {"so_dong_tho", "so_dong_sach", "thong_ke_lam_sach"}

    if not isinstance(thong_tin, dict) or not khoa_can.issubset(thong_tin):
        raise LoiDoAn(
            f"{tep_vao} thieu thong tin thong ke. "
            "Hay chay --giai-doan lam-sach lai."
        )

    if thong_tin["so_dong_sach"] != len(nguoi_ghep):
        raise LoiDoAn(
            f"So dong trong {tep_vao} khong khop thong ke. "
            "Hay chay --giai-doan lam-sach lai."
        )

    # 3. Goi phan tich cua Khiem.
    bo_phan_tich = BoPhanTich(cau_hinh)

    cac_bang = {
        "b1_ksi_theo_nhom_anh_sang.csv": bo_phan_tich.tong_hop(
            nguoi_ghep,
            theo=["nhom_nguoi", "nhom_anh_sang"],
        ),
        "b2_ksi_theo_doi_xe.csv": bo_phan_tich.tong_hop(
            nguoi_ghep,
            theo=["nhom_doi_xe"],
        ),
    }
    ket_qua = bo_phan_tich.tra_loi_cau_hoi(nguoi_ghep)

    # 4. Xuat hai bang CSV.
    thu_muc_bang.mkdir(parents=True, exist_ok=True)

    for ten_tep, bang in cac_bang.items():
        tep_ra = thu_muc_bang / ten_tep
        bang.to_csv(tep_ra, index=False, encoding="utf-8")

        _ghi_nhat_ky(
            tep_nhat_ky,
            f"Phan tich {ten_tep}: vao={len(nguoi_ghep)}, "
            f"ra={len(bang)} nhom, loai=0",
        )

    # Gom cac bang doi chieu va bang phan tich da tao.
    cac_ten_bang = [
        "b0_xe_trung_khoa.csv",
        "b0_dong_khong_khop.csv",
        *cac_bang,
    ]
    cac_tep_bang = [
        (thu_muc_bang / ten).as_posix()
        for ten in cac_ten_bang
        if (thu_muc_bang / ten).is_file()
    ]

    # 5. Tao dung 13 khoa cap ngoai.
    tom_tat = {
        "nhom": cau_hinh["nhom"],
        "thanh_vien": cau_hinh["thanh_vien"],
        "cau_hoi": cau_hinh["cau_hoi"],
        "nguon_du_lieu": [
            {
                "ten": ten,
                "loai": "csv",
                "duong_dan": (
                    Path(duong_dan["thu_muc_tho"]) / ten
                ).as_posix(),
            }
            for ten in BA_BANG
        ],
        "so_dong_tho": thong_tin["so_dong_tho"],
        "so_dong_sach": thong_tin["so_dong_sach"],
        "thong_ke_lam_sach": thong_tin["thong_ke_lam_sach"],
        "ket_qua": ket_qua,
        "hinh": [],
        "bang": cac_tep_bang,
        "seed": cau_hinh["seed"],
        "phien_ban_python": platform.python_version(),
        "thoi_gian_chay_giay": round(perf_counter() - bat_dau, 3),
    }

    # 6. Ghi JSON UTF-8; khong cho phep NaN/Infinity.
    try:
        noi_dung = json.dumps(
            tom_tat,
            ensure_ascii=False,
            indent=2,
            allow_nan=False,
        )
    except (TypeError, ValueError) as loi:
        raise LoiDoAn(
            f"Khong tao duoc noi dung JSON cho {tep_tom_tat}: {loi}"
        ) from loi

    tep_tom_tat.parent.mkdir(parents=True, exist_ok=True)
    tep_tom_tat.write_text(noi_dung + "\n", encoding="utf-8")

    _ghi_nhat_ky(tep_nhat_ky, f"Da ghi tom tat: {tep_tom_tat}")


def _bieu_do(cau_hinh: CauHinh) -> None:
    """Ve cac PNG theo cau hinh va cap nhat danh sach hinh trong JSON."""
    duong_dan = cau_hinh["duong_dan"]
    tep_nguoi = Path(duong_dan["thu_muc_sach"]) / "nguoi_ghep.pkl"
    tep_tom_tat = Path(duong_dan["tep_tom_tat"])
    _kiem_tra_tep(tep_nguoi, "lam-sach")
    _kiem_tra_tep(tep_tom_tat, "phan-tich")

    try:
        nguoi_ghep = pd.read_pickle(tep_nguoi)
    except (UnpicklingError, EOFError, ValueError) as loi:
        raise LoiDoAn(f"Khong doc duoc {tep_nguoi}: {loi}") from loi
    if not isinstance(nguoi_ghep, pd.DataFrame):
        raise LoiDoAn(f"{tep_nguoi} khong chua DataFrame.")
    try:
        tom_tat = json.loads(tep_tom_tat.read_text(encoding="utf-8"))
    except json.JSONDecodeError as loi:
        raise LoiDoAn(f"JSON trong {tep_tom_tat} khong hop le: {loi}") from loi
    if not isinstance(tom_tat, dict):
        raise LoiDoAn(f"{tep_tom_tat} phai chua mot doi tuong JSON.")

    bo_ve = BoVeBieuDo.tu_cau_hinh(cau_hinh)
    cac_tep = bo_ve.ve(nguoi_ghep, duong_dan["thu_muc_hinh"])
    tom_tat["hinh"] = [tep.as_posix() for tep in cac_tep]
    tep_tom_tat.write_text(
        json.dumps(tom_tat, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    _ghi_nhat_ky(
        Path(duong_dan["tep_nhat_ky"]),
        f"Bieu do: vao={len(nguoi_ghep)}, ra={len(cac_tep)} hinh, loai=0; "
        f"tep={tom_tat['hinh']}",
    )


CAC_BUOC = {
    "nap": _nap,
    "lam-sach": _lam_sach,
    "phan-tich": _phan_tich,
    "bieu-do": _bieu_do,
}


def main(giai_doan: str, tep_cau_hinh: str = "cau_hinh.yaml") -> int:
    """Dieu phoi giai doan duoc truyen tu lenh terminal tai goc kho.

    Tham so:
        giai_doan: ten mot giai doan hoac tat-ca.
        tep_cau_hinh: duong dan den tep cau hinh.

    Tra ve:
        0 khi hoan tat, 1 khi gap loi xu ly, 2 khi ten giai doan sai.
    """
    if giai_doan == "tat-ca":
        danh_sach = list(CAC_BUOC)
    elif giai_doan in CAC_BUOC:
        danh_sach = [giai_doan]
    else:
        print(f"Loi: Giai doan '{giai_doan}' khong hop le.")
        return 2

    viec = f"Doc cau hinh {tep_cau_hinh}"
    tep_nhat_ky = TEP_NHAT_KY_MAC_DINH
    bat_dau_chay = perf_counter()
    try:
        cau_hinh = CauHinh.tu_tep(tep_cau_hinh)
        ten_nhat_ky = cau_hinh["duong_dan"].get("tep_nhat_ky", str(tep_nhat_ky))
        tep_nhat_ky = Path(ten_nhat_ky)
        for ten in danh_sach:
            viec = ten
            _ghi_nhat_ky(tep_nhat_ky, f"Bat dau {ten}")
            CAC_BUOC[ten](cau_hinh)
            if ten == danh_sach[-1] and ten in ("phan-tich", "bieu-do"):
                tep_tom_tat = Path(cau_hinh["duong_dan"]["tep_tom_tat"])
                try:
                    tom_tat = json.loads(tep_tom_tat.read_text(encoding="utf-8"))
                except json.JSONDecodeError as loi:
                    raise LoiDoAn(f"JSON trong {tep_tom_tat} khong hop le: {loi}") from loi
                tom_tat["thoi_gian_chay_giay"] = round(perf_counter() - bat_dau_chay, 3)
                tep_tom_tat.write_text(
                    json.dumps(tom_tat, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                    encoding="utf-8",
                )
            _ghi_nhat_ky(tep_nhat_ky, f"Hoan tat {ten}")
            print(f"[xong] {ten}")
        return 0
    except NotImplementedError:
        thong_bao = f"{viec}: mo-dun dang o dang khung."
    except (LoiDoAn, OSError, UnicodeDecodeError) as loi:
        thong_bao = f"{viec}: {loi}"
    print(f"Loi: {thong_bao}")
    try:
        _ghi_nhat_ky(tep_nhat_ky, thong_bao, muc=logging.ERROR)
    except OSError as loi:
        print(f"Khong ghi duoc {tep_nhat_ky}: {loi}")
    return 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Chay phan tich tai nan Chicago.")
    parser.add_argument(
        "--giai-doan",
        choices=(*CAC_BUOC, "tat-ca"),
        required=True,
        help="Giai doan can chay; tat-ca chay lan luot bon giai doan.",
    )
    parser.add_argument(
        "--cau-hinh",
        default="cau_hinh.yaml",
        help="Duong dan den tep cau hinh YAML.",
    )
    args = parser.parse_args()
    raise SystemExit(main(args.giai_doan, args.cau_hinh))
