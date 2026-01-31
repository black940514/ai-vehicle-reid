import os
from typing import Dict, Any

import anthropic
import fastmcp

import agent_prompt
import database_service
from config import env
from config.enum_value import AgentExecState
from util import log_utils, str_utils


class ClaudeAgent:
    def __init__(self):
        self.model = "claude-sonnet-4-20250514"  # Use Claude Sonnet 4
        self.mcp_clients: list[fastmcp.Client] = {}
        self.tools: Dict[str, Any] = {}
        self.client: anthropic.Anthropic = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
        self.run_init = False

    async def init_agent(self) -> bool:
        if self.run_init:
            return True
        else:
            self.run_init = True

        log_utils.write_slog(f"** Starting AI Agent with Claude {self.model} and MCP Integration")
        log_utils.write_slog("")
        log_utils.write_slog("** Initializing AI Agent...")

        for mcp_server_name, mcp_server_url in env.mcp_servers.items():
            add_success: bool = await self.add_mcp_server(mcp_server_name, mcp_server_url)
            if not add_success:
                log_utils.write_slog(f"*** Failed to connect to MCP server: {mcp_server_name}:{mcp_server_url}")
                return False

            log_utils.write_slog("** Successfully connected to all MCP servers!")

            # Show available tools
            log_utils.write_slog("** Available tools:")
            tools = self.list_available_tools()
            for tool_name, tool_info in tools.items():
                # log_utils.write_slog(f"  - {tool_name}: {tool_info['description'].splitlines()[0]}")
                log_utils.write_slog(f"  - {tool_name}: {tool_info['description']}")
        return True

    async def add_mcp_server(self, mcp_server_name: str, mcp_server_url: str) -> bool:
        """Add an MCP server as a tool provider"""
        try:
            mcp_client: fastmcp.Client = fastmcp.Client(mcp_server_url)

            async with mcp_client:
                tools = await mcp_client.list_tools()

                for tool in tools:
                    claude_tool_info = {
                        "name": f"{mcp_server_name}_{tool.name}",
                        "description": tool.description,
                        "input_schema": tool.inputSchema
                    }
                    self.tools[f"{mcp_server_name}_{tool.name}"] = {
                        "claude_tool_info": claude_tool_info,
                        "mcp_server": mcp_server_name,
                        "mcp_function_name": tool.name,
                        "mcp_client": mcp_client
                    }
                return True
        except Exception as e:
            log_utils.write_slog(f"Task failed to add mcp_server: {mcp_server_url} - Error: {str(e)}")
            log_utils.write_slog_trace(e)
            return False

    async def execute_tool_call(self, tool_call: Dict[str, Any]) -> str:
        tool_entire_name = tool_call["function"]["name"]
        if tool_entire_name not in self.tools:
            return f"Error: Tool {tool_entire_name} not found"
        tool_info = self.tools[tool_entire_name]

        mcp_client = tool_info["mcp_client"]
        mcp_function_name = tool_info["mcp_function_name"]
        mcp_function_arguments = tool_call["function"]["arguments"]

        async with mcp_client:
            result: fastmcp.client.client.CallToolResult = await mcp_client.call_tool(mcp_function_name, mcp_function_arguments)

            if result and not result.is_error:
                return result.data
            else:
                return f"Error: {result.content}"

    async def chat(self, request_id: str, process_id: int, prompt: str) -> (str, int):
        """Chat with the agent using available tools"""
        chat_init: bool = await self.init_agent()
        if not chat_init:
            return None, -1

        # init request_messages
        request_messages = [{"role": "user", "content": prompt}]

        # Convert tools to Claude format
        claude_tools = [tool_info["claude_tool_info"] for tool_info in self.tools.values()]

        try:
            log_utils.write_slog(f"New Chat Start!! '{request_id}':{process_id}")
            log_utils.write_slog(f"-> prompt: \n{prompt}")
            log_utils.write_slog("")

            # db history: agent history update
            database_service.update_agent_exec_history_result(request_id, process_id, AgentExecState.AGENT_CHAT)

            response = self.client.messages.create(
                model=self.model,
                max_tokens=4000,
                messages=request_messages,
                tools=claude_tools
            )

            # db history: tool history insert
            database_service.insert_tool_exec_history(
                request_id=request_id, process_id=process_id, tool_number="Agent", tool_name="agent_chat_with_prompt",
                input_value=None, output_value=str_utils.obj_to_json({
                    "content": [block.text if hasattr(block, 'text') else str(block) for block in response.content]
                })
            )

            # Handle tool calls
            tool_calling_count: int = 0
            while response.stop_reason == "tool_use":
                tool_calling_count = tool_calling_count + 1

                if tool_calling_count >= env.mcp_tool_calling_max:
                    # maximum tool_callings
                    return None, process_id

                # Add assistant message to conversation
                assistant_content = []
                tool_results = []

                for content_block in response.content:
                    if content_block.type == "text":
                        assistant_content.append({"type": "text", "text": content_block.text})
                        log_utils.write_slog(f"-- [{process_id}] chat response: '{content_block.text}'")
                    elif content_block.type == "tool_use":
                        assistant_content.append({
                            "type": "tool_use",
                            "id": content_block.id,
                            "name": content_block.name,
                            "input": content_block.input
                        })

                        process_id = process_id + 1
                        tool_number = content_block.name[:5]
                        tool_name = content_block.name
                        tool_arguments = content_block.input
                        log_utils.write_slog(f"     -- tool [{process_id}]: '{tool_name}' with '{tool_arguments}'")

                        # db history: agent history update
                        database_service.update_agent_exec_history_result(request_id, process_id, AgentExecState.TOOL_CALLING)

                        # Execute tool call
                        tool_call = {
                            "function": {
                                "name": content_block.name,
                                "arguments": content_block.input
                            }
                        }
                        result = await self.execute_tool_call(tool_call)

                        # db history: tool history insert
                        database_service.insert_tool_exec_history(
                            request_id=request_id, process_id=process_id, tool_number=tool_number, tool_name=tool_name,
                            input_value=str_utils.obj_to_json(tool_arguments), output_value=result
                        )

                        log_utils.write_slog(f"     -- tool [{process_id}]: '{tool_name}' with '{tool_arguments}' -> '{result}'")

                        # Add tool result
                        tool_results.append({
                            "type": "tool_result",
                            "tool_use_id": content_block.id,
                            "content": result
                        })

                # Add assistant message with tool calls
                request_messages.append({
                    "role": "assistant",
                    "content": assistant_content
                })

                # Add tool results
                if tool_results:
                    request_messages.append({
                        "role": "user",
                        "content": tool_results
                    })

                # Get final response after tool execution
                process_id = process_id + 1
                log_utils.write_slog(f"   [{process_id}] with tools result, agent chat again.")

                # db history: agent history update
                database_service.update_agent_exec_history_result(request_id, process_id, AgentExecState.AGENT_CHAT)

                response = self.client.messages.create(
                    model=self.model,
                    max_tokens=4000,
                    messages=request_messages,
                    tools=claude_tools
                )

                # db history: tool history insert
                database_service.insert_tool_exec_history(
                    request_id=request_id, process_id=process_id, tool_number="Agent", tool_name="agent_chat_with_tool_results",
                    input_value=None, output_value=str_utils.obj_to_json({
                        "content": [block.text if hasattr(block, 'text') else str(block) for block in response.content]
                    })
                )

                log_utils.write_slog("")
                for content_block in response.content:
                    if content_block.type == "text":
                        log_utils.write_slog(f"-- [{process_id}] chat response: '{content_block.text}'")
                log_utils.write_slog("")

            log_utils.write_slog(f"   tool_exists : **!! None !!** ")

            # Extract final text response
            final_response = ""
            for content_block in response.content:
                if content_block.type == "text":
                    final_response += content_block.text

            return final_response, process_id

        except Exception as e:
            log_utils.write_slog(f"Task failed for request_id: {request_id} - Error: {str(e)}")
            log_utils.write_slog_trace(e)
            return None, process_id

    def list_available_tools(self) -> Dict[str, Any]:
        """List all available tools and their descriptions"""
        tool_list = {}
        for tool_name, tool_info in self.tools.items():
            tool_list[tool_name] = {
                "description": tool_info["claude_tool_info"]["description"],
                "mcp_server": tool_info["mcp_server"],
                "parameters": tool_info["claude_tool_info"]["input_schema"]
            }
        return tool_list

    async def revision(self, request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: int, vhno_front1: str, vhno_back1: str, vhno_front2: str, vhno_back2: str,
                       target_class_cd: str = None) \
            -> (str, str, str, str):
        vhno_front: str = None
        vhno_back: str = None
        vhno: str = None
        vhcls1: str = None
        vhcls2: str = None
        result: str = None

        try:
            prompt = agent_prompt.prompt(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no, vhno_front1, vhno_back1, vhno_front2, vhno_back2)
            process_id: int = 100

            # db history: agent history insert
            database_service.insert_agent_exec_history(request_id, process_id, AgentExecState.AGENT_START, work_dates, tolof_cd, work_no, vhcl_pros_no, vhno_front1, vhno_back1, vhno_front2,
                                                       vhno_back2, prompt, target_class_cd)

            response, process_id = await self.chat(request_id, process_id, prompt)
            if not response:
                status: AgentExecState = AgentExecState.AGENT_DONE_FAILED
                result = 'R9'
            else:
                log_utils.write_slog(response)
                log_utils.write_slog("")
                log_utils.write_slog("=" * 80)
                log_utils.write_slog("")

                response_dict = str_utils.json_to_dict(response)
                vhno_front = response_dict.get("vehicle_number_front") if response_dict.get("vehicle_number_front") != '0' else None
                vhno_back = response_dict.get("vehicle_number_back") if response_dict.get("vehicle_number_back") != '0' else None
                vhno = response_dict.get("vehicle_number") if response_dict.get("vehicle_number") != '0' else None
                vhcls1 = response_dict.get("vehicle_type_code1") if response_dict.get("vehicle_type_code1") != '0' else None
                vhcls2 = response_dict.get("vehicle_type_code2") if response_dict.get("vehicle_type_code2") != '0' else None
                # result = response_dict.get("result")
                result = 'R1'
                status: AgentExecState = AgentExecState.AGENT_DONE_SUCCESS

            # db history: agent history update
            database_service.update_agent_exec_history_result(request_id, process_id, status,
                                                              vhno, vhno_front, vhno_back,
                                                              vhcls1, vhcls2, result)

            log_utils.write_slog(f"chat result: vhno='{vhno}/{vhno_front}/{vhno_back}', vhcls1='{vhcls1}', vhcls2='{vhcls2}', revision_result='{result}'")
            return vhno, vhcls1, vhcls2, result

        except Exception as e:
            log_utils.write_slog(f"Task failed for request_id: {request_id} - Error: {str(e)}")
            log_utils.write_slog_trace(e)

            return None, None, None, 'R9'


agent = ClaudeAgent()
