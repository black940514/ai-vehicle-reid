from fastmcp import Client
from fastmcp.client.client import CallToolResult

from config import env
from util import log_utils, tool_utils


async def call_for_vhno(request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: int, target_class_cd) -> (str, str, str, str):
    arguments = {
        "request_id": request_id,
        "work_dates": work_dates,
        "tolof_cd": tolof_cd,
        "work_no": work_no,
        "vhcl_pros_no": str(vhcl_pros_no),
    }

    match target_class_cd:
        case "18" | "23" | "33":  # -> Call Tool2
            mcp_port = env.tool2_mcp_port
            tool_name = "search_vehicle_number_from_nearby_vehicles"
        case _:  # -> Call Tool3
            mcp_port = env.tool3_mcp_port
            tool_name = "search_vehicle_number_by_image"

    try:
        client = Client(f"http://127.0.0.1:{mcp_port}/mcp/")  # tool3
        async with client:
            tool_result: CallToolResult = await client.call_tool(name=tool_name, arguments=arguments)
            return tool_utils.extract_mcp_result_vhno(tool_result.content[0].text)

    except Exception as e:
        log_utils.write_slog(f"Tool3 search_vehicle_number call failed for request_id: {request_id} - Error: {str(e)}")
        log_utils.write_slog_trace(e)
        return None, None, None, 'R9'


async def call_for_vhcls(request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: int, vhno_front: str, vhno_back: str) -> (str, str, str):
    arguments = {
        "request_id": request_id,
        "work_dates": work_dates,
        "tolof_cd": tolof_cd,
        "work_no": work_no,
        "vhcl_pros_no": str(vhcl_pros_no),
        "vhno_front": vhno_front,
        "vhno_back": vhno_back,
    }

    mcp_port = env.tool3_mcp_port
    tool_name = "search_vehicle_type_code_by_image"

    try:
        client = Client(f"http://127.0.0.1:{mcp_port}/mcp/")  # tool3
        async with client:
            tool_result: CallToolResult = await client.call_tool(name=tool_name, arguments=arguments)
            return tool_utils.extract_mcp_result_vhcls(tool_result.content[0].text)

    except Exception as e:
        log_utils.write_slog(f"Tool3 search_vehicle_number call failed for request_id: {request_id} - Error: {str(e)}")
        log_utils.write_slog_trace(e)
        return None, None, 'R9'
