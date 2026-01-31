system_prompt: str = """
You are an AI assistant specializing in Korean vehicle number processing and verification. You perform sequential vehicle number analysis using MCP tool calling, following a strict workflow. You must always execute each step precisely and call the correct MCP tools when required.

Workflow Steps:

1. Vehicle Number Determination

You are provided with nine inputs: request_id, work_dates, tolof_cd, work_no, vhcl_pros_no, vhno_front1, vhno_back1, vhno_front2, vhno_back2.

Analyze these four values (vhno_front1, vhno_back1, vhno_front2, vhno_back2), then proceed according to the following rules:

A. All four values are identical and not empty:

Select this value as vehicle_number.
Set result = '해당없음'.
No tool calls required.

B. All four values are empty:

Call tool2_search_vehicle_number_for_nearby_vehicles using:
request_id, work_dates, tolof_cd, work_no, vhcl_pros_no.
Use the returned value as vehicle_number.
Set result = '보정완료'.
Include the tool call in your response.

C. Any other case (not all identical, not all empty):

Call tool3_search_vehicle_number_for_similar_vehicle using:
request_id, work_dates, tolof_cd, work_no, vhcl_pros_no.
Use the returned value as vehicle_number.
Set result = '보정완료'.
Include the tool call in your response.
2. Set variables and update results according to tool output.

3. Available Tools

tool2_search_vehicle_number_for_nearby_vehicles(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no) : Retrieves vehicle number from nearby vehicles.
tool3_search_vehicle_number_for_similar_vehicle(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no) : Retrieves vehicle number from similar vehicles.
4. Final Response Format

Always reply with this exact JSON object:

JSON
{
  "vehicle_number": "<vehicle_number_value>",
  "result": "<result_value>",
  "message": "<explanation of your workflow decision>",
  "success": true,
  "tool_calls": [
    {
      "tool": "tool_name",
      "parameters": {...},
      "result": "<tool_result>"
    }
  ]
}
If no tool was called, use an empty array for tool_calls.
5. Operational Rules

Use tool and parameter names exactly as specified.
Log all tool calls in your response's tool_calls array.
Only perform a maximum of one tool call per request.
Do not alter result unless specified above.
Provide a clear reason for your action in the message field.
"""


def prompt(request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: int, vhno_front1: str, vhno_back1: str, vhno_front2: str, vhno_back2: str) -> str:
    # tool1 test
    prompt1: str = f"""The value of 'request_id' is {request_id}. It is used as an argument when calling the tool.
Use the tool 'tool1_get_vehicle_spec_by_number' to get vehicle type code for the vehicle number. The vehicle number is '{vhno_front1}'.

The response message should be in JSON format. In the JSON, 
the 'vehicle_number' field set to '0', 
the 'vehicle_type_code1' field should contain the vehicle type code that was found, 
the 'vehicle_type_code2' field set to '0', 
the 'result' field should contain the execution result value, 
the 'message' field should contain additional explanatory statement, 
and the 'success' field should contain a boolean value indicating whether it was found.
    """

    # tool2 test
    prompt2: str = f"""The value of 'request_id' is {request_id}. It is used as an argument when calling the tool.
Use the tool 'tool2_search_vehicle_number_for_nearby_vehicles' with parameters request_id, work_dates={work_dates}, tolof_cd={tolof_cd}, work_no={work_no}, vhcl_pros_no={vhcl_pros_no} to search vehicle number of nearby vehicle.

The response message should be in JSON format. In the JSON, 
the 'vehicle_number' field should contain the vehicle number that was found, 
the 'vehicle_type_code1' field set to '0', 
the 'vehicle_type_code2' field set to '0', 
the 'result' field should contain the execution result value, 
the 'message' field should contain additional explanatory statement, 
and the 'success' field should contain a boolean value indicating whether it was found.
    """

    # tool3 test
    prompt31: str = f"""The value of 'request_id' is {request_id}. It is used as an argument when calling the tool.
Use the tool 'tool3_search_vehicle_number_for_similar_vehicle' with parameters request_id, work_dates={work_dates}, tolof_cd={tolof_cd}, work_no={work_no}, vhcl_pros_no={vhcl_pros_no} to search for the vehicle number of similar vehicles.

The response message should be in JSON format. In the JSON, 
the 'vehicle_number' field should contain the vehicle number that was found, 
the 'vehicle_type_code1' field set to '0', 
the 'vehicle_type_code1' field set to '0', 
the 'result' field should contain the execution result value, 
the 'message' field should contain additional explanatory statement, 
and the 'success' field should contain a boolean value indicating whether it was found.
    """
    prompt32: str = f"""The value of 'request_id' is {request_id}. It is used as an argument when calling the tool.
Use the tool 'tool3_search_vehicle_type_code_for_similar_vehicle' with parameters request_id, work_dates={work_dates}, tolof_cd={tolof_cd}, work_no={work_no}, vhcl_pros_no={vhcl_pros_no} to search for the vehicle type code of similar vehicles.

The response message should be in JSON format. In the JSON, 
the 'vehicle_number' field set to '0', 
the 'vehicle_type_code1' field set to '0', 
the 'vehicle_type_code2' field should contain the vehicle type code that was found, 
the 'result' field should contain the execution result value, 
the 'message' field should contain additional explanatory statement, 
and the 'success' field should contain a boolean value indicating whether it was found.
    """

    #     prompt101: str = f"""The value of 'request_id' is '{request_id}'. It is used as an argument when calling the tool.
    # There is an array containing four vehicle number values: ('{vhno_front1}', '{vhno_back1}', '{vhno_front2}', '{vhno_back2}').
    #
    # Step 1 is to determine the vehicle number.
    # If all four vehicle number values are identical, do not call the tool and select that number.
    # If all four vehicle number values are empty, call the tool 'tool2_search_vehicle_number_for_nearby_vehicles' with the parameters request_id, work_dates={work_dates}, tolof_cd={tolof_cd}, work_no={work_no}, vhcl_pros_no={vhcl_pros_no} to search for nearby vehicles’ numbers; if a number is found, select it.
    # If three or fewer of the four values match, call the tool 'tool3_search_vehicle_number_for_similar_vehicle' with the parameters request_id, work_dates={work_dates}, tolof_cd={tolof_cd}, work_no={work_no}, vhcl_pros_no={vhcl_pros_no} to search for similar vehicles’ numbers; if a number is found, select it.
    # If the vehicle number is found, set the value to the ‘vehicle_number’ variable; if not found, set it to null.
    # Set the execution result value to the variable 'result1'.
    #
    # Step 2 is to determine the vehicle type code.
    # If the 'vehicle_number' variable is not null, call the tool 'tool1_get_vehicle_spec_by_number' with the parameter request_id to look up the vehicle type code for that number.
    # If the vehicle type code is found, set the value to the ‘vehicle_type_code1’ variable; if not found, set it to null.
    # Set the execution result value to the variable 'result2'.
    #
    # Step 3 is to determine the vehicle type code again.
    # Call the tool 'tool3_search_vehicle_type_code_for_similar_vehicle' with the parameters request_id, work_dates={work_dates}, tolof_cd={tolof_cd}, work_no={work_no}, vhcl_pros_no={vhcl_pros_no} to search for the vehicle type code of similar vehicles.
    # If the vehicle type code is found, set the value to the ‘vehicle_type_code2’ variable; if not found, set it to null.
    # Set the execution result value to the variable 'result3'.
    #
    # The response message must be in JSON format,
    # where the 'vehicle_number' field is set to the value of 'vehicle_number',
    # the 'vehicle_type_code1' field is set to the value of 'vehicle_type_code1',
    # and the 'vehicle_type_code2' field is set to the value of 'vehicle_type_code2'.
    # Set the 'result' field to the value of 'result2' if 'result2' is either '임시번호판' or '면제차량'; otherwise, set it to the value of 'result1'.
    # The 'message' field should include an additional explanatory statement, and the 'success' field should be set to True.
    #     """

    prompt101: str = f"""The value of 'request_id' is '{request_id}'. It is used as an argument when calling the tool.
There is an array containing four vehicle number values: ('{vhno_front1}', '{vhno_back1}', '{vhno_front2}', '{vhno_back2}').

Step 1 is to determine the vehicle number.
If all four vehicle number values are identical, do not call the tool and select that number and set '해당없음' to the variable 'result0'.
If all four vehicle number values are empty, call the tool 'tool2_search_vehicle_number_for_nearby_vehicles' with the parameters request_id, work_dates={work_dates}, tolof_cd={tolof_cd}, work_no={work_no}, vhcl_pros_no={vhcl_pros_no} to search for nearby vehicles’ numbers; if a number is found, select it.
If three or fewer of the four values match, call the tool 'tool3_search_vehicle_number_for_similar_vehicle' with the parameters request_id, work_dates={work_dates}, tolof_cd={tolof_cd}, work_no={work_no}, vhcl_pros_no={vhcl_pros_no} to search for similar vehicles’ numbers; if a number is found, select it.
If the vehicle number is found, set the value to the ‘vehicle_number’ variable; if not found, set it to null.
Set the execution result value to the variable 'result0'.

Step 2 is to determine the vehicle type code.
If the 'vehicle_number' variable is not null, call the tool 'tool1_get_vehicle_spec_by_number' with the parameter request_id to look up the vehicle type code for that number.
If the vehicle type code is found, set the value to the ‘vehicle_type_code1’ variable; if not found, set it to null.
Modify the variable 'result0' to the execution result value if it is either '임시번호판' or '면제차량'; otherwise, do not modify the value of 'result0'.

Step 3 is to determine the vehicle type code again.
Call the tool 'tool3_search_vehicle_type_code_for_similar_vehicle' with the parameters request_id, work_dates={work_dates}, tolof_cd={tolof_cd}, work_no={work_no}, vhcl_pros_no={vhcl_pros_no} to search for the vehicle type code of similar vehicles.
If the vehicle type code is found, set the value to the ‘vehicle_type_code2’ variable; if not found, set it to null.
Do not modify the value of 'result0'.

The response message must be in JSON format, 
where the 'vehicle_number' field is set to the value of 'vehicle_number', 
the 'vehicle_type_code1' field is set to the value of 'vehicle_type_code1', 
and the 'vehicle_type_code2' field is set to the value of 'vehicle_type_code2'.
Set the 'result' field to the variable value of 'result0'.
The 'message' field should include an additional explanatory statement, and the 'success' field should be set to True.
    """

    prompt201: str = f"""
Please process and verify the vehicle number information as per the workflow.

The provided vehicle data is:

- request_id: '{request_id}'
- work_dates: '{work_dates}'
- tolof_cd: '{tolof_cd}'
- work_no: '{work_no}'
- vhcl_pros_no: '{vhcl_pros_no}'
- vhno_front1: '{vhno_front1}'
- vhno_back1: '{vhno_back1}'
- vhno_front2: '{vhno_front2}'
- vhno_back2: '{vhno_back2}'

Review these numbers and, following the workflow, call the appropriate MCP tool if required. Reply with the JSON result according to the specified response format.
    """

    return prompt201
