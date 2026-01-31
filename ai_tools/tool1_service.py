from typing import Optional

import database_service
from util import str_utils


class Tool1Service:
    def get_vhcls_by_vhno(self, request_id: str, vhno: str) -> (Optional[str], str):
        done: bool = False
        vhcls: str = '0'
        code: str = 'R9'

        if not done:
            if not vhno:
                done = True
                code = 'D2'

        # 임시번호판 체크
        if not done:
            if str_utils.is_temporary_vhno(vhno):
                done = True
                code = 'R3'

        # 면제차량 체크
        if not done:
            if str_utils.is_exempt_vehicle(vhno):
                done = True
                code = 'R4'

        # 일반차량: DB에서 차종검색
        if not done:
            done = True
            vhcls = database_service.get_vehicle_type_by_vhno(vhno)
            if vhcls:  # found
                code = 'R1'
            else:
                vhcls = '0'
                code = 'D3'

        database_service.insert_tool_exec_log(  # db history: MCP tool log
            request_id=request_id, tool_number="tool1", tool_name="차량제원조회_by번호", input1_value=vhno,
            output1_value=vhcls, output2_value=code)
        return vhcls, code


service = Tool1Service()
