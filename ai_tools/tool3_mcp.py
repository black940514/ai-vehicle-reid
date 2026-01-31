import fastmcp

import tool1_service
import tool3_service
from util import str_utils, tool_utils
from util.log_utils import access_mcp_log

mcp = fastmcp.FastMCP("Tool3 MCP Server")


@mcp.tool
@access_mcp_log
async def search_vehicle_number_by_image(request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: str) -> str:
    '''
Search for the vehicle numbers by vehicle images.

Args:
    request_id (str): id of request (ex.r20251001-140813-abcd)
    work_dates (str): working date.
    tolof_cd (str): code of office
    work_no (str): number of worker
    vhcl_pros_no (str): number of process

Returns:
    str: A formatted string containing four key-value pairs:
        - front vehicle number: vehicle number from front view (ex. 01가1366)
        - back vehicle number: vehicle number from rear view (ex. 01가1366)
        - revision vehicle number: Corrected/verified vehicle number (ex. 01가1366)
        - code: processing status code (ex. R9R9R9)

    Example return format:
    "There are result values below.
    - front vehicle number is 01가1366.
    - back vehicle number is 01가1366.
    - revision vehicle number is 01가1366.
    - code is R9R9R9."
    '''

    (vhno, vhno_front, vhno_back, code) = tool3_service.service.search_two_vehicle_number_for_similar_vehicle(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no)

    vhno, vhno_front, vhno_back = map(tool_utils.encode_null, [vhno, vhno_front, vhno_back])
    return f"""There are result values below.
- front vehicle number is {vhno_front}.
- back vehicle number is {vhno_back}.
- revision vehicle number is {vhno}.
- code is {code}."""


@mcp.tool
@access_mcp_log
async def search_vehicle_type_code_by_image(request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: str, vhno_front: str, vhno_back: str) -> str:
    '''
Search for vehicle type codes by vehicle images.

This tool analyzes vehicle images and returns vehicle type codes.

Args:
    request_id (str): id of request (ex.r20251001-140813-abcd)
    work_dates (str): working date.
    tolof_cd (str): code of office
    work_no (str): number of worker
    vhcl_pros_no (str): number of process
    vhno_front (str): front vehicle number
    vhno_back (str): back vehicle number

Returns:
    str: A formatted string containing four key-value pairs:
        - first vehicle type code
        - second vehicle type code
        - code: processing status code (ex. R9R9R9)

    Example return format:
    "There are result values below.
    - first vehicle type code is 5.
    - second vehicle type code is 6.
    - code is R9R9R9."
    '''

    vhcls1: str = None
    vhcls2: str = None
    vhno_front = tool_utils.decode_null(vhno_front)
    vhno_back = tool_utils.decode_null(vhno_back)

    # Step 4 : 차종 확정 (DB)
    code4: str = 'R9'
    if vhno_front or vhno_back:
        vhno_for_call: str = vhno_front or vhno_back  # front, back 중 하나
        (vhcls1, code4) = tool1_service.service.get_vhcls_by_vhno(request_id, vhno_for_call)
    else:
        vhcls1 = None
        code4 = 'D2'

    # Step 5 : 차종 확정 (이미지 처리)
    code5: str = 'R9'
    if vhno_front or vhno_back:
        is_front: bool = bool(vhno_front)  # front, back 중 하나
        (vhcls2, code5) = tool3_service.service.search_vehicle_type_code_for_similar_vehicle(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no)
    else:
        vhcls2 = None
        code5 = 'E1'
    # final code
    code45: str = f"{code4}{code5}"

    vhcls1, vhcls2 = map(tool_utils.encode_null, [vhcls1, vhcls2])
    return f"""There are result values below.
    - first vehicle type code is {vhcls1}.
    - second vehicle type code is {vhcls2}.
    - code is {code45}."""


@mcp.tool
@access_mcp_log
async def create_vector_database() -> str:
    '''
    this tool does not working. please don't call
    '''
    request_id = str_utils.new_request_id()
    tool3_service.service.create_index()

    return request_id


@mcp.tool
@access_mcp_log
async def get_vector_database_progress() -> (bool, float):
    '''
    this tool does not working. please don't call
    '''
    return tool3_service.service.get_indexing_progress()
