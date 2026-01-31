from typing import Dict, Any

import fastmcp
import ollama
from ollama import ChatResponse

import agent_mcp_client
import agent_prompt
import database_service
from config import env
from config.enum_value import AgentExecState
from util import log_utils, str_utils, tool_utils


class OllamaAgent:
    def __init__(self):
        self.model = env.agent_model
        self.mcp_clients: list[fastmcp.Client] = {}
        self.tools: Dict[str, Any] = {}
        self.client: ollama.Client = ollama.Client()
        self.run_init = False

    async def init_agent(self) -> bool:
        if self.run_init:
            return True
        else:
            self.run_init = True

        log_utils.write_slog(f"** Starting AI Agent with Ollama {env.agent_model} and MCP Integration")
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
                log_utils.write_slog(f"  - {tool_name}: {tool_info['description'].splitlines()[0]}")

        # System prompt
        # if agent_prompt.system_prompt:
        #     request_messages.append({"role": "system", "content": agent_prompt.system_prompt})

        return True

    async def add_mcp_server(self, mcp_server_name: str, mcp_server_url: str) -> bool:
        """Add an MCP server as a tool provider"""
        try:
            mcp_client: fastmcp.Client = fastmcp.Client(mcp_server_url)

            async with mcp_client:
                tools = await mcp_client.list_tools()

                for tool in tools:
                    ollama_tool_info = {
                        "type": "function",
                        "function": {
                            "name": f"{mcp_server_name}_{tool.name}",
                            "description": tool.description,
                            "parameters": tool.inputSchema
                        }
                    }
                    self.tools[f"{mcp_server_name}_{tool.name}"] = {
                        "ollama_tool_info": ollama_tool_info,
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

        # Convert tools to Ollama format
        mcp_tools = [tool_info["ollama_tool_info"] for tool_info in self.tools.values()]

        try:
            log_utils.write_slog(f"New Chat Start!! '{request_id}':{process_id}")
            log_utils.write_slog(f"-> prompt: \n{prompt}")
            log_utils.write_slog("")

            # db history: agent history update
            database_service.update_agent_exec_history_result(request_id, process_id, AgentExecState.AGENT_CHAT)

            response: ChatResponse = self.client.chat(
                model=self.model,
                messages=request_messages,
                format="json",
                tools=mcp_tools,
                options={"temperature": env.agent_temperature}
            )

            # db history: tool history insert
            database_service.insert_tool_exec_history(
                request_id=request_id, process_id=process_id, tool_number="Agent", tool_name="agent_chat_with_prompt",
                input_value=None, output_value=str_utils.obj_to_json(response['message'])
            )

            tool_exists = ('message' in response) and ('tool_calls' in response['message'])
            log_utils.write_slog("")
            log_utils.write_slog(f"-- [{process_id}] chat response: '{response['message']}'")
            log_utils.write_slog("")

            # Handle tool calls
            tool_calling_count: int = 0
            # while tool_exists:
            if tool_exists:
                tool_calling_count = tool_calling_count + 1
                tool_calls = response['message']['tool_calls']
                log_utils.write_slog(f"   tool_exists : count# {len(tool_calls)} ")

                if tool_calling_count >= env.mcp_tool_calling_max:
                    # maximum tool_callings
                    return None, process_id

                # Execute tool calls
                for tool_call in tool_calls:
                    process_id = process_id + 1
                    tool_number = tool_call["function"]["name"][:5]
                    tool_name = tool_call["function"]["name"]
                    tool_arguments = tool_call["function"]["arguments"]
                    log_utils.write_slog(f"     -- tool [{process_id}]: '{tool_name}' with '{tool_arguments}'")

                    # db history: agent history update
                    database_service.update_agent_exec_history_result(request_id, process_id, AgentExecState.TOOL_CALLING)

                    result = await self.execute_tool_call(tool_call)

                    # db history: tool history insert
                    database_service.insert_tool_exec_history(
                        request_id=request_id, process_id=process_id, tool_number=tool_number, tool_name=tool_name,
                        input_value=str_utils.obj_to_json(tool_arguments), output_value=result
                    )

                    log_utils.write_slog(f"     -- tool [{process_id}]: '{tool_name}' with '{tool_arguments}' -> '{result}'")

                    # Add tool call and result to conversation
                    request_messages.append({
                        "role": "tool",
                        "content": result,
                        "name": tool_name
                    })

                # Get final response after tool execution
                process_id = process_id + 1
                log_utils.write_slog(f"   [{process_id}] with tools result, agent chat again.")

                # db history: agent history update
                database_service.update_agent_exec_history_result(request_id, process_id, AgentExecState.AGENT_CHAT)

                response = self.client.chat(
                    model=self.model,
                    messages=request_messages,
                    format="json",
                    tools=mcp_tools,
                    options={"temperature": env.agent_temperature}
                )

                # db history: tool history insert
                database_service.insert_tool_exec_history(
                    request_id=request_id, process_id=process_id, tool_number="Agent", tool_name="agent_chat_with_tool_results",
                    input_value=None, output_value=str_utils.obj_to_json(response['message'])
                )

                tool_exists = ('message' in response) and ('tool_calls' in response['message'])
                log_utils.write_slog("")
                log_utils.write_slog(f"-- [{process_id}] chat response: '{response['message']}'")
                log_utils.write_slog("")

            log_utils.write_slog(f"   tool_exists : **!! None !!** ")

            return response['message']['content'], process_id

        except Exception as e:
            log_utils.write_slog(f"Task failed for request_id: {request_id} - Error: {str(e)}")
            log_utils.write_slog_trace(e)
            return None, process_id

    def list_available_tools(self) -> Dict[str, Any]:
        """List all available tools and their descriptions"""
        tool_list = {}
        for tool_name, tool_info in self.tools.items():
            tool_list[tool_name] = {
                "description": tool_info["ollama_tool_info"]["function"]["description"],
                "mcp_server": tool_info["mcp_server"],
                "parameters": tool_info["ollama_tool_info"]["function"]["parameters"]
            }
        return tool_list

    async def revision_step(self, request_id: str, process_id: int, prompt: str) -> (str, Dict[str, Any]):
        try:
            # db history: agent history update (prompt)
            database_service.update_agent_exec_history_prompt(request_id, "---- prompt ----\n" + prompt + "\n")

            response, process_id = await self.chat(request_id, process_id, prompt)
            if not response:
                return process_id, None
            else:
                log_utils.write_slog(response)
                log_utils.write_slog("")
                log_utils.write_slog("=" * 80)
                log_utils.write_slog("")

                return process_id, str_utils.json_to_dict(response)

        except Exception as e:
            log_utils.write_slog(f"Task failed for request_id: {request_id} - Error: {str(e)}")
            log_utils.write_slog_trace(e)

            return process_id, None

    async def revision(self, request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: int, vhno_front1: str, vhno_back1: str, vhno_front2: str, vhno_back2: str,
                       target_class_cd: str = None) \
            -> (str, str, str, str):

        vhno_front: str = None
        vhno_back: str = None
        vhno: str = None
        vhcls1: str = None
        vhcls2: str = None

        process_id: int = 100
        # db history: agent history insert
        database_service.insert_agent_exec_history(request_id, process_id, AgentExecState.AGENT_START, work_dates, tolof_cd, work_no, vhcl_pros_no, vhno_front1, vhno_back1, vhno_front2,
                                                   vhno_back2, "", target_class_cd)

        # Step 1,2,3 : 차량번호 확정
        code123: str = "R9R9R9"
        if env.direct_mcp_call:
            vhno, vhno_front, vhno_back, code123 = await agent_mcp_client.call_for_vhno(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no, target_class_cd)
        else:
            prompt = agent_prompt.prompt_vhno(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no, vhno_front1, vhno_back1, vhno_front2, vhno_back2, target_class_cd)
            process_id, response_dict = await self.revision_step(request_id, process_id, prompt)

            if response_dict:
                vhno = response_dict.get("revision vehicle number")
                vhno_front = response_dict.get("front vehicle number")
                vhno_back = response_dict.get("back vehicle number")
                vhno, vhno_front, vhno_back = map(tool_utils.decode_null, [vhno, vhno_front, vhno_back])
                code123 = response_dict.get("code")
            else:
                vhno, vhno_front, vhno_back = None, None, None

        # Step 4,5 : 차종 확정
        code45: str = "R9R9"
        vhno_front_in = tool_utils.encode_null(vhno_front)
        vhno_back_in = tool_utils.encode_null(vhno_back)
        if env.direct_mcp_call:
            vhcls1, vhcls2, code45 = await agent_mcp_client.call_for_vhcls(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no, vhno_front_in, vhno_back_in)
        else:
            prompt = agent_prompt.prompt_vhcls(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no, vhno_front_in, vhno_back_in)
            process_id, response_dict = await self.revision_step(request_id, process_id, prompt)

            if response_dict:
                vhcls1 = response_dict.get("first vehicle type code")
                vhcls2 = response_dict.get("second vehicle type code")
                vhcls1, vhcls2 = map(tool_utils.decode_null, [vhcls1, vhcls2])
                code45 = response_dict.get("code")
            else:
                vhcls1, vhcls2 = None, None

        code1 = code123[0:2]
        code2 = code123[2:4]
        code3 = code123[4:6]
        code4 = code45[0:2]
        code5 = code45[2:4]
        code = 'R1'

        # Finished
        # db history: agent history update (result)
        database_service.update_agent_exec_history_result(request_id, process_id, AgentExecState.AGENT_DONE_SUCCESS, vhno, vhno_front, vhno_back, vhcls1, vhcls2,
                                                          code, code1, code2, code3, code4, code5)

        log_utils.write_slog(f"revision result: vhno='{vhno}/{vhno_front}/{vhno_back}', vhcls1='{vhcls1}', vhcls2='{vhcls2}', result='{code}'='{code1}/{code2}/{code3}/{code4}/{code5}")
        return vhno, vhcls1, vhcls2, code

    # def determine_result(self, vhno: str, vhno_front: str, vhno_back: str,
    #                      vhcls1: str, vhcls2: str,
    #                      result_s1: str, result_s2: str, result_s3: str, result_s4: str, result_s5: str) -> str:
    #     if not vhno:
    #         return RevisionResult.FAILED
    #     else:
    #         if result_s4 == RevisionResult.TEMP_VHNO or result_s4 == RevisionResult.EXEMPT_VH:  # 임시번호판 or 면제차량
    #             return result_s4
    #         else:
    #             return result_s3


agent = OllamaAgent()
