from fastapi import FastAPI, HTTPException, Request, status, BackgroundTasks
from fastmcp import Client
from fastmcp.client.client import CallToolResult
from pydantic import BaseModel

import agent_service
import agent_service_claude
from config import env
from util import log_utils, str_utils
from util.log_utils import access_log

api_description = "AI Vehicle Image Revision Agent API"
api_version = "1.0.0"
app = FastAPI(title=api_description, version=api_version)


class VehicleRevisionRequest(BaseModel):
    work_dates: str
    tolof_cd: str
    work_no: str
    vhcl_pros_no: int
    vhno_front1: str
    vhno_back1: str
    vhno_front2: str
    vhno_back2: str
    target_class_cd: str = None


class VehicleRevisionResponse(BaseModel):
    request_id: str
    status: str


class Tool3IndexingResponse(BaseModel):
    request_id: str
    running: bool
    progress: float


@app.get(f"/agent/")
@access_log
async def root(request: Request):
    return {"message": api_description, "version": api_version}


@app.get("/agent/health")
@access_log
async def health_check(request: Request):
    return {"status": "healthy"}


async def revision_execute(request_id: str, request: VehicleRevisionRequest) -> (str, str, str, str):
    try:
        if env.use_claude_code:
            ai_agent = agent_service_claude.agent  # Claude Code
        else:
            ai_agent = agent_service.agent  # Ollama
        # ai_agent = agent_service.agent  # Ollama

        # Execute the agent revision logic
        vhno, vhcls1, vhcls2, revision_state = await ai_agent.revision(request_id,
                                                                       request.work_dates, request.tolof_cd, request.work_no, request.vhcl_pros_no,
                                                                       request.vhno_front1, request.vhno_back1, request.vhno_front2, request.vhno_back2,
                                                                       request.target_class_cd
                                                                       )

        return vhno, vhcls1, vhcls2, revision_state
    except Exception as e:
        log_utils.write_slog(f"Task failed for request_id: {request_id} - Error: {str(e)}")
        log_utils.write_slog_trace(e)
        return None, None, None, None


@app.post("/agent/revision", response_model=VehicleRevisionResponse, status_code=status.HTTP_202_ACCEPTED)
@access_log
async def create_revision_request(request: VehicleRevisionRequest, http_request: Request, background_tasks: BackgroundTasks) -> VehicleRevisionResponse:
    try:
        request_id = str_utils.new_request_id()

        # Add background task for actual processing
        background_tasks.add_task(revision_execute, request_id, request)

        log_utils.write_slog(f"Revision request accepted - request_id: {request_id}")

        # Return immediate response
        return VehicleRevisionResponse(
            request_id=request_id,
            status="accepted"
        )

    except Exception as e:
        log_utils.write_slog_trace(e)
        raise HTTPException(status_code=500, detail=f"요청 처리 중 오류가 발생했습니다: {str(e)}")


@app.get("/agent/revision/{request_id}/status")
@access_log
async def get_revision_status(request_id: str, request: Request):
    """Check the status of a revision request by request_id"""
    try:
        # This is a simple implementation that just acknowledges the request exists
        # In a production system, you'd want to store task status in a database or cache
        return {
            "request_id": request_id,
            "status": "processing",
            "message": "요청이 처리 중입니다. 결과는 로그에서 확인하실 수 있습니다."
        }
    except Exception as e:
        log_utils.write_slog_trace(e)
        raise HTTPException(status_code=500, detail=f"상태 조회 중 오류가 발생했습니다: {str(e)}")


async def tool3_indexing_execute(request_id: str) -> None:
    try:
        client = Client(f"http://127.0.0.1:{env.tool3_mcp_port}/mcp/")  # tool3
        async with client:
            await client.call_tool("create_vector_database")

    except Exception as e:
        log_utils.write_slog(f"Task failed for request_id: {request_id} - Error: {str(e)}")
        log_utils.write_slog_trace(e)
        pass


@app.post("/agent/tool3-indexing", response_model=Tool3IndexingResponse, status_code=status.HTTP_202_ACCEPTED)
@access_log
async def request_tool3_indexing(request: Request, background_tasks: BackgroundTasks) -> Tool3IndexingResponse:
    try:
        request_id = str_utils.new_request_id()

        log_utils.write_slog(f"Tool3 indexing request accepted - request_id: {request_id}")

        # Add background task for actual processing
        background_tasks.add_task(tool3_indexing_execute, request_id)

        # Return immediate response
        return Tool3IndexingResponse(
            request_id=request_id,
            running=True,
            progress=0
        )

    except Exception as e:
        log_utils.write_slog_trace(e)
        raise HTTPException(status_code=500, detail=f"요청 처리 중 오류가 발생했습니다: {str(e)}")


def extract_bool_float(call_tool_result) -> (bool, float):
    text = call_tool_result.content[0].text  # '[false,0]'
    items = text.strip('[]').split(',')
    bool_str = items[0].strip().lower()
    bool_val = True if bool_str == 'true' else False
    float_val = float(items[1].strip())

    return bool_val, float_val


async def tool3_indexing_status(request_id: str = None) -> (bool, float):
    try:
        client = Client(f"http://127.0.0.1:{env.tool3_mcp_port}/mcp/")  # tool3
        async with client:
            tool_result: CallToolResult = await client.call_tool("get_vector_database_progress")
            return extract_bool_float(tool_result)

    except Exception as e:
        log_utils.write_slog(f"Task failed for request_id: {request_id} - Error: {str(e)}")
        log_utils.write_slog_trace(e)
        return False, -1


@app.get("/agent/tool3-indexing/status", response_model=Tool3IndexingResponse, status_code=status.HTTP_200_OK)
@access_log
async def get_tool3_indexing_status(request: Request) -> Tool3IndexingResponse:
    try:
        (result, progress) = await tool3_indexing_status()

        # Return immediate response
        return Tool3IndexingResponse(
            request_id="_empty",
            running=result,
            progress=progress
        )

    except Exception as e:
        log_utils.write_slog_trace(e)
        raise HTTPException(status_code=500, detail=f"요청 처리 중 오류가 발생했습니다: {str(e)}")
