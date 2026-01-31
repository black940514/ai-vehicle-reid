# Vehicle Specification Service

한국 차량 번호 조회 및 이미지 매칭 기반 차종 분류를 위한 **프로덕션 레디** **MCP(Model Context Protocol) 서버**와 **AI 에이전트 통합** 시스템입니다.

## 개요

이 시스템은 **실시간 데이터베이스 연동**과 **실행 이력 추적**을 통한 본격적인 AI 에이전트 통합 서비스를 제공합니다:

### 주요 기능
1. **프로덕션 MCP 서버**: AI 에이전트와의 실시간 통합 도구 제공
2. **한국어 차량 조회**: 한국 차량번호 (예: "강원10파3050")로 차종 정보 조회
3. **AI 기반 주변 차량 검색**: CLIP 모델을 활용한 지능형 차량 이미지 유사도 분석 (Tool2)
4. **고급 차량 재식별**: FastReID + OpenVINO 기반 차량 검출 및 매칭 시스템
5. **이미지 처리**: 바이너리 매칭 + CLIP 기반 딥러닝 유사도 분석
6. **비동기 백그라운드 처리**: 즉시 응답 후 백그라운드에서 실제 작업 수행
7. **다중 AI 에이전트**: Ollama 및 Claude 에이전트 지원 (설정 가능)
8. **FastAPI 통합**: Tool과 Agent 모두 REST API로 접근 가능
9. **고급 상태 추적**: 에이전트 실행 상태별 세분화된 추적 (AGENT_START, AGENT_CHAT, TOOL_CALLING, AGENT_DONE)
10. **데이터베이스 히스토리**: 모든 에이전트/도구 실행을 UUID와 프로세스 ID로 추적
11. **한국어/영어 LLM 지원**: Ollama 한국어 모델 및 Claude Sonnet 4 지원
12. **GPU/CPU 지원**: 자동 디바이스 감지로 최적화된 이미지 처리 성능
13. **OCR 오류 보정**: 한글 번호판 혼동 문자 자동 매핑 (예: 0↔O, 서↔셔)

### 데이터베이스 구조
- `t_iima_vhcl_info01m1` (차량 등록 정보)
- `t_iima_vhcl_spcc_info01m1` (차량 사양 정보)
- `t_iima_pctr_rrecg_img01p1` (차량 이미지 데이터 - MEDIUMBLOB)
- `t_iima_bbs_pctr` (작업 기반 차량 이미지 - VHCL_FRSD_PCTR1_IMG, VHCL_BKSD_PCTR1_IMG)
- `b_agent_exec_history` (에이전트 실행 상태 추적 및 프로세스 히스토리)

### 현재 시스템 설정
- **기본 AI 에이전트**: Ollama (`use_claude_code = False`) - Claude Sonnet 4도 사용 가능 (설정 변경 필요)
- **MCP 서버**: Tool2, Tool3 설정됨 (Tool1은 코드에 주석 처리됨)
- **AI 모델**: `kimjk/llama3.2-korean:latest` (Ollama 현재), `MFDoom/deepseek-r1-tool-calling:7b` (대안), Claude Sonnet 4 (선택 가능)
- **포트 구성**: agent=27301, tool1=27311/27312, tool2=27321/27322, tool3=27331/27332
- **모델 관리**: Ollama 모델 내보내기 도구 (`util/export_ollama_model.py`) 제공
- **현재 프롬프트**: `agent_prompt.py` 사용 (함수 기반 프롬프트: `prompt_vhno()`, `prompt_vhcls()`)
- **MCP 호출 모드**: `direct_mcp_call = False` (기본값, agent_mcp_client 래퍼 사용)
- **고급 CV 기능**: FastReID 재식별 + OpenVINO 검출 + CLIP 유사도 (3단계 AI 파이프라인)
- **테스트 환경**: `mcp_test/` 디렉토리에 독립 실행형 MCP 테스트 서버 및 에이전트 제공

## 설치 및 실행

### 1. 의존성 설치
```bash
# 통합 의존성 설치 (권장)
pip install -r requirements.txt

# 레거시 버전별 설치 (더 이상 권장하지 않음)
pip install -r requirements_cmd.txt

# 주요 의존성: fastapi, uvicorn, sqlalchemy, pymysql, pandas, fastmcp, ollama, anthropic
# AI/ML: torch, faiss-cpu, transformers, pillow, opencv-python, sentence-transformers
# 프로덕션 배포를 위한 전체 ML 스택 포함
```

### 2. 환경 변수 설정 (선택사항)
```bash
export DB_HOST=127.0.0.1:3301
export DB_USERID=scion
export DB_USERPW=scion1234
# 고정 데이터베이스: scion

# Claude API Key (선택사항, use_claude_code = True일 때만 필요)
export ANTHROPIC_API_KEY=your_claude_api_key
```

### 3. 서버 실행

#### Tool1 MCP 서버 실행 (기본 모드, 포트 27312)
```bash
python tool1_main.py
```

#### Tool1 REST API 서버 실행 (대안 모드, 포트 27311)
```bash
python tool1_main.py rest
```

#### Tool2 MCP 서버 실행 (주변 차량 검색, 포트 27322)
```bash
python tool2_main.py
```

#### Tool2 REST API 서버 실행 (대안 모드, 포트 27321)
```bash
python tool2_main.py rest
```

#### Tool3 MCP 서버 실행 (유사 차량 검색, 포트 27332)
```bash
python tool3_main.py
```

#### Tool3 REST API 서버 실행 (대안 모드, 포트 27331)
```bash
python tool3_main.py rest
```

#### Agent FastAPI 서버 실행 (기본 모드, 포트 27301)
```bash
# Ollama 에이전트 사용 (현재 기본 설정)
# config/env.py에서 use_claude_code = False로 설정됨
python agent_main.py

# Claude 에이전트 사용 (ANTHROPIC_API_KEY 필요)
# config/env.py에서 use_claude_code = True로 변경 필요
python agent_main.py
```

### 4. 테스트
```bash
# MCP 클라이언트 직접 테스트
python mcp_test/client.py

# MCP 채팅 기능 테스트
python mcp_test/chat_test.py

# Agent 단독 테스트 (Ollama 설치 필요)
python agent_main.py

# Agent REST API 테스트 (비동기 처리)
curl -X POST "http://127.0.0.1:27301/agent/revision" \
  -H "Content-Type: application/json" \
  -d '{
    "work_dates": "2025-01-01",
    "tolof_cd": "A001",
    "work_no": "W123",
    "vhcl_pros_no": 1234,
    "vhno_front1": "강원10파",
    "vhno_back1": "3050",
    "vhno_front2": "",
    "vhno_back2": ""
  }'

# 처리 상태 확인
curl "http://127.0.0.1:27301/agent/revision/{request_id}/status"

# Health checks
curl http://127.0.0.1:27311/tool1/health  # Tool1 REST health check
curl http://127.0.0.1:27301/agent/health  # Agent health check

# Test MCP functionality
python mcp_test/client.py           # Direct MCP client testing
python mcp_test/chat_test.py        # MCP chat functionality testing

# Test different vehicle types (modify vhno_front1 in agent_main.py):
# - Regular vehicle: "강원17사6445"
# - Temporary plate: "임46774"
# - Military vehicle: "12 육 3456"
# - Emergency vehicle: "998가1234"
# - Diplomatic vehicle: "외교 123-456"

# Batch test for daily processing (processes all records for a specific date)
python agent_test_executor.py 2025-01-01

# Export Ollama models for deployment
python util/export_ollama_model.py --repository kimjk llama3.2-korean latest --output model.zip
```

### 5. 테스트 구조 (mcp_test/)
독립 실행형 MCP 서버 및 에이전트 테스트 환경:

- **vhno_mcp_server.py**: 독립 실행형 테스트 MCP 서버 (포트 6001)
  - 5개의 테스트 도구 제공: tool1_get_type_code_from_db, tool2_get_nearby_vhno, tool3_get_similar_front_vhno, tool3_get_similar_back_vhno, tool3_get_similar_type_code
  - 실제 데이터베이스 없이 MCP 프로토콜 테스트 가능

- **vhno_agent.py**: 독립 실행형 Ollama 에이전트 (DeepSeek R1 모델)
  - MCP 서버와 연동하여 도구 호출 테스트
  - 도구 목록 자동 로드 및 Ollama 형식 변환
  - 다양한 차량번호 입력 패턴 테스트 지원

- **vhno_agent_prompt.py**: 테스트용 프롬프트 템플릿
  - 간단한 차량번호 결정 로직
  - JSON 응답 형식 정의

- **client.py**: 기본 MCP 클라이언트 직접 테스트
- **chat_test.py**: 채팅 기반 상호작용 테스트
- **server.py**: 범용 테스트 MCP 서버

**테스트 실행:**
```bash
# 1. 테스트 MCP 서버 실행 (터미널 1)
cd mcp_test
python vhno_mcp_server.py

# 2. 테스트 에이전트 실행 (터미널 2)
cd mcp_test
python vhno_agent.py
```

### 6. 배치 테스트 (agent_test_executor.py)
특정 날짜의 모든 차량 레코드를 일괄 처리하는 유틸리티입니다. 대규모 데이터셋에서 에이전트 성능을 테스트하는 데 유용합니다.

```bash
# 특정 날짜의 모든 레코드 처리 (순차 실행)
python agent_test_executor.py 2025-01-01
```

**주요 기능**:
- 메모리 효율성을 위한 500개 레코드 단위 배치 처리
- 진행률 추적을 통한 순차 실행
- `WORK_DATES` 기준으로 `t_iima_bbs_pctr` 테이블에서 데이터 읽기
- 성공/실패 건수 보고
- 각 레코드마다 고유한 요청 ID 생성
- 포그라운드에서 revision 워크플로우 실행 (동기)
- 상세한 로깅과 함께 예외 처리

## MCP 서버 (기본 모드)

### Tool1 MCP Server
- **서버 이름**: Tool1 MCP Server
- **포트**: 27312
- **프로토콜**: JSON-RPC 2.0 over HTTP
- **엔드포인트**: `http://127.0.0.1:27312/mcp/`

**사용 가능한 도구:**
1. **get_vehicle_spec_by_number**: 차량번호로 차량 사양 정보 조회
   - 매개변수: request_id (str), number (str) - 요청 ID 및 차량번호 (예: 강원39너3140)
   - 반환값: 차량 사양 정보를 포함한 자연어 문자열

### Tool2 MCP Server
- **서버 이름**: Tool2 MCP Server
- **포트**: 27322
- **프로토콜**: JSON-RPC 2.0 over HTTP
- **엔드포인트**: `http://127.0.0.1:27322/mcp/`
- **상태**: config/env.py에서 설정됨

**사용 가능한 도구:**
1. **search_vehicle_number_for_nearby_vehicles**: AI 기반 주변 차량번호 검색
   - 매개변수:
     - request_id (str) - 요청 ID
     - work_dates (str) - 작업 날짜 (예: 2025-08-01)
     - tolof_cd (str) - 사무소 코드
     - work_no (str) - 작업자 번호
     - vhcl_pros_no (str) - 처리 번호
     - **중요**: MCP 서버는 `is_front` 파라미터를 **지원하지 않음** (agent_mcp_client 래퍼에만 존재)
   - 반환값: 주변 차량번호를 포함한 자연어 문자열 (예: 강원39너3140)
   - **AI 기능**: CLIP 모델 이미지 유사도 분석 (임계값 0.95)
   - **성능**: GPU/CPU 자동 감지 및 최적화

### Tool3 MCP Server
- **서버 이름**: Tool3 MCP Server
- **포트**: 27332
- **프로토콜**: JSON-RPC 2.0 over HTTP
- **엔드포인트**: `http://127.0.0.1:27332/mcp/`
- **상태**: config/env.py에서 설정됨

**사용 가능한 도구:**
1. **search_vehicle_number_for_similar_vehicle**: AI 벡터 데이터베이스 기반 유사 차량번호 검색
   - 매개변수:
     - request_id (str) - 요청 ID
     - work_dates (str) - 작업 날짜 (예: 2025-08-01)
     - tolof_cd (str) - 사무소 코드
     - work_no (str) - 작업자 번호
     - vhcl_pros_no (str) - 처리 번호
     - is_front (bool) - 전면 이미지 여부 (MCP 서명에는 있지만 내부적으로 사용하지 않음)
   - 반환값: 유사 차량번호를 포함한 자연어 문자열 (예: 강원39너3140)
   - **AI 기능**: CLIP 기반 벡터 데이터베이스 유사도 검색

2. **search_vehicle_type_code_for_similar_vehicle**: 유사 차량의 차종 코드 검색
   - 매개변수:
     - request_id (str) - 요청 ID
     - work_dates (str) - 작업 날짜 (예: 2025-08-01)
     - tolof_cd (str) - 사무소 코드
     - work_no (str) - 작업자 번호
     - vhcl_pros_no (str) - 처리 번호
     - is_front (bool) - 전면 이미지 여부 (MCP 서명에는 있지만 내부적으로 사용하지 않음)
   - 반환값: 유사 차량의 차종 코드를 포함한 자연어 문자열
   - **AI 기능**: CLIP 기반 벡터 데이터베이스 유사도 검색

3. **create_vector_database**: 벡터 데이터베이스 생성 (현재 비활성화)
   - 매개변수: 없음
   - 반환값: 생성 상태 메시지
   - **기능**: 전체 차량 이미지 데이터베이스를 CLIP 벡터로 변환하여 인덱스 생성

### 응답 형식
자연어 메시지 형태의 실행 결과 포함 응답:
- **Tool1 성공**: `"The vehicle type code was found. It was '{code}'. And the execution result was '{result}'."`
- **Tool1 실패**: `"The vehicle type code was not found. And the execution result was '{result}'."`
- **Tool2 성공**: `"The search for the nearby vehicle was successful. the vehicle number was '{vhno}'. And the execution result was '{result}'."`
- **Tool2 실패**: `"The search for the nearby vehicle was failed. And the execution result was '{result}'."`  
- **Tool3 성공**: `"The search was successful. the vehicle number was '{vhno}'. And the execution result was '{result}'."`
- **Tool3 실패**: `"The search was failed. And the execution result was '{result}'."`

**실행 결과 코드**:
- `해당없음` - 데이터베이스에서 차량 발견 (정상)
- `보정완료` - AI 도구를 통한 성공적 차량 식별
- `보정불가` - 검색/조회 실패, 차량 미발견
- `임시번호판` - 임시번호판 감지 (예: "임46774")
- `면제차량` - 면제차량 감지 (군용, 외교, 응급)
- `시스템오류` - 시스템 오류 발생

### MCP 클라이언트 사용 예제

#### Tool1 차량 번호 조회
```python
from fastmcp import Client

async def main():
    client = Client("http://127.0.0.1:27312/mcp/")
    async with client:
        # 한국 차량번호로 조회
        result = await client.call_tool(
            "get_vehicle_spec_by_number",
            {"request_id": "req-123", "number": "강원10파3050"}
        )
        print(result)  # "The vehicle type code was found. It was '123'. And the execution result was 'not_applicable'."
```

#### Tool2 주변 차량 검색
```python
from fastmcp import Client

async def main():
    client = Client("http://127.0.0.1:27322/mcp/")
    async with client:
        # 주변 차량번호 검색
        result = await client.call_tool(
            "search_vehicle_number_for_nearby_vehicles",
            {
                "request_id": "req-456",
                "work_dates": "2025-01-01",
                "tolof_cd": "A001",
                "work_no": "W123",
                "vhcl_pros_no": "1234"
            }
        )
        print(result)  # "The search for the nearby vehicle was successful. the vehicle number was '경기34다3091'. And the execution result was 'complete'."
```

#### Tool3 유사 차량 검색 (벡터 데이터베이스)
```python
from fastmcp import Client

async def main():
    client = Client("http://127.0.0.1:27332/mcp/")
    async with client:
        # 벡터 데이터베이스 생성 (현재 비활성화)
        create_result = await client.call_tool("create_vector_database", {})
        print(f"벡터 DB 생성: {create_result}")

        # 유사 차량번호 검색
        result = await client.call_tool(
            "search_vehicle_number_for_similar_vehicle",
            {
                "request_id": "req-789",
                "work_dates": "2025-08-01",
                "tolof_cd": "01",
                "work_no": "001",
                "vhcl_pros_no": "3"
            }
        )
        print(result)  # "The search was successful. the vehicle number was '서울90어8908'. And the execution result was 'complete'."

        # 유사 차량의 차종 코드 검색
        type_result = await client.call_tool(
            "search_vehicle_type_code_for_similar_vehicle",
            {
                "request_id": "req-790",
                "work_dates": "2025-08-01",
                "tolof_cd": "01",
                "work_no": "001",
                "vhcl_pros_no": "3"
            }
        )
        print(type_result)  # "The search was successful. the vehicle type code was '5'. And the execution result was 'complete'."
```

### 싱글톤 에이전트 통합

**현재 설정**: 3개 MCP 서버 모두 설정됨 (Tool1, Tool2, Tool3)

```python
from agent_service import agent  # agent_service.py 또는 agent_service_claude.py (설정에 따라)
from config.enum_value import AgentExecState
import uuid

# 프로덕션 revision 메소드 (request_id 필요) - 단순화된 1단계 워크플로우
request_id = str(uuid.uuid4())
vhno, result, message = await agent.revision(
   request_id, work_dates="2025-01-01", tolof_cd="A001", work_no="W123",
   vhcl_pros_no=1234, vhno_front1="강원10파", vhno_back1="3050",
   vhno_front2="", vhno_back2=""
)

# 직접 채팅 메소드 (요청 추적)
request_id = str(uuid.uuid4())
response = await agent.chat(request_id, "차량번호 강원10파3050의 차종을 알려줘")

# 에이전트 상태: AGENT_START, AGENT_CHAT, TOOL_CALLING, AGENT_DONE_SUCCESS, AGENT_DONE_FAILED
# 모든 상태는 데이터베이스에 자동 추적됨
# 설정된 도구: Tool1 (차량 조회), Tool2 (주변 차량 검색), Tool3 (유사 차량 검색)

# 특수 차량 번호 테스트 예시:
# - 일반 차량: "강원17사6445"
# - 임시번호판: "임46774"
# - 군용 차량: "12 육 3456"
# - 응급 차량: "998가1234"
# - 외교 차량: "외교 123-456"
```

### 프롬프트 시스템

**현재 프로덕션** (`agent_prompt.py`):
- 직접 도구 호출 방식
- 각 도구별 개별 프롬프트 함수 제공:
  - `prompt_tool1()`: Tool1 차량번호 조회
  - `prompt_tool2()`: Tool2 주변 차량 검색
  - `prompt_tool3_vhno()`: Tool3 유사 차량번호 검색
  - `prompt_tool3_vhcls()`: Tool3 유사 차량 차종 검색
- 간소화된 JSON 응답: `{value, code}`
- MCP 클라이언트 래퍼(`agent_mcp_client.py`)와 함께 사용

## REST API 엔드포인트 (대안 모드)

### 1. GET /tool1/vehicle-spec/vhno/{vhno}
차량번호를 URL 경로에 포함하여 차종 정보를 조회합니다.

**요청:**
```
GET /tool1/vehicle-spec/vhno/12가3456
```

**응답:**
```json
{
  "vhno": "12가3456",
  "vhcls": "승용차",
  "found": true
}
```

**데이터베이스 조회:**
- `t_iima_vhcl_info01m1`과 `t_iima_vhcl_spcc_info01m1` 테이블 조인
- `PROS_VHNO`로 차량번호 매칭, `SYS_CAR_CLASS` 반환

### 2. GET /tool1/vehicle-spec/vhimg
Base64 인코딩된 이미지를 JSON body로 전송하여 차종을 조회합니다.

**요청:**
```json
{
  "vhimg": "data:image/jpeg;base64,/9j/4AAQSkZJRgABAQAAAQABAAD..."
}
```

**응답:**
```json
{
  "vhno": null,
  "vhcls": "1234",
  "found": true
}
```

**이미지 매칭 과정:**
1. Base64 이미지 데이터 디코딩
2. `t_iima_pctr_rrecg_img01p1` 테이블의 `VHCL_FRSD_PCTR_IMG` BLOB과 바이너리 비교
3. 정확히 일치하는 이미지 발견시 해당 `VHCL_PROS_NO` 값을 차종으로 반환

### 3. GET /tool1/health
API 서버 상태 확인

**응답:**
```json
{
  "status": "healthy"
}
```

### 4. GET /tool1/
API 정보 확인

**응답:**
```json
{
  "message": "Tool1 - Vehicle Specification API",
  "version": "1.0.0"
}
```

## Agent API 엔드포인트 (비동기 처리)

### POST /agent/revision - 비동기 차량 조회
새로운 비동기 처리 방식으로 즉시 응답을 제공하고 백그라운드에서 실제 작업을 수행합니다.

**요청:**
```bash
curl -X POST "http://127.0.0.1:27301/agent/revision" \
  -H "Content-Type: application/json" \
  -d '{
    "work_dates": "2025-01-01",
    "tolof_cd": "A001",
    "work_no": "W123",
    "vhcl_pros_no": 1234,
    "vhno_front1": "강원10파",
    "vhno_back1": "3050",
    "vhno_front2": "",
    "vhno_back2": ""
  }'
```

**즉시 응답 (202 ACCEPTED):**
```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "accepted",
  "message": "차량 조회 요청이 접수되었습니다. 백그라운드에서 처리 중입니다."
}
```

### GET /agent/revision/{request_id}/status - 처리 상태 확인
요청 ID로 처리 상태를 확인할 수 있습니다.

**요청:**
```bash
curl "http://127.0.0.1:27301/agent/revision/550e8400-e29b-41d4-a716-446655440000/status"
```

**응답:**
```json
{
  "request_id": "550e8400-e29b-41d4-a716-446655440000",
  "status": "processing",
  "message": "요청이 처리 중입니다. 결과는 로그에서 확인하실 수 있습니다."
}
```

### GET /agent/health - Agent 서버 상태 확인

**응답:**
```json
{
  "status": "healthy"
}
```

**백그라운드 처리 결과 확인:**
실제 차량 조회 결과는 시스템 로그에서 확인할 수 있습니다:
```
/var/log/vhno/vhno_system.log
```

로그 예시:
```
Background task started for request_id: 550e8400-e29b-41d4-a716-446655440000
Background task completed for request_id: 550e8400-e29b-41d4-a716-446655440000 - vhno: 강원10파3050, vhcls: 123, process_code: success
```

## 응답 모델

### VehicleSpecResponse
```json
{
  "vhno": "string | null",    // 차량번호 (번호 조회시에만 포함)
  "vhcls": "string | null",   // 차종/차량분류번호
  "found": boolean            // 조회 성공 여부
}
```

### VehicleImageRequest
```json
{
  "vhimg": "string"          // Base64 인코딩된 이미지 데이터
}
```

### VehicleRevisionRequest (Agent API)
```json
{
  "work_dates": "string",    // 작업 날짜
  "tolof_cd": "string",      // 위반 코드
  "work_no": "string",       // 작업 번호
  "vhcl_pros_no": integer,   // 차량 기소 번호
  "vhno_front1": "string",   // 차량번호 앞부분 1
  "vhno_back1": "string",    // 차량번호 뒷부분 1
  "vhno_front2": "string",   // 차량번호 앞부분 2 (선택)
  "vhno_back2": "string"     // 차량번호 뒷부분 2 (선택)
}
```

### VehicleRevisionResponse (Agent API)
```json
{
  "request_id": "string",    // 요청 고유 ID
  "status": "string",        // 요청 상태 ("accepted", "processing", "completed", etc.)
  "message": "string"        // 상태 메시지
}
```

## 데이터베이스 연결

- **데이터베이스**: MySQL/MariaDB
- **기본 설정**: 127.0.0.1:3301/scion
- **라이브러리**: pandas + SQLAlchemy + PyMySQL
- **연결 풀**: 기본 10개, 최대 30개 연결

## 로깅

### Access Log
모든 API 요청/응답은 access log에 기록됩니다:
- 클라이언트 IP, HTTP 메소드, URL
- 요청/응답 시간, 상태 코드
- 에러 발생시 에러 상세 정보

### System Log  
시스템 동작이 system log에 기록됩니다:
- 서버 시작/종료 정보
- 데이터베이스 조회 결과
- 이미지 처리 상태
- 각종 에러 및 예외 상황

**로그 위치**: `/var/log/vhno/vhno_tools1_*.log`

## 에이전트 실행 모니터링

### 상태 추적 시스템
에이전트의 모든 실행 단계가 데이터베이스에 실시간으로 기록됩니다:

**에이전트 상태 (AgentExecState)**:
- `AGENT_START`: 에이전트 작업 시작
- `AGENT_CHAT`: LLM과의 채팅 단계  
- `TOOL_CALLING`: MCP 도구 호출 단계
- `AGENT_DONE`: 작업 완료

### 프로세스 추적
- **Request ID**: 각 요청마다 고유한 UUID 생성
- **Process ID**: 요청 내 각 처리 단계별 순차적 ID
- **State Transitions**: 상태 변경 시점과 소요 시간 추적
- **Tool Execution**: 각 도구 호출의 입력값/출력값 기록

### 데이터베이스 추적 테이블
- `b_agent_exec_history`: 에이전트 실행 상태 및 메타데이터
- 도구 실행 히스토리: 모든 MCP 도구 호출 내역
- 요청-응답 매칭: 완전한 실행 체인 추적

### 모니터링 활용
```sql
-- 특정 요청의 실행 이력 조회
SELECT * FROM b_agent_exec_history WHERE RGST_ID = 'your-request-id' ORDER BY STAT_PROS_ID;

-- 에이전트 성능 분석
SELECT STAT_VAL, COUNT(*), AVG(처리시간) FROM b_agent_exec_history GROUP BY STAT_VAL;
```

## 오류 처리

- **400**: 잘못된 요청 (차량번호 또는 이미지 데이터 누락)
- **404**: 데이터 없음  
- **500**: 서버 오류

## 상태 코드

- **GET 요청**: 200 OK

## 개발 도구

### Tool1 (차량 번호/이미지 조회)
- **MCP 서버**: http://127.0.0.1:27312/mcp/ (JSON-RPC 2.0)
- **API 문서**: http://127.0.0.1:27311/docs (Swagger UI, REST 모드)
- **API 스키마**: http://127.0.0.1:27311/redoc (ReDoc, REST 모드)

### Tool2 (주변 차량 검색)
- **MCP 서버**: http://127.0.0.1:27322/mcp/ (JSON-RPC 2.0)
- **API 문서**: http://127.0.0.1:27321/docs (Swagger UI, REST 모드)
- **API 스키마**: http://127.0.0.1:27321/redoc (ReDoc, REST 모드)

### Tool3 (유사 차량 검색)
- **MCP 서버**: http://127.0.0.1:27332/mcp/ (JSON-RPC 2.0)
- **API 문서**: http://127.0.0.1:27331/docs (Swagger UI, REST 모드)
- **API 스키마**: http://127.0.0.1:27331/redoc (ReDoc, REST 모드)

### Agent FastAPI 서버
- **에이전트 REST API**: http://127.0.0.1:27301/ (싱글톤 에이전트 서비스)
- **API 문서**: http://127.0.0.1:27301/docs (Swagger UI)

### 모델 관리 도구
- **Ollama 모델 내보내기**: `util/export_ollama_model.py` - 시스템 간 모델 전송 지원

### 주요 엔드포인트
- `POST /agent/revision` - 비동기 차량 조회 워크플로우 (즉시 202 응답)
- `GET /agent/revision/{request_id}/status` - 처리 상태 확인
- `GET /agent/health` - 서버 상태 확인

## 기술 스택

### 웹 프레임워크
- `fastmcp`: MCP 서버 프레임워크 (기본)
- `fastapi`: REST API 프레임워크 (대안)
- `uvicorn`: ASGI 서버
- `pydantic`: 데이터 검증
- `ollama`: AI 언어모델 통합 (한국어 지원)
- `anthropic`: Claude API 통합 (영어/한국어 지원)

### 데이터베이스
- `pandas`: 데이터 처리
- `sqlalchemy`: ORM
- `pymysql`: MySQL 드라이버
- `cryptography`: MySQL 인증 지원

### AI/ML 이미지 처리
- `torch`: PyTorch 딥러닝 프레임워크
- `transformers`: Hugging Face 모델 라이브러리 (CLIP)
- `pillow`: 이미지 처리 및 전처리
- `base64`: 이미지 인코딩/디코딩
- CLIP 기반 이미지 임베딩 + 바이너리 비교 두 방식 지원

## AI 기반 이미지 유사도 분석

### VehicleSimilarityChecker 서비스 (CLIP 기반)

```python
from cv.similarity_checker import ImageSimilarityChecker

# CLIP 모델 초기화 (GPU/CPU 자동 감지)
checker = ImageSimilarityChecker()

# 이미지 유사도 분석
is_same, similarity = checker.is_same_vehicle(image1_bytes, image2_bytes, threshold=0.95)
print(f"유사도: {similarity:.3f}, 동일 차량: {is_same}")
```

### 고급 차량 재식별 시스템 (FastReID + OpenVINO)

```python
# 1. OpenVINO 기반 차량 검출
from cv.black_vehicle_detector import VehicleDetector

detector = VehicleDetector(
    model_path="models/openvino/vehicle-detection-0200.xml",
    confidence_threshold=0.5
)
image = cv2.imread("traffic.jpg")
detections = detector.detect(image)

# 2. FastReID 임베딩 추출
from cv.reid_embedder import ReIDEmbedder

embedder = ReIDEmbedder(
    config_file="configs/vehicle_reid.yaml",
    weights_file="models/fastreid_vehicle.pth",
    device="cpu"  # or "cuda"
)

for det in detections:
    vehicle_crop = detector.crop_vehicle(image, det['bbox'])
    embedding = embedder.embed(vehicle_crop)

# 3. 벡터 데이터베이스 검색 (혼동 문자 보정 포함)
from cv.black_vector_db import BlackVectorDatabase

vector_db = BlackVectorDatabase.get_db(name="vehicle_reid")
vector_db.add_vector(embedding, metadata={"vhno": "강원39너3140"})

# OCR 오류 자동 보정 (예: 0↔O, 서↔셔)
results = vector_db.search(query_embedding, top_k=5, threshold=0.85)
```

### 주요 특징
#### CLIP 기반 (기존)
- **모델**: `openai/clip-vit-base-patch32`
- **GPU 지원**: CUDA 자동 감지 및 활용
- **유사도 임계값**: 환경 변수로 설정 가능 (`tool2_similarity_threshold=0.95`)
- **성능 최적화**: L2 정규화 + 코사인 유사도 계산

#### FastReID 기반 (고급)
- **차량 검출**: OpenVINO vehicle-detection-0200 모델
- **재식별 임베딩**: FastReID 커스텀 모델 지원
- **벡터 검색**: FAISS 인덱스 기반 고속 검색
- **OCR 보정**: 한글 번호판 혼동 문자 매핑 (0/O, 1/I, 서/셔 등)
- **하드웨어 가속**: AUTO 디바이스 선택 (CPU/GPU 자동)
- **Top-K 검색**: 상위 N개 유사 차량 반환

### Tool3 - 이미지 유사도 검색 (tool3_fastapi.py)
```bash
# Tool3 REST API 서버 실행 (포트 27331)
uvicorn tool3_fastapi:app --host 0.0.0.0 --port 27331 --reload
```

**주요 엔드포인트:**
- `POST /tool3/vehicle-spec`: 종합 차량 데이터 조회
- `POST /tool3/vehicle-image`: 벡터 데이터베이스 구축
- `POST /tool3/image-search`: AI 기반 이미지 유사도 검색

### 추가 AI 기능 (database_service.py)
- 고도화된 AI/ML 기반 차량 이미지 처리
- CLIP 모델 기반 이미지 임베딩
- FAISS 벡터 데이터베이스 검색 (선택사항)

### 벡터 데이터베이스 시스템
- **vector_db.py**: 기본 벡터 데이터베이스 인터페이스
- **vector_db_manager.py**: VehicleSimilarityChecker 클래스 관리
- **vehicle_image_similarity_checker.py**: CLIP 기반 이미지 유사도 검사

### 유틸리티 모듈 (util/)
- **db_utils.py**: 데이터베이스 연결 관리 (싱글톤 패턴)
- **str_utils.py**: JSON 직렬화/역직렬화 (`obj_to_json`, `json_to_dict`) + 차량번호 검증
- **log_utils.py**: 듀얼 로깅 시스템 (시스템 로그 + 액세스 로그)
- **file_utils.py**: 파일 입출력 유틸리티
- **date_utils.py**: 날짜 처리 유틸리티
- **thread_utils.py**: 스레드 관리 유틸리티
- **vector_utils.py**: 벡터 연산 지원
- **export_ollama_model.py**: Ollama 모델 내보내기 도구

### CV 모듈 (cv/)
- **simple_vector_db.py**: CLIP 기반 벡터 데이터베이스 (FAISS)
- **black_vector_db.py**: FastReID 기반 고급 재식별 벡터 DB (혼동 문자 매핑)
- **vector_db.py**: 벡터 데이터베이스 추상 인터페이스
- **vector_db_manager.py**: 벡터 DB 매니저 (백그라운드 처리)
- **similarity_checker.py**: 이미지 유사도 체커 추상 인터페이스
- **simple_similarity_checker.py**: CLIP 기반 유사도 구현
- **black_vehicle_detector.py**: OpenVINO 차량 객체 검출기
- **reid_embedder.py**: FastReID 임베딩 추출기 (독립 실행 가능)

## 서비스 구성

### Tool1 - 차량 번호/이미지 조회 (기본)
- **MCP 서버**: AI 에이전트와 연동을 위한 도구 제공
- **REST API**: 전통적인 HTTP API 엔드포인트
- **차량번호 조회**: 빠른 SQL 조인 기반 차종 정보 검색
- **이미지 매칭**: 바이너리 비교 방식의 정확한 이미지 매칭

### Tool2 - 주변 차량 검색 (작업 기반)
- **MCP 서버**: AI 에이전트와 연동을 위한 주변 차량 검색 도구
- **작업 메타데이터 기반**: work_dates, tolof_cd, work_no, vhcl_pros_no를 활용한 컨텍스트 검색
- **주변 차량 매칭**: 작업 정보와 연관된 주변 차량번호 검색
- **상태**: config/env.py에서 설정됨

### Tool3 - 유사 차량 검색
- **MCP 서버**: AI 에이전트와 연동을 위한 유사 차량 검색 도구
- **AI 벡터 데이터베이스**: CLIP 기반 이미지 유사도 검색
- **차량번호 및 차종 검색**: 유사 차량의 번호와 차종 코드 조회 지원
- **상태**: config/env.py에서 설정됨

### Agent Service - AI 대화형 인터페이스
- **Ollama 통합**: 대화형 AI를 통한 자연어 차량 정보 조회 (현재: DeepSeek R1 모델)
- **MCP 클라이언트**: 도구 기반 AI 에이전트 상호작용 (Tool1, Tool2, Tool3 설정됨)
- **멀티모달 지원**: 텍스트와 이미지를 동시에 처리
- **이중 에이전트**: Ollama 또는 Claude Sonnet 4 선택 가능 (설정 기반)

## 핵심 특징

### 🚀 **향상된 AI 워크플로우**
- **함수 기반 프롬프트**: `agent_prompt.py`의 `prompt_vhno()`, `prompt_vhcls()` 함수로 작업별 명확한 도구 호출
- **조건부 도구 선택**: target_class_cd에 따라 Tool2 또는 Tool3 자동 선택
- **MCP 클라이언트 래퍼**: `agent_mcp_client.py`로 MCP 통신 추상화
- **스마트 차량 검증**: 임시번호판, 군용차량, 외교차량, 응급차량 자동 감지
- **구조화된 JSON 응답**: 각 프롬프트 함수가 명확한 응답 형식 정의
- **실행 결과 표준화**: 6가지 표준화된 결과 코드로 정확한 상태 추적

### 🔧 **프로덕션 시스템**
- **MCP 서버**: Tool2, Tool3 활성화 (Tool1은 주석 처리, 필요시 재활성화 가능)
- **서버 모드 지원**: uvicorn 기반 프로덕션 서버 구성
- **비동기 백그라운드 처리**: FastAPI BackgroundTasks를 활용한 즉시 응답
- **고급 실행 추적**: UUID 기반 요청 추적, 프로세스 ID 및 상태별 세분화된 감사 추적
- **현재 프롬프트**: `agent_prompt.py` (함수 기반 프롬프트: vehicle number 검색, type code 검색)
- **배치 처리 지원**: `agent_test_executor.py`를 통한 일자별 대량 레코드 처리 기능
- **MCP 통합 방식**: `direct_mcp_call = False` (`agent_mcp_client` 래퍼 사용)
- **독립 테스트 환경**: `mcp_test/` 디렉토리의 독립 실행형 MCP 서버 및 에이전트

### 🤖 **AI 기술 스택**
- **3단계 AI 파이프라인**:
  1. OpenVINO 차량 검출 → 2. FastReID 임베딩 추출 → 3. FAISS 벡터 검색
- **이중 유사도 시스템**: CLIP (일반 용도) + FastReID (정밀 재식별)
- **다중 AI 모델 지원**: Ollama (현재: `kimjk/llama3.2-korean:latest`, 대안: `MFDoom/deepseek-r1-tool-calling:7b`) 및 Claude Sonnet 4 모델로 한국어/영어 차량번호 처리 최적화
- **GPU/CPU 최적화**: 자동 디바이스 감지로 최적 성능 달성 (OpenVINO AUTO 모드)
- **벡터 데이터베이스**: FAISS 기반 고성능 이미지 유사도 검색
- **한국어 특화**: llama3.2-korean 모델로 한국어 차량번호 및 명령 처리 최적화
- **OCR 오류 보정**: 한글 번호판 혼동 문자 자동 매핑 시스템

### 🏗️ **아키텍처 특징**
- **싱글톤 아키텍처**: 자동 초기화 및 리소스 관리를 통한 안정적인 에이전트 서비스
- **하이브리드 이미지 처리**: 바이너리 비교 + CLIP AI 분석 두 방식 병행 지원
- **표준 프로토콜**: JSON-RPC 2.0 기반 MCP 표준 준수로 다양한 AI 시스템과 호환
- **FastAPI 통합**: Tool과 Agent 모든 서비스를 REST API로 접근 가능

### 📊 **모니터링 & 추적**
- **실시간 상태 추적**: 에이전트 실행의 모든 단계를 데이터베이스에 실시간 기록
- **향상된 로깅 시스템**: 듀얼 로깅 아키텍처 (시스템 로그 + 액세스 로그)
- **일관된 응답 형식**: 표준화된 자연어 응답으로 AI 에이전트 통합 최적화
- **설정 가능한 AI 임계값**: 유사도 임계값 조정으로 다양한 사용 사례 대응

## 중요 구현 참고사항

### 도구 파라미터 주의사항
- **Tool2**: MCP 서버는 `is_front` 파라미터를 **지원하지 않음**
  - `agent_mcp_client.py` 래퍼에는 파라미터가 존재하지만 MCP 서버가 거부함
  - **직접 MCP 호출 시**: `is_front` 포함하지 말 것 (호출 실패)
  - **래퍼 사용 시**: 파라미터가 있지만 MCP 서버에서 에러 발생 가능
- **Tool3**: `is_front` 파라미터가 **있지만 내부적으로 사용하지 않음**
  - MCP 서명에는 포함되어 있으나 실제 서비스 로직에서 무시됨

### MCP 서버 설정 상태
현재 프로덕션 설정 (`config/env.py`):
```python
mcp_servers = {
    # "tool1": "http://127.0.0.1:27312/mcp/",  # 주석 처리됨
    "tool2": "http://127.0.0.1:27322/mcp/",
    "tool3": "http://127.0.0.1:27332/mcp/",
}
```
Tool2와 Tool3 MCP 서버가 활성화되어 있으며, Tool1은 필요시 주석 해제하여 재활성화 가능합니다.

### 프롬프트 모듈 구조
- **현재 사용**: `agent_prompt.py` (함수 기반 프롬프트 방식)
  - `prompt_vhno()`: 차량번호 검색 워크플로우 (조건부 Tool2/Tool3 선택)
  - `prompt_vhcls()`: 차종 코드 검색 워크플로우 (Tool3 사용)
- **MCP 래퍼**: `agent_mcp_client.py` (MCP 통신 추상화 레이어)
- 각 함수는 완전한 작업 지시사항과 JSON 응답 형식을 포함

### AI 모델 전환
`config/env.py`에서:
```python
# Ollama 모델 선택
agent_model = "kimjk/llama3.2-korean:latest"  # 현재
# agent_model = "MFDoom/deepseek-r1-tool-calling:7b"  # 대안

# Claude Sonnet 4 사용
# use_claude_code = True  # ANTHROPIC_API_KEY 필요
use_claude_code = False  # 현재 (Ollama 사용)

# MCP 통합 방식
direct_mcp_call = False  # 기본값 (agent_mcp_client 래퍼 사용)
```