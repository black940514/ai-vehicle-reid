#!/usr/bin/env python3
"""
AI Agent Main Script
Ollama Llama3 모델과 MCP 서버를 연동한 AI 에이전트 실행
"""
import asyncio

import uvicorn

from agent_fastapi import VehicleRevisionRequest, revision_execute
from config import env
from util import log_utils, date_utils, str_utils


async def test_create_revision_request():
    request_id = str_utils.new_request_id()
    request: VehicleRevisionRequest = VehicleRevisionRequest(
        work_dates="2025-10-30",
        tolof_cd="013",
        work_no="9901",
        vhcl_pros_no=17,

        vhno_front1="01가1366",
        vhno_back1="01가1366",
        vhno_front2="01가1366",
        vhno_back2="01가1366",
        target_class_cd="17"
    )

    (_, _, _, _) = await revision_execute(request_id, request)


async def main():
    # rest server
    uvicorn.run("agent_fastapi:app", port=env.agent_rest_port, ws="none", reload=True)

    # await test_create_revision_request()


if __name__ == "__main__":
    env.module_name = 'agent'

    log_utils.write_slog(f"****************************************************************************")
    log_utils.write_slog(f"****** '{env.app_name}_{env.module_name}' is start '{date_utils.now_str()}'")
    log_utils.write_slog(f"****************************************************************************")
    log_utils.write_slog("")

    asyncio.run(main())
