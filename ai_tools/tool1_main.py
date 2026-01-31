import sys

import uvicorn

import config.env
import tool1_mcp
import tool1_service
from config import env
from util import log_utils, date_utils, str_utils

rest = False
if len(sys.argv) >= 2:
    if sys.argv[1] == "rest":
        rest = True


def main():
    try:
        if rest:  # rest server
            log_utils.write_slog(f"Web Server for '{env.app_name}_{env.module_name}' is starting on 'http://127.0.0.1:{config.env.tool1_rest_port}'")
            uvicorn.run("tool1_fastapi:app", port=config.env.tool1_rest_port, ws="none", reload=True)
        else:  # mcp server (default)
            log_utils.write_slog(f"MCP Server for '{env.app_name}_{env.module_name}' is starting on 'http://127.0.0.1:{config.env.tool1_mcp_port}/mcp'")
            tool1_mcp.mcp.run(transport="http", port=config.env.tool1_mcp_port, show_banner=False)
    except Exception as e:
        log_utils.write_slog_trace(e)


def vhno_test():
    inputs = [
        "12 육 3456",  # True
        "01국1234",  # True
        "123 공 0001",  # True
        "5 육 1234",  # False (앞자리가 1자리)
        "12가3456",  # False (민수)
        "12 육 345",  # False (뒷자리가 3자리)
        "  09 합 9012  ",  # True (양쪽 공백 허용)
        "998가1234",  # True
        "999 바 4567",  # True
        "99812",  # True (앞 3자리가 998)
        "123가4567",  # False
        "  999하9999",  # True (앞 공백 허용)
        "외교 123-456",  # True
        "영사123-456",  # True
        "준외 001-002",  # True
        "국기 999-000",  # True
        "대표 010-010",  # True
        "협정123-456",  # True
        "외교 12-3456",  # False (3-3 아님)
        "서울12가3456",  # False (민수)
        "대전36파8480",
        "대전36파8483",
    ]
    log_utils.write_slog(f"*** tool1 sample test ***")
    request_id: str = str_utils.new_request_id()
    for vhno in inputs:
        log_utils.write_slog(f"'{vhno}' -> result: {tool1_service.service.get_vhcls_by_vhno(request_id, vhno)}")
    log_utils.write_slog("")


if __name__ == "__main__":
    env.module_name = 'tool1'

    log_utils.write_slog(f"****************************************************************************")
    log_utils.write_slog(f"****** '{env.app_name}_{env.module_name}' is start '{date_utils.now_str()}'")
    log_utils.write_slog(f"****************************************************************************")
    log_utils.write_slog("")

    main()
    # vhno_test()