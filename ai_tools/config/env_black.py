# Global
app_name = 'vhno'
module_name = ''  # tool#_main.py 에서 실행시 설정

# DB Connection
db_host = "127.0.0.1:3301"
db_username = "scion"
db_password = "scion1234"
db_database = "scion"

# Server Port
agent_rest_port = 27301
tool1_rest_port = 27311
tool1_mcp_port = 27312
tool2_rest_port = 27321
tool2_mcp_port = 27322
tool3_rest_port = 27331
tool3_mcp_port = 27332

# AI Agent
# use_claude_code: bool = True
use_claude_code: bool = False

# direct_mcp_call: bool = True
direct_mcp_call: bool = False

agent_temperature = 0.1
# agent_model = "MFDoom/deepseek-r1-tool-calling:7b"
agent_model = "kimjk/llama3.2-korean:latest"
# agent_model = "llama3.2:3b"

mcp_servers = {
    # "tool1": f"http://127.0.0.1:{tool1_mcp_port}/mcp/",
    "tool2": f"http://127.0.0.1:{tool2_mcp_port}/mcp/",
    "tool3": f"http://127.0.0.1:{tool3_mcp_port}/mcp/",
}
mcp_tool_calling_max = 8

# MCP Tools
tool2_similarity_threshold = 0.95
tool3_search_count = 5

# Log
slog_enable: bool = True
alog_enable: bool = True

# H100 GPU Optimization Settings
ollama_h100_config = {
    "num_ctx": 8192,           # 컨텍스트 윈도우
    "num_batch": 512,          # 배치 크기 (H100 최적화)
    "num_gpu": 999,            # 모든 레이어를 GPU에
    "num_thread": 8,           # CPU 스레드
    "repeat_penalty": 1.1,
}

# Performance logging
enable_performance_logging: bool = True

