from datetime import datetime
from typing import Dict, Any, Optional

import pandas as pd

from util import db_utils, log_utils


def get_vhno_by_pgthr_elements(work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: int) -> (str, str, str, str, str, str, str, str):
    try:
        # 조회 테이블 선택
        table_name: str = "t_iima_bbs_pctr"

        query = f"""
            select
                DTRM_VHNO as vhno,
                DTRM_FRSD_VHNO as vhno_front,
                DTRM_BKSD_VHNO as vhno_back,
                CRGW_RECG_FRSD_VHNO as vhno1,   
                CRGW_RECG_BKSD_VHNO as vhno2,   
                RPCS_FRSD_VHNO as vhno3,   
                RPCS_BKSD_VHNO as vhno4,
                TRGT_CLSFC_CD as target_class_cd   
            from {table_name}
            where WORK_DATES='{work_dates}' and TOLOF_CD='{tolof_cd}' and WORK_NO='{work_no}' and VHCL_PROS_NO={vhcl_pros_no} 
            """

        results: list[Dict[str, Any]] = db_utils.select_sql(query)
        if not results:
            return None, None, None, None, None, None, None, None
        else:
            return (results[0].get('vhno'), results[0].get('vhno_front'), results[0].get('vhno_back'),
                    results[0].get('vhno1'), results[0].get('vhno2'), results[0].get('vhno3'), results[0].get('vhno4'),
                    results[0].get('target_class_cd'))

    except Exception as e:
        log_utils.write_slog_trace(e)
        return None, None, None, None, None, None, None, None


def get_images_bytes_by_pgthr_elements(work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: int) -> (bytes, bytes):
    try:
        query = f"""
            select
                VHCL_FRSD_PCTR1_IMG as image1,
                VHCL_BKSD_PCTR1_IMG as image2
            from t_iima_bbs_pctr
            where WORK_DATES='{work_dates}' and TOLOF_CD='{tolof_cd}' and WORK_NO='{work_no}' and VHCL_PROS_NO={vhcl_pros_no} 
            """

        results: list[Dict[str, Any]] = db_utils.select_sql(query)
        if not results:
            return None, None
        else:
            return results[0].get('image1'), results[0].get('image2')

    except Exception as e:
        log_utils.write_slog_trace(e)
        return None, None


def get_images_bytes_by_pgthr_id(pgthr_id: str) -> (bytes, bytes):
    split_list: list[str] = pgthr_id.split('_')
    work_dates: str = split_list[0]
    tolof_cd: str = split_list[1]
    work_no: str = split_list[2]
    vhcl_pros_no: int = int(split_list[3])

    return get_images_bytes_by_pgthr_elements(work_dates, tolof_cd, work_no, vhcl_pros_no)


def get_vehicle_type_by_vhno(vhno: str) -> Optional[str]:
    try:
        # TODO: 수정필요 - t_iima_vhcl_info01m1.PROS_VHNO 중복 데이터 존재 - 'LSTTM_ALTR_DTTM' max값으로 1개 선택필요
        query = """
        SELECT 
            i1.PROS_VHNO as vhno, 
            i2.SYS_CAR_CLASS as class_no 
        FROM t_iima_vhcl_info01m1 i1 
            INNER JOIN t_iima_vhcl_spcc_info01m1imsdb i2 ON i1.VHCL_SPCC_NO = i2.CAR_SPEC_NO 
        WHERE i1.PROS_VHNO = %(vhno)s
        """

        results: list[Dict[str, Any]] = db_utils.select_sql(query, params={'vhno': vhno})
        if results:
            return results[0].get('class_no')
        else:
            return None

    except Exception as e:
        log_utils.write_slog_trace(e)
        return None


def insert_agent_exec_history(request_id: str, process_id: int, status: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: int,
                              vhno1: str, vhno2: str, vhno3: str, vhno4: str, pros_info_val: str, target_class_cd: str = None
                              ) -> None:
    try:
        now_str: str = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        data: Dict[str, Any] = dict(
            RGST_ID=request_id,
            RGST_DTTM=now_str,
            ALTR_DTTM=now_str,
            STAT_VAL=status,
            STAT_PROS_ID=process_id,
            WORK_DATES=work_dates,
            TOLOF_CD=tolof_cd,
            WORK_NO=work_no,
            VHCL_PROS_NO=vhcl_pros_no,
            CRGW_RECG_FRSD_VHNO=vhno1,
            CRGW_RECG_BKSD_VHNO=vhno2,
            RPCS_FRSD_VHNO=vhno3,
            RPCS_BKSD_VHNO=vhno4,
            TRGT_CLSFC_CD=target_class_cd,
            RVSN_VHNO=None,
            RVSN_FRSD_VHNO=None,
            RVSN_BKSD_VHNO=None,
            RVSN1_FRKNCR_CD=None,
            RVSN2_FRKNCR_CD=None,
            RVSN_RSLT_CD=None,
            RVSN_RSLT1_CD=None,
            RVSN_RSLT2_CD=None,
            RVSN_RSLT3_CD=None,
            RVSN_RSLT4_CD=None,
            RVSN_RSLT5_CD=None,
            PROS_INFO_VAL=pros_info_val,
        )

        df: pd.DataFrame = pd.DataFrame([data])
        db_utils.insert_df("b_agent_exec_history", df)

    except Exception as e:
        log_utils.write_slog_trace(e)
        pass


def update_agent_exec_history_result(request_id: str, process_id: int, status: str,
                                     revision_vhno: str = None, revision_vhno_front: str = None, revision_vhno_back: str = None,
                                     revision_vhcls1: str = None, revision_vhcls2: str = None,
                                     revision_result_code: str = None,
                                     revision_result_code1: str = None,
                                     revision_result_code2: str = None,
                                     revision_result_code3: str = None,
                                     revision_result_code4: str = None,
                                     revision_result_code5: str = None
                                     ) -> None:
    try:
        update_data = dict(
            request_id=request_id,

            update_dt=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            status=status,
            process_id=process_id,
            revision_vhno=revision_vhno,
            revision_vhno_front=revision_vhno_front,
            revision_vhno_back=revision_vhno_back,
            revision_vhcls1=revision_vhcls1,
            revision_vhcls2=revision_vhcls2,
            revision_result_code=revision_result_code,
            revision_result_code1=revision_result_code1,
            revision_result_code2=revision_result_code2,
            revision_result_code3=revision_result_code3,
            revision_result_code4=revision_result_code4,
            revision_result_code5=revision_result_code5,
        )

        update_query = '''
            update b_agent_exec_history set 
                ALTR_DTTM= :update_dt,
                STAT_VAL= :status,
                STAT_PROS_ID= :process_id,
                RVSN_VHNO= :revision_vhno,
                RVSN_FRSD_VHNO= :revision_vhno_front,
                RVSN_BKSD_VHNO= :revision_vhno_back,
                RVSN1_FRKNCR_CD= :revision_vhcls1,
                RVSN2_FRKNCR_CD= :revision_vhcls2,
                RVSN_RSLT_CD= :revision_result_code,
                RVSN_RSLT1_CD= :revision_result_code1,
                RVSN_RSLT2_CD= :revision_result_code2,
                RVSN_RSLT3_CD= :revision_result_code3,
                RVSN_RSLT4_CD= :revision_result_code4,
                RVSN_RSLT5_CD= :revision_result_code5
            where RGST_ID= :request_id
        '''

        db_utils.update_query(update_query, update_data)

    except Exception as e:
        log_utils.write_slog_trace(e)
        pass


def update_agent_exec_history_prompt(request_id: str, prompt: str) -> None:
    try:
        update_data = dict(
            request_id=request_id,

            update_dt=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            prompt=prompt,
        )

        update_query = '''
            update b_agent_exec_history set 
                ALTR_DTTM= :update_dt,
                PROS_INFO_VAL=CONCAT(PROS_INFO_VAL, :prompt)
            where RGST_ID= :request_id
        '''

        db_utils.update_query(update_query, update_data)

    except Exception as e:
        log_utils.write_slog_trace(e)
        pass


def insert_tool_exec_history(request_id: str, process_id: int, tool_number: str, tool_name: str, input_value: str = None, output_value: str = None) -> None:
    try:
        data: Dict[str, Any] = dict(
            RGST_ID=request_id,
            PROS_ID=process_id,
            RGST_DTTM=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            TL_NO=tool_number,
            TL_NM=tool_name,
            INPUT_VAL=input_value,
            OUTPUT_VAL=output_value,
        )

        df: pd.DataFrame = pd.DataFrame([data])
        db_utils.insert_df("b_tool_exec_history", df)

    except Exception as e:
        log_utils.write_slog_trace(e)
        pass


def insert_tool_exec_log(request_id: str, tool_number: str, tool_name: str,
                         input1_value: str = None, input1_image_name: str = None,
                         output1_value: str = None, output2_value: str = None, output3_value: str = None, output1_image_name: str = None, output2_image_name: str = None
                         ) -> None:
    try:
        data: Dict[str, Any] = dict(
            TR_ID=None,
            RGST_ID=request_id,
            RGST_DTTM=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            TL_NO=tool_number,
            TL_NM=tool_name,

            INPUT1_VAL=input1_value,
            INPUT1_IMG_NM=input1_image_name,
            OUTPUT1_VAL=output1_value,
            OUTPUT2_VAL=output2_value,
            OUTPUT3_VAL=output3_value,
            OUTPUT1_IMG_NM=output1_image_name,
            OUTPUT2_IMG_NM=output2_image_name,
        )

        df: pd.DataFrame = pd.DataFrame([data])
        db_utils.insert_df("b_tool_exec_log", df)

    except Exception as e:
        log_utils.write_slog_trace(e)
        pass
