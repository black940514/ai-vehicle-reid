def prompt_vhno(request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: int, vhno_front1: str, vhno_back1: str, vhno_front2: str, vhno_back2: str, target_class_cd: str) -> str:
    return prompt_vhno1(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no, vhno_front1, vhno_back1, vhno_front2, vhno_back2, target_class_cd)


def prompt_vhno1(request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: int, vhno_front1: str, vhno_back1: str, vhno_front2: str, vhno_back2: str, target_class_cd: str) -> str:
    match target_class_cd:
        case "18" | "23" | "33":  # -> Call Tool2
            vhno_empty_str = "empty"
        case _:
            vhno_empty_str = "not empty"

    return f"""
## Task
Your task is to call an MCP tool to search for vehicle numbers based on the provided conditions.

The conditions for execution are as follows.
    - The vehicle numbers are {vhno_empty_str}.

## Search Logic
When the vehicle numbers are not empty:
    Call the tool 'tool3_search_vehicle_number_by_image' with the following parameters.
    
When the vehicle numbers are empty:
    Call the tool 'tool2_search_vehicle_number_from_nearby_vehicles' with the following parameters.

## Output & Response Format
Use these exact parameter values when calling tool:
- `request_id`: "{request_id}"
- `work_dates`: "{work_dates}"
- `tolof_cd`: "{tolof_cd}"
- `work_no`: "{work_no}"
- `vhcl_pros_no`: "{vhcl_pros_no}"

After successfully calling the tool, return ONLY a valid JSON object with these exact fields:
{{
  "front vehicle number": "<front vehicle number from tool response>",
  "back vehicle number": "<back vehicle number from tool response>",
  "revision vehicle number": "<revision vehicle number from tool response>",
  "code": "<processing status code from tool response>"
}}

Example successful response:
{{
  "front vehicle number": "01가1366",
  "back vehicle number": "01가1366",
  "revision vehicle number": "01가1366",
  "code": "R9R9R9"
}}
    """


# ############################################################

def prompt_vhcls(request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: int, vhno_front: str, vhno_back: str) -> str:
    return prompt_vhcls1(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no, vhno_front, vhno_back)


def prompt_vhcls1(request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: int, vhno_front: str, vhno_back: str) -> str:
    return f"""
## Task
Your task is to call an MCP tool to search for a vehicle type code based on the provided conditions.

## Required Parameters for Tool Call
    - request_id: "{request_id}"
    - work_dates: "{work_dates}"
    - tolof_cd: "{tolof_cd}"
    - work_no: "{work_no}"
    - vhcl_pros_no: "{vhcl_pros_no}"
    - vhno_front: "{vhno_front}"
    - vhno_back: "{vhno_back}"

## Search Logic
    Search for vehicle type codes by vehicle images.

## Output & Response Format
After successfully calling the tool, return ONLY a valid JSON object with these exact fields:
{{
  "first vehicle type code": the 'first vehicle type code' value in tool response
  "second vehicle type code": the 'second vehicle type code' value in tool response 
  "code": the 'code' value in tool response 
}}

Example successful response:
{{
    "first vehicle type code" : "5",
    "second vehicle type code" : "6", 
    "code": "R9R9R9"
}}
    """


# ############################################################
# 이전 Prompt 이력

def prompt_tool1(request_id: str, vhno: str) -> str:
    return f"""
Call the tool 'tool1_get_vehicle_spec_by_number' with the following parameters:
 - request_id: {request_id}
 - number: {vhno}

Retrieve the result value and code from the tool execution.

Conclude the conversation by returning a JSON-formatted response that includes:
- value: the result value
- code: result code
    """


def prompt_tool2(request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: int, is_front: bool) -> str:
    return f"""
Call the tool 'tool2_search_vehicle_number_from_nearby_vehicles' with the following parameters:
 - request_id: {request_id}
 - work_dates={work_dates}
 - tolof_cd={tolof_cd}
 - work_no={work_no}
 - vhcl_pros_no={vhcl_pros_no}
 - is_front={is_front}

Retrieve the result value and code from the tool execution.

Conclude the conversation by returning a JSON-formatted response that includes:
- value: the result value
- code: result code
    """


def prompt_tool3_vhno(request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: int, is_front: bool) -> str:
    return f"""
Call the tool 'tool3_search_vehicle_number_by_image' with the following parameters:
 - request_id: {request_id}
 - work_dates={work_dates}
 - tolof_cd={tolof_cd}
 - work_no={work_no}
 - vhcl_pros_no={vhcl_pros_no}
 - is_front={is_front}

Retrieve the result value and code from the tool execution.

Conclude the conversation by returning a JSON-formatted response that includes:
- value: the result value
- code: result code
    """


def prompt_tool3_vhcls(request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: int, is_front: bool) -> str:
    return f"""
Call the tool 'tool3_search_vehicle_type_code_for_similar_vehicle' with the following parameters:
 - request_id: {request_id}
 - work_dates={work_dates}
 - tolof_cd={tolof_cd}
 - work_no={work_no}
 - vhcl_pros_no={vhcl_pros_no}
 - is_front={is_front}

Retrieve the result value and code from the tool execution.

Conclude the conversation by returning a JSON-formatted response that includes:
- value: the result value
- code: result code
    """


def prompt(request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: int, vhno_front1: str, vhno_back1: str, vhno_front2: str, vhno_back2: str) -> str:
    prompt1: str = f"""
There are four vehicle number variables below.
- vhno_front1 = {vhno_front1}
- vhno_front2 = {vhno_front2}
- vhno_back1 = {vhno_back1}
- vhno_back2 = {vhno_back2}

Step 1 determines the front vehicle number.
If vhno_front1 and vhno_front2 have the same value, set vhno_front to vhno_front1.
If both vhno_front1 and vhno_front2 are empty, run the tool ‘tool2_search_vehicle_number_from_nearby_vehicles’ with the parameters request_id={request_id}, work_dates={work_dates}, tolof_cd={tolof_cd}, work_no={work_no}, vhcl_pros_no={vhcl_pros_no}, is_front=True and set the result to vhno_front.
If the values of vhno_front1 and vhno_front2 are not the same, execute the tool ‘tool3_search_vehicle_number_by_image’ with the parameters request_id={request_id}, work_dates={work_dates}, tolof_cd={tolof_cd}, work_no={work_no}, vhcl_pros_no={vhcl_pros_no}, is_front=True and set the result value as vhno_front.


Returns the results as variable values.

Conclude the conversation by returning a JSON-formatted response that includes:
- vehicle_number_front: the vhno_front value
- vehicle_number_back : 0
- vehicle_number: 0
- vehicle_type_code1: 0
- vehicle_type_code2: 0
- result: success
    """

    prompt101: str = f"""
There are four vehicle number variables below.
- vhno_front1 = {vhno_front1}
- vhno_front2 = {vhno_front2}
- vhno_back1 = {vhno_back1}
- vhno_back2 = {vhno_back2}

Step 1 determines the front vehicle number.
If vhno_front1 and vhno_front2 have the same value, set vhno_front to vhno_front1.
If both vhno_front1 and vhno_front2 are empty, run the tool ‘tool2_search_vehicle_number_from_nearby_vehicles’ with the parameters request_id={request_id}, work_dates={work_dates}, tolof_cd={tolof_cd}, work_no={work_no}, vhcl_pros_no={vhcl_pros_no}, is_front=True and set the result to vhno_front.
If the values of vhno_front1 and vhno_front2 are not the same, execute the tool ‘tool3_search_vehicle_number_by_image’ with the parameters request_id={request_id}, work_dates={work_dates}, tolof_cd={tolof_cd}, work_no={work_no}, vhcl_pros_no={vhcl_pros_no}, is_front=True and set the result value as vhno_front.

Step 2 determines the back vehicle number.
If vhno_back1 and vhno_back2 have the same value, set vhno_back to vhno_back1.
If both vhno_back1 and vhno_back2 are empty, run the tool ‘tool2_search_vehicle_number_from_nearby_vehicles’ with the parameters request_id={request_id}, work_dates={work_dates}, tolof_cd={tolof_cd}, work_no={work_no}, vhcl_pros_no={vhcl_pros_no}, is_front=False and set the result to vhno_back.
If the values of vhno_back1 and vhno_back2 are not the same, execute the tool ‘tool3_search_vehicle_number_by_image’ with the parameters request_id={request_id}, work_dates={work_dates}, tolof_cd={tolof_cd}, work_no={work_no}, vhcl_pros_no={vhcl_pros_no}, is_front=False and set the result value as vhno_back.

Step 3 determines the vehicle number.
If the values of vhno_front and vhno_back are equal, set vhno to vhno_front.
Otherwise, set vhno to 0.

Step 4 determines the first vehicle type code.
If the vhno_front value is not 0, call the ‘tool1_get_vehicle_spec_by_number’ tool with the parameter request_id={request_id} to look up the vehicle type code for that number and set the result in vehicle_type_code1.
Otherwise, if the vhno_back value is not 0, call the ‘tool1_get_vehicle_spec_by_number’ tool using the parameter request_id={request_id} to look up the vehicle type code for that number and set the result in vehicle_type_code1.
Otherwise, set vehicle_type_code1 to 0.

Step 5 determines the second vehicle type code.
If the vhno_front1 value is not empty, execute the tool ‘tool3_search_vehicle_type_code_for_similar_vehicle’ with the parameters request_id={request_id}, work_dates={work_dates}, tolof_cd={tolof_cd}, work_no={work_no}, vhcl_pros_no={vhcl_pros_no}, is_front=True and set the result value as vehicle_type_code2.
Otherwise, if the vhno_back1 value is not empty, execute the tool ‘tool3_search_vehicle_type_code_for_similar_vehicle’ with the parameters request_id={request_id}, work_dates={work_dates}, tolof_cd={tolof_cd}, work_no={work_no}, vhcl_pros_no={vhcl_pros_no}, is_front=False and set the result value as vehicle_type_code2.
Otherwise, set vehicle_type_code2 to 0.


Returns the results as variable values.

Conclude the conversation by returning a JSON-formatted response that includes:
- vehicle_number_front: the vhno_front value
- vehicle_number_back : the vhno_back value
- vehicle_number: the vhno value
- vehicle_type_code1: the vehicle_type_code1
- vehicle_type_code2: the vehicle_type_code2
    """

    return prompt101
