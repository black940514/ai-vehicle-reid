-- 차량 사양 정보 테이블 DDL
CREATE TABLE t_iima_vhcl_spcc_info01m1imsdb (
    -- 기본 차량 정보
    CAR_SPEC_NO VARCHAR(20) NOT NULL COMMENT '차량제원번호',
    CAR_TYPE VARCHAR(1) COMMENT '차량구분코드',
    SYS_CAR_CLASS VARCHAR(1) COMMENT '시스템요금수납차종코드',
    OBU_CAR_CLASS VARCHAR(1) COMMENT 'OBU요금수납차종코드',
    CONFIRM_CAR_CLASS VARCHAR(1) COMMENT '확정요금수납차종코드',
    INPUT_TYPE VARCHAR(2) COMMENT '사무실처리입력구분코드',
    CONFIRM_YN VARCHAR(1) COMMENT '확정여부',
    
    -- 차량 제원 정보
    MAKER_NAME VARCHAR(200) COMMENT '제조사명',
    CAR_NAME VARCHAR(300) COMMENT '차량명',
    CAR_CLASS_1 VARCHAR(100) COMMENT '차종대분류명',
    CAR_CLASS_2 VARCHAR(100) COMMENT '차종목적분류명',
    CAR_CLASS_3 VARCHAR(100) COMMENT '차종형태분류명',
    
    -- 탑승 및 적재 정보
    SEAT_CAPA VARCHAR(9) COMMENT '좌석탑승정원수',
    STAND_CAPA VARCHAR(9) COMMENT '입석탑승정원수',
    BAEGI VARCHAR(20) COMMENT '배기량값',
    LOAD_CAPA VARCHAR(20) COMMENT '적재량',
    TOT_WEIGHT VARCHAR(20) COMMENT '총중량',
    
    -- 윤거 정보
    WHEEL_DIS_1 VARCHAR(20) COMMENT '1번째윤거값',
    WHEEL_DIS_2 VARCHAR(20) COMMENT '2번째윤거값',
    WHEEL_DIS_3 VARCHAR(20) COMMENT '3번째윤거값',
    WHEEL_DIS_4 VARCHAR(20) COMMENT '4번째윤거값',
    WHEEL_DIS_5 VARCHAR(20) COMMENT '5번째윤거값',
    WHEEL_DIS_6 VARCHAR(20) COMMENT '6번째윤거값',
    WHEEL_DIS_7 VARCHAR(20) COMMENT '7번째윤거값',
    
    -- 윤폭 타이어 정보
    WHEEL_WID_TIRE_1 VARCHAR(100) COMMENT '1번째윤폭타이어형식내용',
    WHEEL_WID_TIRE_2 VARCHAR(100) COMMENT '2번째윤폭타이어형식내용',
    WHEEL_WID_TIRE_3 VARCHAR(100) COMMENT '3번째윤폭타이어형식내용',
    WHEEL_WID_TIRE_4 VARCHAR(100) COMMENT '4번째윤폭타이어형식내용',
    WHEEL_WID_TIRE_5 VARCHAR(100) COMMENT '5번째윤폭타이어형식내용',
    WHEEL_WID_TIRE_6 VARCHAR(100) COMMENT '6번째윤폭타이어형식내용',
    WHEEL_WID_TIRE_7 VARCHAR(100) COMMENT '7번째윤폭타이어형식내용',
    WHEEL_WID_TIRE_8 VARCHAR(100) COMMENT '8번째윤폭타이어형식내용',
    
    -- 적재하중분포 정보
    LOAD_WEI_1 VARCHAR(100) COMMENT '1번째적재하중분포값',
    LOAD_WEI_2 VARCHAR(100) COMMENT '2번째적재하중분포값',
    LOAD_WEI_3 VARCHAR(100) COMMENT '3번째적재하중분포값',
    LOAD_WEI_4 VARCHAR(100) COMMENT '4번째적재하중분포값',
    LOAD_WEI_5 VARCHAR(100) COMMENT '5번째적재하중분포값',
    LOAD_WEI_6 VARCHAR(100) COMMENT '6번째적재하중분포값',
    LOAD_WEI_7 VARCHAR(100) COMMENT '7번째적재하중분포값',
    LOAD_WEI_8 VARCHAR(100) COMMENT '8번째적재하중분포값',
    
    -- 차량 치수 정보
    LEN VARCHAR(20) COMMENT '차량길이',
    WIDTH VARCHAR(20) COMMENT '차량폭',
    HEIGHT VARCHAR(20) COMMENT '차량높이',
    WHEEL_DIS VARCHAR(20) COMMENT '차량윤거값',
    WHEEL_WID VARCHAR(20) COMMENT '차량윤폭형식명',
    
    -- 발급 및 처리 정보
    ISSUE_DATE VARCHAR(8) COMMENT '발급일자',
    PROC_TYPE VARCHAR(2) COMMENT '처리구분코드',
    UNCATE_REASON VARCHAR(200) COMMENT '미분류사유비고',
    
    -- 평가 관련 정보
    INVG_CAR_CLASS VARCHAR(1) COMMENT '제원요금수납차종코드',
    EVAL_CAR_CLASS VARCHAR(1) COMMENT '평가요금수납차종코드',
    EVAL_USER VARCHAR(32) COMMENT '평가자ID',
    EVAL_DATETIME VARCHAR(20) COMMENT '평가일시',
    
    -- 레거시 시스템 호환성 컬럼
    CRE_DATETIME DATE NOT NULL COMMENT '최초등록일시',
    CRE_USER VARCHAR(30) NOT NULL COMMENT '최초등록자ID',
    MODI_DATETIME DATE NOT NULL COMMENT '최종수정일시',
    MODI_USER VARCHAR(30) NOT NULL COMMENT '최종수정자ID',
    
    -- 추가 차량 정보
    FUEL_CD VARCHAR(2) COMMENT '연료코드',
    
    -- 축별 공차적재하중분포 정보
    BBAX_EMPVH_LLSP VARCHAR(20) COMMENT '전전축공차적재하중분포',
    BAAX_EMPVH_LLSP VARCHAR(20) COMMENT '전후축공차적재하중분포',
    ABAX_EMPVH_LLSP VARCHAR(20) COMMENT '후전축공차적재하중분포',
    AMAX_EMPVH_LLSP VARCHAR(20) COMMENT '후중축공차적재하중분포',
    AAAX_EMPVH_LLSP VARCHAR(20) COMMENT '후후축공차적재하중분포',
    
    -- 시스템 관리 컬럼
    FSTTM_RGST_DTTM DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '최초등록일시',
    FSTTM_RGSR_ID VARCHAR(30) NOT NULL DEFAULT 'SYSTEM_GSP' COMMENT '최초등록자ID',
    LSTTM_ALTR_DTTM DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '최종수정일시',
    LSTTM_MODFR_ID VARCHAR(30) NOT NULL DEFAULT 'SYSTEM_GSP' COMMENT '최종수정자ID',
    
    -- 제약조건
    PRIMARY KEY (CAR_SPEC_NO)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='차량 사양 정보 테이블';