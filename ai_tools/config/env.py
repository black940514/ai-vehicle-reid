# Global
app_name = 'vhno'
module_name = ''  # tool#_main.py 에서 실행시 설정

# DB Connection (configure your own)
db_host = "127.0.0.1:3306"
db_username = "your_username"
db_password = "your_password"
db_database = "your_database"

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
