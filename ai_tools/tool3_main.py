import sys

import uvicorn

import config.env
import tool3_mcp
from config import env
from util import log_utils, date_utils

rest = False
if len(sys.argv) >= 2:
    if sys.argv[1] == "rest":
        rest = True


def main():
    try:
        if rest:  # rest server
            log_utils.write_slog(f"Web Server for '{env.app_name}_{env.module_name}' is starting on 'http://127.0.0.1:{config.env.tool3_rest_port}'")
            uvicorn.run("tool3_fastapi:app", port=config.env.tool3_rest_port, ws="none", reload=True)
        else:  # mcp server (default)
            log_utils.write_slog(f"MCP Server for '{env.app_name}_{env.module_name}' is starting on 'http://127.0.0.1:{config.env.tool3_mcp_port}/mcp'")
            tool3_mcp.mcp.run(transport="http", port=config.env.tool3_mcp_port, show_banner=False)

            # # VectorDB Indexing
            # tool3_service.service.create_index_sync()

            # VectorDB Searching
            # (value, code) = tool3_service.service.search_vehicle_number_for_similar_vehicle(request_id="r-xxxx", work_dates="2025-08-01", tolof_cd="01", work_no="001", vhcl_pros_no=1)
            # log_utils.write_slog(f"The result value is {value}. And the result code was '{code}'.")

    except Exception as e:
        log_utils.write_slog_trace(e)


if __name__ == "__main__":
    env.module_name = 'tool3'

    log_utils.write_slog(f"****************************************************************************")
    log_utils.write_slog(f"****** '{env.app_name}_{env.module_name}' is start '{date_utils.now_str()}'")
    log_utils.write_slog(f"****************************************************************************")
    log_utils.write_slog("")

    main()
