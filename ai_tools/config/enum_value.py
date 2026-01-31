class AgentExecState:
    AGENT_START = 'Agent 실행'
    AGENT_CHAT = 'Agent chatting...'
    TOOL_CALLING = 'Tool calling...'
    AGENT_DONE_SUCCESS = '실행 완료'
    AGENT_DONE_FAILED = '실행 오류'


# class RevisionResult:
#     NOT_APPLICABLE = "해당없음"
#     COMPLETE = '보정완료'
#     FAILED = '보정불가'
#     TEMP_VHNO = '임시번호판'
#     EXEMPT_VH = '면제차량'
#     # NON_VH = '비차량' # 차량 영상이 아닌 경우 사람 오토바이 차로설비 동물 허공 등 - 구분할수 없음
#     # EXCLUDED_BILLING = '과금제외' # 분리감지 오류로 중복 촬영된 경우 - 이전/이후 차량으로 차량번호는 파악할수 있으나 과금처리여부는 알수 없음
#     ERROR = '시스템오류'

result_map = dict([
    # 전체결과
    ('R1', '보정완료'),
    ('R2', '보정불가'),
    ('R3', '임시번호판'),
    ('R4', '면제차량'),
    ('R9', '시스템오류'),

    # 전면/후면 차량번호 보정결과
    ('A1', '영상부재'),
    ('A2', '번호인식실패'),
    ('A6', '어두움'),
    ('A7', '차량인식불가'),

    # 차량번호 확정
    ('C1', '전면번호미확정'),
    ('C2', '후면번호미확정'),
    ('C5', '번호불일치'),
    ('C6', '번호불일치-유사번호'),
    ('C7', '번호불일치-비견인'),

    # 차종 보정 (DB)
    ('D1', '영상부재'),
    ('D2', '차량번호부재'),
    ('D3', '제원DB조회실패'),

    # 차종 보정 (이미지)
    ('E1', '영상부재'),
])
