from abc import ABC, abstractmethod
from typing import Dict, Any, Tuple, List


class VectorDatabase(ABC):
    @staticmethod
    @abstractmethod
    def get_db(name: str):
        pass

    @abstractmethod
    def reset_db(self) -> None:
        pass

    @abstractmethod
    def add_vector(self, image_bytes: bytes, metadata: Dict[str, Any]) -> bool:
        pass

    @abstractmethod
    def save_index(self) -> None:
        pass

    @abstractmethod
    def search(self, image_bytes: bytes, vhno1: str, vhno2: str, vhno3: str, k: int = 10) -> (List[Tuple[float, Dict[str, Any]]], str):  # 보정결과 코드 전달
        pass

    @abstractmethod
    def get_index_size(self) -> int:
        pass
