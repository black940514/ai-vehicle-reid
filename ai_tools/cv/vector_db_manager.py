import threading
import time
from typing import Dict, Any, List, Tuple, Optional

import database_service
from cv.black_vector_db import BlackVectorDatabase
from util import log_utils, db_utils, str_utils

# _VEHICLE_IMAGE_LIST_SQL1: str = """
#     select
#         A.WORK_DATES as word_dates,
#         A.TOLOF_CD as tolof_cd,
#         A.WORK_NO as work_no,
#         A.VHCL_PROS_NO as vhcl_proc_no,
#         B.VHCL_FRSD_PCTR_IMG as vhimg,
#         A.CRGW_RECG_FRSD_VHNO as vhno
#     from t_iima_pctr_rrecg01p1 A inner join t_iima_pctr_rrecg_img01p1 B on
#         A.WORK_DATES = B.WORK_DATES and A.TOLOF_CD = B.TOLOF_CD and A.WORK_NO = B.WORK_NO and A.VHCL_PROS_NO = B.VHCL_PROS_NO
#     -- where A.WORK_DATES='2025-08-01' and A.TOLOF_CD='01'
# """

_VEHICLE_IMAGE_LIST_SQL1: str = """
    select 
        WORK_DATES as word_dates,
        TOLOF_CD as tolof_cd,
        WORK_NO as work_no,
        VHCL_PROS_NO as vhcl_proc_no,
        VHCL_FRSD_PCTR1_IMG as vhimg,
        CRGW_RECG_FRSD_VHNO as vhno
    from t_iima_bbs_pctr
    -- where A.WORK_DATES='2025-08-01' and A.TOLOF_CD='01'
"""

# _VEHICLE_IMAGE_LIST_SQL2: str = """
#     select
#         A.WORK_DATES as word_dates,
#         A.TOLOF_CD as tolof_cd,
#         A.WORK_NO as work_no,
#         A.VHCL_PROS_NO as vhcl_proc_no,
#         B.VHCL_BKSD_PCTR_IMG as vhimg,
#         A.CRGW_RECG_FRSD_VHNO as vhno
#     from t_iima_pctr_rrecg01p1 A inner join t_iima_pctr_rrecg_img01p1 B on
#         A.WORK_DATES = B.WORK_DATES and A.TOLOF_CD = B.TOLOF_CD and A.WORK_NO = B.WORK_NO and A.VHCL_PROS_NO = B.VHCL_PROS_NO
# """

_VEHICLE_IMAGE_LIST_BLACK: str = """
    select 
        id,
        VHCL_FRSD_PCTR1_IMG as vhimg1,
        VHCL_BKSD_PCTR1_IMG as vhimg2,
    from t_iima_bbs_pctr
    where A.WORK_DATES='2025-08-01'
"""



_VEHICLE_IMAGE_LIST_SQL2: str = """
    select 
        WORK_DATES as word_dates,
        TOLOF_CD as tolof_cd,
        WORK_NO as work_no,
        VHCL_PROS_NO as vhcl_proc_no,
        VHCL_BKSD_PCTR1_IMG as vhimg,
        CRGW_RECG_FRSD_VHNO as vhno
    from t_iima_bbs_pctr
    -- where A.WORK_DATES='2025-08-01' and A.TOLOF_CD='01'
"""

_VEHICLE_IMAGE_LIST_SQL_LIST: List[str] = [
    _VEHICLE_IMAGE_LIST_SQL1,
    _VEHICLE_IMAGE_LIST_SQL2
]


class VectorDbManager:
    def __init__(self):
        # self._vector_db = SimpleVectorDatabase.get_db("front")
        self._vector_db_front = BlackVectorDatabase.get_db("front")
        self._vector_db_back = BlackVectorDatabase.get_db("back")
        self.running: bool = False
        self.progress: float = 0
        self._background_thread: threading.Thread = None

    def get_progress(self) -> (bool, float):
        return self.running, self.progress

    def create_vectordb_background(self) -> bool:
        """
        Start creating vector database in background thread.
        Returns True if started successfully, False if already running.
        """
        if self.running:
            log_utils.write_slog(f"VectorDB creation already running. Progress: {self.progress:.2f}%")
            return False

        # Reset progress for new execution
        self.progress = 0

        # Start background thread
        self._background_thread = threading.Thread(target=self._create_vectordb_worker, daemon=True)
        self._background_thread.start()
        log_utils.write_slog(f"VectorDB creation started in background thread")
        return True

    def _create_vectordb_worker(self) -> None:
        """Internal worker method that runs in background thread"""
        try:
            # 메모리 집약적 작업을 위한 가비지 컬렉션 강제 실행
            import gc
            gc.collect()
            
            self.create_vectordb_sync()
            
            # 작업 완료 후 메모리 정리
            gc.collect()
        except Exception as e:
            self.running = False
            log_utils.write_slog(f"Background VectorDB creation failed. Error: {str(e)}")
            log_utils.write_slog_trace(e)

    def create_vectordb_sync(self) -> bool:
        """Synchronous implementation of vector database creation"""
        if self.running:
            return False

        self.running = True
        try:
            
            log_utils.write_slog(f"======== Start to create VectorDB ========")
            self._vector_db.reset_db()
            log_utils.write_slog(f"delete previous VectorDB files.")

            progress1_step: float = 100 / len(_VEHICLE_IMAGE_LIST_SQL_LIST)
            for sql_idx, sql in enumerate(_VEHICLE_IMAGE_LIST_SQL_LIST, 1):
                progress1_base: int = int((sql_idx - 1) * progress1_step)

                results: list[Dict[str, Any]] = db_utils.select_sql(sql)
                total_count: int = len(results)

                log_utils.write_slog(f"VectorDB Indexing start. target: '{total_count}'")

                progress2_step: float = progress1_step / len(results)

                # if 
                for image_idx, record in enumerate(results, 1):
                    try:
                        work_dates: str = record.get("word_dates")
                        tolof_cd: str = record.get("tolof_cd")
                        work_no: str = record.get("work_no")
                        vhcl_pros_no: int = record.get("vhcl_proc_no")
                        vhimg: bytes = record.get("vhimg")
                        vhno: str = record.get("vhno")
                        pgthr_id: str = str_utils.get_pgthr_id_by_pgthr_elements(work_dates, tolof_cd, work_no, vhcl_pros_no)
                        image_name: str = str_utils.get_image_name_by_pgthr_elements(work_dates, tolof_cd, work_no, vhcl_pros_no, (sql_idx == 1))
                        vhcls = database_service.get_vehicle_type_by_vhno(vhno)


                        # 메타데이터 생성
                        metadata = {
                            'pgthr_id': pgthr_id,
                            'image_name': image_name,
                            'vhno': vhno,
                            'vhcls': vhcls,
                        }

                        self.progress = progress1_base + (image_idx - 1) * progress2_step

                        if image_idx % 100 == 0:
                            log_utils.write_slog(f"  ** added images [{image_idx}/{total_count}] : progress= {self.progress:.2f}%")
                        self._vector_db.add_vector(vhimg, metadata)

                    except Exception as img_error:
                        log_utils.write_slog(f"⚠️ 이미지 처리 실패 (idx: {image_idx}): {img_error}")

                        continue

                # 벡터 데이터베이스 저장   
                self._vector_db_front.save_index()
                self._vector_db_back.save_index()
                log_utils.write_slog(f"VectorDB Indexing finished. added: '{total_count}' -> VectorDB Size: {self._vector_db.get_index_size()}")

            self.progress = 100
            self.running = False
            
            # VehicleDetector 통계 수집 및 출력
            try:
                vehicle_stats = self._vector_db.vehicle_detector.get_statistics()
                log_utils.write_slog(f"======== OpenVINO VehicleDetector Statistics ========")
                log_utils.write_slog(f"  총 요청 수: {vehicle_stats['total_requests']:,}개")
                log_utils.write_slog(f"  검출 성공: {vehicle_stats['successful_detections']:,}개")
                log_utils.write_slog(f"  검출 실패: {vehicle_stats['failed_detections']:,}개")
                log_utils.write_slog(f"  성공률: {vehicle_stats['success_rate']:.2f}%")
                log_utils.write_slog(f"=====================================================")
            except Exception as stat_error:
                log_utils.write_slog(f"⚠️ VehicleDetector 통계 조회 실패: {stat_error}")
            
            # 통계 수집 종료
            final_index_size = self._vector_db.get_index_size()
            
            # 종합 통계 보고서 출력
            log_utils.write_slog(f"======== Success to create VectorDB ========")
            log_utils.write_slog(f"Total VectorDB Size: {final_index_size} : progress= {self.progress:.2f}%")
            log_utils.write_slog(f"")
            
            return True

        except Exception as e:
            self.running = False
            log_utils.write_slog(f"Failed to create VectorDB. Error: {str(e)}")
            log_utils.write_slog_trace(e)
            return False


    def search(self, 
               image_bytes: bytes,
               vhno1: str = None,
               vhno2: str = None, 
               k: int = 10) -> List[Tuple[float, Dict[str, Any]]]:
        """
        query 이미지와 vhno_query를 받아서 유사한 차량 번호 Top K(10)개 리턴
        
        Args:
            image_bytes: 쿼리 이미지 바이트 데이터
            k: 반환할 결과 수
            vhno1: 쿼리 이미지의 vhno1(미확정번호)
            vhno2: 쿼리 이미지의 vhno2(미확정번호)
            source_info: 이미지 출처/메타데이터 (야간 이미지 추적용)
            
        Returns:
            [(유사도 점수, 메타데이터), ...] 리스트 (Top K개)
            - 메타데이터에 'vhcls' (추정 차종) 포함
        """
        # 검색 시간 측정
        search_start = time.time()
        has_vhno = bool(vhno1 or vhno2)
        
        # black_vector_db.search()는 List[Tuple[float, Dict[str, Any]]] 반환
        results = self._vector_db_front.search(image_bytes, vhno1, vhno2, k)
        results = self._vector_db_back.search(image_bytes, vhno1, vhno2, k)
        
        # 검색 통계 기록
        search_time = time.time() - search_start
        
        return results     

manager = VectorDbManager()
