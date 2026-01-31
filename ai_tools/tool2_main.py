import sys

import uvicorn

import config.env
import tool2_mcp
from config import env
from util import log_utils, date_utils

rest = False
if len(sys.argv) >= 2:
    if sys.argv[1] == "rest":
        rest = True


def main():
    try:
        if rest:  # rest server
            log_utils.write_slog(f"Web Server for '{env.app_name}_{env.module_name}' is starting on 'http://127.0.0.1:{config.env.tool2_rest_port}'")
            uvicorn.run("tool2_fastapi:app", port=config.env.tool2_rest_port, ws="none", reload=True)
        else:  # mcp server (default)
            log_utils.write_slog(f"MCP Server for '{env.app_name}_{env.module_name}' is starting on 'http://127.0.0.1:{config.env.tool2_mcp_port}/mcp'")
            tool2_mcp.mcp.run(transport="http", port=config.env.tool2_mcp_port, show_banner=False)

    except Exception as e:
        log_utils.write_slog_trace(e)


if __name__ == "__main__":
    env.module_name = 'tool2'

    log_utils.write_slog(f"****************************************************************************")
    log_utils.write_slog(f"****** '{env.app_name}_{env.module_name}' is start '{date_utils.now_str()}'")
    log_utils.write_slog(f"****************************************************************************")
    log_utils.write_slog("")

    main()
