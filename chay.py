"""Chay cac giai doan phan tich tai nan Chicago."""

import argparse
import json
import logging
import platform
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path
from pickle import UnpicklingError
from time import perf_counter

import pandas as pd

from src.tai_nan_giao_thong.bieu_do import BoVeBieuDo
from src.tai_nan_giao_thong.cau_hinh import BA_BANG, CauHinh
from src.tai_nan_giao_thong.lam_sach import (
    BoGhepNguon,
    BoLamSachNguoi,
    BoLamSachPhuongTien,
    BoLamSachVaCham,
    BoThongKeLamSach,
)
from src.tai_nan_giao_thong.lop_co_so import LoiDoAn, ThieuCotError
from src.tai_nan_giao_thong.nap import BoTaiDuLieu, nap_du_lieu
from src.tai_nan_giao_thong.phan_tich import BoPhanTich

TEP_NHAT_KY_MAC_DINH = Path("ket_qua") / "nhat_ky.log"
logger = logging.getLogger("src.tai_nan_giao_thong.chay")


@contextmanager
def _ghi_nhat_ky(tep: Path) -> Iterator[None]:
    """Cau hinh nhat ky chung cho cac mo-dun trong mot lan chay."""
    tep.parent.mkdir(parents=True, exist_ok=True)
    logger_goi = logging.getLogger("src.tai_nan_giao_thong")
    muc_cu, lan_truyen_cu = logger_goi.level, logger_goi.propagate
    with closing(logging.FileHandler(tep, mode="w", encoding="utf-8")) as handler:
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
        logger_goi.setLevel(logging.INFO)
        logger_goi.propagate = False
        logger_goi.addHandler(handler)
        try:
            yield
        finally:
            logger_goi.removeHandler(handler)
            logger_goi.propagate = lan_truyen_cu
            logger_goi.setLevel(muc_cu)


def _kiem_tra_tep(tep: Path, giai_doan_truoc: str) -> None:
    if not tep.is_file():
        raise LoiDoAn(f"Thieu {tep}. Hay chay --giai-doan {giai_doan_truoc} truoc.")


def _doc_bang_pickle(tep: Path, giai_doan_truoc: str) -> pd.DataFrame:
    _kiem_tra_tep(tep, giai_doan_truoc)
    try:
        bang = pd.read_pickle(tep)
    except (UnpicklingError, EOFError, ValueError) as loi:
        raise LoiDoAn(f"Khong doc duoc bang trong {tep}: {loi}") from loi
    if not isinstance(bang, pd.DataFrame):
        raise LoiDoAn(f"{tep} khong chua DataFrame.")
    return bang


def _doc_tom_tat(tep: Path) -> dict[str, object]:
    _kiem_tra_tep(tep, "phan-tich")
    try:
        tom_tat = json.loads(tep.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError) as loi:
        raise LoiDoAn(f"JSON trong {tep} khong hop le: {loi}") from loi
    if not isinstance(tom_tat, dict):
        raise LoiDoAn(f"{tep} phai chua mot doi tuong JSON.")
    return tom_tat


def _ghi_tom_tat(tep: Path, tom_tat: dict[str, object]) -> None:
    try:
        noi_dung = json.dumps(tom_tat, ensure_ascii=False, indent=2, allow_nan=False)
    except (TypeError, ValueError) as loi:
        raise LoiDoAn(f"Khong tao duoc noi dung JSON cho {tep}: {loi}") from loi
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_text(noi_dung + "\n", encoding="utf-8")


def _chuan_bi_bang_tho(bo_tai: BoTaiDuLieu, ten: str) -> Path:
    """Kiem tra du lieu tho va tra ve thu muc de doc."""
    thu_muc = bo_tai.thu_muc_tho / ten
    cac_csv = {tep for tep in thu_muc.glob("*.csv") if tep.is_file()}

    # Bao loi truoc khi bo tai co the xoa CSV trong luc tai lai.
    tep_la = sorted(tep.name for tep in cac_csv if not tep.match("trang_*.csv"))
    if tep_la:
        raise LoiDoAn(f"{thu_muc}: CSV ngoai bo du lieu: {', '.join(tep_la)}")

    # CSV dat san thu cong van phai doc duoc khi khong co mang.
    if cac_csv and not (thu_muc / bo_tai.TEN_DANH_MUC).exists():
        logger.info("Dung bo dem CSV co san cho %s: %d tep trong %s", ten, len(cac_csv), thu_muc)
        return thu_muc

    # BoTaiDuLieu tu kiem tra bo dem (co offline); loi tai khong xoa CSV dang co.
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

    bo_tai = BoTaiDuLieu(cau_hinh)
    cac_thu_muc = {ten: _chuan_bi_bang_tho(bo_tai, ten) for ten in BA_BANG}

    thu_muc_tam.mkdir(parents=True, exist_ok=True)
    for ten, thu_muc_bang in cac_thu_muc.items():
        bang = nap_du_lieu(thu_muc_bang, cau_hinh=cau_hinh)
        bang.to_pickle(thu_muc_tam / f"{ten}_tho.pkl")
        logger.info("Nap %s: vao=%d, ra=%d, loai=0", ten, len(bang), len(bang))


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

    bang_tho = {ten: _doc_bang_pickle(thu_muc_tam / f"{ten}_tho.pkl", "nap") for ten in BA_BANG}

    nguoi_tho = bang_tho["nguoi"]
    if "vehicle_id" not in nguoi_tho.columns:
        raise ThieuCotError(f"{thu_muc_tam / 'nguoi_tho.pkl'} thieu cot vehicle_id.")
    ma_xe = nguoi_tho["vehicle_id"].dropna().astype("string").str.strip()
    ma_xe_co_nguoi = set(ma_xe[ma_xe.ne("")])

    bo_xe = BoLamSachPhuongTien(cau_hinh, ma_xe_co_nguoi=ma_xe_co_nguoi)
    cac_bo_lam_sach = {
        "va_cham": BoLamSachVaCham(cau_hinh),
        "phuong_tien": bo_xe,
        "nguoi": BoLamSachNguoi(cau_hinh),
    }
    bang_sach = {}
    thong_ke_tong = {
        "gia_tri_thieu": 0,
        "ban_ghi_trung": 0,
        "kieu_sai": 0,
        "danh_muc_chuan_hoa": 0,
    }
    bo_thong_ke = BoThongKeLamSach(cau_hinh)
    for ten, bo_lam_sach in cac_bo_lam_sach.items():
        truoc = bang_tho[ten]
        sau = bo_lam_sach.lam_sach(truoc)
        bang_sach[ten] = sau
        thong_ke = bo_thong_ke.thong_ke(truoc, sau)
        for khoa in thong_ke_tong:
            thong_ke_tong[khoa] += int(thong_ke[khoa])
        logger.info(
            "Lam sach %s: vao=%d, ra=%d, loai=%d; ly do loai=%s; thong ke xu ly=%s",
            ten,
            len(truoc),
            len(sau),
            len(truoc) - len(sau),
            "trung khoa xe" if len(truoc) > len(sau) else "khong co",
            thong_ke,
        )

    bo_ghep = BoGhepNguon(cau_hinh)
    nguoi_ghep = bo_ghep.ghep(bang_sach["va_cham"], bang_sach["phuong_tien"], bang_sach["nguoi"])
    logger.info(
        "Ghep: vao=%d nguoi, %d vu, %d xe; ra=%d nguoi, loai=%d nguoi; khong khop theo ly do=%s",
        len(bang_sach["nguoi"]),
        len(bang_sach["va_cham"]),
        len(bang_sach["phuong_tien"]),
        len(nguoi_ghep),
        len(bang_sach["nguoi"]) - len(nguoi_ghep),
        bo_ghep.so_dong_khong_khop,
    )

    thu_muc_bang.mkdir(parents=True, exist_ok=True)
    bo_xe.nhom_trung.to_csv(thu_muc_bang / "b0_xe_trung_khoa.csv", index=False)
    bo_ghep.bang_khong_khop.to_csv(thu_muc_bang / "b0_dong_khong_khop.csv", index=False)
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

    nguoi_ghep = _doc_bang_pickle(tep_vao, "lam-sach")

    # 2. Lay thong tin da luu o buoc lam sach.
    thong_tin = nguoi_ghep.attrs.get("thong_tin_lam_sach")
    khoa_can = {"so_dong_tho", "so_dong_sach", "thong_ke_lam_sach"}

    if not isinstance(thong_tin, dict) or not khoa_can.issubset(thong_tin):
        raise LoiDoAn(f"{tep_vao} thieu thong tin thong ke. Hay chay --giai-doan lam-sach lai.")

    if thong_tin["so_dong_sach"] != len(nguoi_ghep):
        raise LoiDoAn(
            f"So dong trong {tep_vao} khong khop thong ke. Hay chay --giai-doan lam-sach lai."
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

        so_nguoi_co_muc_thuong = int(bang["so_nguoi"].sum())
        logger.info(
            "Phan tich %s: vao=%d nguoi, ra=%d nhom; loai khoi mau so=%d nguoi vi thieu muc thuong",
            ten_tep,
            len(nguoi_ghep),
            len(bang),
            len(nguoi_ghep) - so_nguoi_co_muc_thuong,
        )

    # Gom cac bang doi chieu va bang phan tich da tao.
    cac_ten_bang = [
        "b0_xe_trung_khoa.csv",
        "b0_dong_khong_khop.csv",
        *cac_bang,
    ]
    cac_tep_bang = [
        (thu_muc_bang / ten).as_posix() for ten in cac_ten_bang if (thu_muc_bang / ten).is_file()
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
                "duong_dan": (Path(duong_dan["thu_muc_tho"]) / ten).as_posix(),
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

    _ghi_tom_tat(tep_tom_tat, tom_tat)
    logger.info("Da ghi tom tat: %s", tep_tom_tat)


def _bieu_do(cau_hinh: CauHinh) -> None:
    """Ve cac PNG theo cau hinh va cap nhat danh sach hinh trong JSON."""
    duong_dan = cau_hinh["duong_dan"]
    tep_nguoi = Path(duong_dan["thu_muc_sach"]) / "nguoi_ghep.pkl"
    tep_tom_tat = Path(duong_dan["tep_tom_tat"])
    nguoi_ghep = _doc_bang_pickle(tep_nguoi, "lam-sach")
    tom_tat = _doc_tom_tat(tep_tom_tat)

    bo_ve = BoVeBieuDo.tu_cau_hinh(cau_hinh)
    cac_tep = bo_ve.ve(nguoi_ghep, duong_dan["thu_muc_hinh"])
    tom_tat["hinh"] = [tep.as_posix() for tep in cac_tep]
    _ghi_tom_tat(tep_tom_tat, tom_tat)
    logger.info(
        "Bieu do: vao=%d nguoi, ra=%d hinh, loai=0 dong khoi bang dau vao; tep=%s",
        len(nguoi_ghep),
        len(cac_tep),
        tom_tat["hinh"],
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
    if giai_doan != "tat-ca" and giai_doan not in CAC_BUOC:
        return _bao_loi_mac_dinh(f"Giai doan '{giai_doan}' khong hop le.", 2)
    danh_sach = list(CAC_BUOC) if giai_doan == "tat-ca" else [giai_doan]

    bat_dau_chay = perf_counter()
    try:
        cau_hinh = CauHinh.tu_tep(tep_cau_hinh)
    except LoiDoAn as loi:
        return _bao_loi_mac_dinh(f"Doc cau hinh {tep_cau_hinh}: {loi}", 1)

    tep_nhat_ky = Path(cau_hinh["duong_dan"]["tep_nhat_ky"])
    try:
        with _ghi_nhat_ky(tep_nhat_ky):
            for ten in danh_sach:
                bat_dau = perf_counter()
                logger.info("Bat dau %s", ten)
                try:
                    CAC_BUOC[ten](cau_hinh)
                    if ten == danh_sach[-1] and ten in ("phan-tich", "bieu-do"):
                        tep_tom_tat = Path(cau_hinh["duong_dan"]["tep_tom_tat"])
                        tom_tat = _doc_tom_tat(tep_tom_tat)
                        tom_tat["thoi_gian_chay_giay"] = round(perf_counter() - bat_dau_chay, 3)
                        _ghi_tom_tat(tep_tom_tat, tom_tat)
                except Exception as loi:
                    thong_bao = _mot_dong(f"{ten}: {loi}")
                    logger.error("That bai %s sau %.3f giay", thong_bao, perf_counter() - bat_dau)
                    print(f"Loi: {thong_bao}")
                    return 1
                logger.info("Hoan tat %s sau %.3f giay", ten, perf_counter() - bat_dau)
                print(f"[xong] {ten}")
    except (OSError, ValueError) as loi:
        thong_bao = f"Khong ghi duoc {tep_nhat_ky}: {loi}"
        if tep_nhat_ky != TEP_NHAT_KY_MAC_DINH:
            return _bao_loi_mac_dinh(thong_bao, 1)
        print(f"Loi: {_mot_dong(thong_bao)}")
        return 1
    return 0


def _mot_dong(thong_bao: str) -> str:
    return " ".join(thong_bao.splitlines())


def _bao_loi_mac_dinh(thong_bao: str, ma_thoat: int) -> int:
    """Ghi loi xay ra truoc khi co cau hinh nhat ky."""
    thong_bao = _mot_dong(thong_bao)
    try:
        with _ghi_nhat_ky(TEP_NHAT_KY_MAC_DINH):
            logger.error("%s", thong_bao)
    except OSError as loi:
        thong_bao += f" ({_mot_dong(f'Khong ghi duoc {TEP_NHAT_KY_MAC_DINH}: {loi}')})"
    print(f"Loi: {thong_bao}")
    return ma_thoat


class _TrinhDocDoiSo(argparse.ArgumentParser):
    """Doc doi so dong lenh va bao loi tren mot dong.

    Tham so:
        Nhan cac tham so khoi tao cua argparse.ArgumentParser.

    Tra ve:
        Trinh doc doi so dung cho chuong trinh phan tich.

    Ngoai le:
        SystemExit: khi gap doi so khong hop le trong luc phan tich dong lenh.
    """

    def error(self, message: str) -> None:
        """Ghi nhat ky, in thong bao loi doi so va dung chuong trinh.

        Tham so:
            message: thong bao loi tu argparse.

        Tra ve:
            Khong tra ve vi chuong trinh dung ngay sau khi bao loi.

        Ngoai le:
            SystemExit: ket thuc voi ma thoat 2.
        """
        raise SystemExit(_bao_loi_mac_dinh(message, 2))


if __name__ == "__main__":
    parser = _TrinhDocDoiSo(description="Chay phan tich tai nan Chicago.")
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
