from abc import ABC, abstractmethod
from pathlib import Path
from typing import TYPE_CHECKING
import pandas as pd
if TYPE_CHECKING:
    from .cau_hinh import CauHinh


class LoiDoAn(Exception):
    pass 

class ThieuCotError(LoiDoAn):
    """thiếu cột hoặc thiếu các thành phần để ghép 2 bảng lại với nhau"""
    pass 

class BangRongError(LoiDoAn):
    """bảng đầu vào có 0 dòng"""
    pass

class CotToanGiaTriThieuError(LoiDoAn):
    """một cột mà tất cả các giá trị đều thiếu"""
    pass

class KhoaTrungError(LoiDoAn):
    """Khóa chính bị trùng khi ghép 2 bảng"""
    pass

class LoiNguonDuLieu(LoiDoAn):
    """thư mục để tải dữ liệu về không tồn tại, thiếu trang CSV, mất mạng khi tải API"""
    pass

class LoiCauHinh(LoiDoAn):
    """tệp cau_hinh.yaml bị lỗi không đọc được hoặc thiếu khóa"""
    pass

class NguonDuLieu(ABC):
    """lưu dữ liệu"""
    
    ten_bang: str = ""
    cot_bat_buoc: tuple[str, ...] = ()
    cot_can_doc: tuple[str, ...] | None = None
    
    def __init__(self, thu_muc: str|Path, cau_hinh: "CauHinh | None" = None) -> None:
        self.thu_muc = Path(thu_muc)
        self.cau_hinh = cau_hinh
        self._so_dong: int = 0

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """đọc bảng tùy loại và trả về dataframe"""
        raise NotImplementedError

    def _doc_cac_trang_csv(self) -> pd.DataFrame:
        """kiểm tra thư mục, đọc các trang CSV, kiểm tra cột bắt buộc"""
        raise NotImplementedError

    def __len__(self) -> int: 
        """trả về thuộc tính self._so_dong"""
        raise NotImplementedError

    def __repr__(self) -> str:
        """trả về chuỗi dạng TenLop('duong/dan', so_dong dong)"""
        raise NotImplementedError

    



        
        