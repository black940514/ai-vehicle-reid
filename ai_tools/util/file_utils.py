import os
import pickle
from typing import Any


def read_image_file(file_path: str) -> bytes:
    with open(file_path, "rb") as f:
        return f.read()


def delete_file(file_path: str) -> None:
    if os.path.exists(file_path):
        os.remove(file_path)


def dump_file(file_path: str, obj: Any) -> None:
    with open(f"{file_path}", 'wb') as f:
        pickle.dump(obj, f)


def restore_file(file_path: str) -> Any:
    with open(f"{file_path}", 'rb') as f:
        return pickle.load(f)
