"""Khung trinh dien cac giai doan phan tich tai nan Chicago."""

import argparse
import logging
from contextlib import closing
from pathlib import Path
from pickle import UnpicklingError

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


def _nap(cau_hinh: CauHinh) -> None:
    """Goi nap_du_lieu cho ba bang, luu pickle va ghi nhat ky."""
    duong_dan = cau_hinh["duong_dan"]
    thu_muc_tho = Path(duong_dan["thu_muc_tho"])
    thu_muc_tam = Path(duong_dan["thu_muc_tam"])
    tep_nhat_ky = Path(duong_dan["tep_nhat_ky"])

    thu_muc_tam.mkdir(parents=True, exist_ok=True)
    bo_tai = BoTaiDuLieu(cau_hinh)
    for ten in BA_BANG:
        thu_muc_bang = thu_muc_tho / ten
        if not thu_muc_bang.is_dir() or not any(thu_muc_bang.glob("*.csv")):
            bo_tai.tai_bang(ten)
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
    """Diem noi cho bang tong hop va tep tom tat."""
    thu_muc_sach = Path(cau_hinh["duong_dan"]["thu_muc_sach"])
    _kiem_tra_tep(thu_muc_sach / "nguoi_ghep.pkl", "lam-sach")
    raise LoiDoAn("Cho BoPhanTich cua Khiem.")


def _bieu_do(cau_hinh: CauHinh) -> None:
    """Diem noi cho viec xuat hinh va cap nhat tep tom tat."""
    duong_dan = cau_hinh["duong_dan"]
    _kiem_tra_tep(Path(duong_dan["thu_muc_sach"]) / "nguoi_ghep.pkl", "lam-sach")
    _kiem_tra_tep(Path(duong_dan["tep_tom_tat"]), "phan-tich")
    raise LoiDoAn("Cho BoVeBieuDo cua Khang.")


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
    try:
        cau_hinh = CauHinh.tu_tep(tep_cau_hinh)
        ten_nhat_ky = cau_hinh["duong_dan"].get("tep_nhat_ky", str(tep_nhat_ky))
        tep_nhat_ky = Path(ten_nhat_ky)
        for ten in danh_sach:
            viec = ten
            _ghi_nhat_ky(tep_nhat_ky, f"Bat dau {ten}")
            CAC_BUOC[ten](cau_hinh)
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
