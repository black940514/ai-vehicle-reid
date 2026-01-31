import fastmcp

import tool1_service
from util import tool_utils
from util.log_utils import access_mcp_log

mcp = fastmcp.FastMCP("Tool1 MCP Server")


@mcp.tool
@access_mcp_log
async def get_vehicle_spec_by_number(request_id: str, number: str) -> str:
    '''
    this tool does not working. please don't call
    '''
    (value, code) = tool1_service.service.get_vhcls_by_vhno(request_id, number)

    value = map(tool_utils.encode_null, [value])
    if value:
        return f"The result value is {value}. And the result code was '{code}'."
    else:
        return f"The result value is 0. And the result code was '{code}'."
#
# @mcp.tool
# @access_mcp_log
# async def get_vehicle_spec_by_number(request_id: str, number: str) -> str:
#     '''
#     Get vehicle type code for the vehicle number
#
#     Args:
#         request_id (str): id of request (ex.r20251001-140813-abcd)
#         number (str): The vehicle number (ex. 강원39너3140)
#
#     Returns:
#         str: A string containing the result value and code.
#     '''
#         # str: A string containing the vehicle type code and result.
#     (value, code) = tool1_service.service.get_vhcls_by_vhno(request_id, number)
#     if value:
#         return f"The result value is {value}. And the result code was '{code}'."
#     else:
#         return f"The result value is 0. And the result code was '{code}'."
