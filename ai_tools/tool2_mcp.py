import fastmcp

import tool2_service
from util import tool_utils
from util.log_utils import access_mcp_log

mcp = fastmcp.FastMCP("Tool2 MCP Server")


@mcp.tool
@access_mcp_log
async def search_vehicle_number_from_nearby_vehicles(request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: str) -> str:
    '''
Search for the vehicle numbers from nearby vehicle.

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

    (vhno, vhno_front, vhno_back, code) = tool2_service.service.search_two_vehicle_number_for_nearby_vehicles(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no)

    vhno, vhno_front, vhno_back = map(tool_utils.encode_null, [vhno, vhno_front, vhno_back])
    return f"""There are result values below.
- front vehicle number is {vhno_front}.
- back vehicle number is {vhno_back}.
- revision vehicle number is {vhno}.
- code is {code}."""
