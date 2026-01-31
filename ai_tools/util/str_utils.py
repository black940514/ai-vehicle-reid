import json
import random
import re
import string
from datetime import datetime
from typing import Dict, Any


def obj_to_json(obj, pretty: bool = False) -> str:
    if pretty:
        if isinstance(obj, dict):
            return json.dumps(obj, ensure_ascii=False, indent=2)
        else:
            return json.dumps(obj, default=lambda o: o.__dict__, ensure_ascii=False, indent=2)
    else:
        if isinstance(obj, dict):
            return json.dumps(obj, ensure_ascii=False)
        else:
            return json.dumps(obj, default=lambda o: o.__dict__, ensure_ascii=False)


def json_to_dict(json_str: str) -> Dict[str, Any]:
    # 1. Extract the curly brace section { ... } using regular expressions
    match = re.search(r'\{.*\}', json_str, re.DOTALL)  # DOTALL: 여러 줄도 매칭
    if match:
        json_str_part = match.group()
        return json.loads(json_str_part)  # 2. Parse JSON and convert it to a dictionary
    else:
        return None


def new_request_id() -> str:
    now = datetime.now()
    return now.strftime("r%Y%m%d-%H%M%S-") + "".join(random.choices(string.ascii_lowercase, k=4))


def get_image_name_by_pgthr_elements(work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: str, front: bool) -> str:
    if front:
        return f"img_f_{get_pgthr_id_by_pgthr_elements(work_dates, tolof_cd, work_no, vhcl_pros_no)}"
    else:
        return f"img_b_{get_pgthr_id_by_pgthr_elements(work_dates, tolof_cd, work_no, vhcl_pros_no)}"


def get_pgthr_id_by_pgthr_elements(work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: str) -> str:
    return f"{work_dates}_{tolof_cd}_{work_no}_{vhcl_pros_no}"


def is_temporary_vhno(vhno) -> bool:
    # 임시번호 체크 : '임'으로 시작하고, 4~6자리 숫자가 이어지는지 체크
    return bool(re.fullmatch(r'^\s*임\s*\d{4,6}\s*', vhno))


def is_exempt_vehicle(vhno) -> bool:
    # 면제차량 체크
    # A0 check : 군
    if bool(re.fullmatch(r'^\s*\d{2,3}\s*[국합육해공]\s*\d{4}\s*', vhno)):
        return True

    # B0 check : 미군
    # 번호판 형식 검토 필요...

    # C0 check : 긴급차량
    if bool(re.match(r'^\s*(998|999)', vhno)):
        return True

    # K0 check : 외교
    if bool(re.fullmatch(r'^\s*(외교|영사|준외|준영|국기|대표|협정)\s*\d{3}\s*-\s*\d{3}\s*', vhno)):
        return True

    return False
