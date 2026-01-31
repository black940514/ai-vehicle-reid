from typing import List, Tuple, Dict, Any

import database_service
from config import env
from cv import vector_db_manager
from util import log_utils, str_utils, tool_utils
from util.tool_utils import check_vhno


class Tool3Service:
    def create_index(self) -> bool:
        return vector_db_manager.manager.create_vectordb_background()

    def create_index_sync(self) -> bool:
        return vector_db_manager.manager.create_vectordb_sync()

    def get_indexing_progress(self) -> (bool, float):
        return vector_db_manager.manager.get_progress()

    def search_two_vehicle_number_for_similar_vehicle(self, request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: str) -> (str, str, str, str):
        # vhno, target_class_cd
        (_, _, _, vhno_f1, vhno_b1, vhno_f2, vhno_b2, target_class_cd) = database_service.get_vhno_by_pgthr_elements(work_dates, tolof_cd, work_no, vhcl_pros_no)
        vhno_f1, vhno_b1, vhno_f2, vhno_b2 = map(tool_utils.normalize_vhno, [vhno_f1, vhno_b1, vhno_f2, vhno_b2])

        vhno_front: str = None
        vhno_back: str = None
        vhno: str = None

        # Step 1: revision 'front' vehicle number
        is_front: bool = True
        code1: str = 'R9'
        match target_class_cd:
            case "11" | "12" | "13" | "14" | "21":
                vhno_front = vhno_f1
                code1 = 'R1'
            case "15" | "16" | "17" | "22":
                (vhno_front, code1) = self.search_vehicle_number_for_similar_vehicle(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no)
            case _:
                vhno_front = None
                code1 = 'A1'

        # Step 2: revision 'back' vehicle number
        is_front = False
        code2: str = 'R9'
        match target_class_cd:
            case "11" | "12" | "15" | "16" | "31":
                vhno_back = vhno_b1
                code2 = 'R1'
            case "13" | "14" | "17" | "32":
                (vhno_back, code2) = self.search_vehicle_number_for_similar_vehicle(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no)
            case _:
                vhno_back = None
                code2 = 'A1'

        # Step 3: determine 'vhno' with 'vhno_front' and 'vhno_back'
        code3: str = 'R9'
        match target_class_cd:
            case "11" | "12" | "13" | "14" | "15" | "16" | "17" | "18":
                if not vhno_front:
                    vhno = None
                    code3 = 'C1'
                elif not vhno_back:
                    vhno = None
                    code3 = 'C2'
                elif vhno_front == vhno_back:
                    vhno = vhno_front
                    code3 = 'R1'
                else:  # front != back
                    # 1) 전면/후면 번호의 유사도 측정
                    # 2) 전면 번호의 '견인' 차종체크
                    vhno = None
                    code3 = 'C5'

            case "21" | "22" | "23":
                if vhno_front:
                    vhno = vhno_front
                    code3 = 'R1'
                else:
                    vhno = None
                    code3 = 'C5'

            case "31" | "32" | "33":
                if vhno_back:
                    vhno = vhno_back
                    code3 = 'R1'
                else:
                    vhno = None
                    code3 = 'C5'
            case _:
                vhno = None
                code3 = 'C5'

        # final code
        code123: str = f"{code1}{code2}{code3}"
        return vhno, vhno_front, vhno_back, code123

    def search_vehicle_number_for_similar_vehicle(self, request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: str) -> (str, str):
        similar_vehicles, code = self._search_similar_vehicles(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no)
        if code != 'R1':
            return None, code
        if len(similar_vehicles) > 0:
            vehicle_info: Dict[str, Any] = similar_vehicles[0][1]
            vhno: str = vehicle_info.get("vhno")
            log_utils.write_slog(f"similar vehicle found: vhno='{vhno}'")
            return vhno, code
        else:
            log_utils.write_slog(f"similar vehicle not found.")
            return None, code

    def search_vehicle_type_code_for_similar_vehicle(self, request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: str) -> (str, str):
        similar_vehicles, code = self._search_similar_vehicles(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no)
        if code != 'R1':
            return None, code
        if len(similar_vehicles) > 0:
            vehicle_info: Dict[str, Any] = similar_vehicles[0][1]
            vhcls: str = vehicle_info.get("vhcls")
            log_utils.write_slog(f"similar vehicle found: vhcls='{vhcls}'")
            return vhcls, code
        else:
            log_utils.write_slog(f"similar vehicle not found.")
            return None, code

    def _search_similar_vehicles(self, request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: str) -> (List[Tuple[float, Dict[str, Any]]], str):
        k: int = env.tool3_search_count

        # vehicle images
        (vehicle_front_bytes, vehicle_back_bytes) = database_service.get_images_bytes_by_pgthr_elements(work_dates, tolof_cd, work_no, vhcl_pros_no)

        # vhno
        (_, _, _, vhno_f1, vhno_b1, vhno_f2, vhno_b2, _) = database_service.get_vhno_by_pgthr_elements(work_dates, tolof_cd, work_no, vhcl_pros_no)
        vhno_f1, vhno_b1, vhno_f2, vhno_b2 = map(tool_utils.normalize_vhno, [vhno_f1, vhno_b1, vhno_f2, vhno_b2])

        check_vhno_f: bool = tool_utils.check_vhno(vhno_f1) or tool_utils.check_vhno(vhno_f2)
        check_vhno_b: bool = tool_utils.check_vhno(vhno_b1) or tool_utils.check_vhno(vhno_b2)
        if not check_vhno_f:
            return [], 'A2'

        results: List[Tuple[float, Dict[str, Any]]] = []
        # search similar images with vehicle 'front' image
        if vehicle_front_bytes:
            vehicle_front_image_name: str = str_utils.get_image_name_by_pgthr_elements(work_dates, tolof_cd, work_no, vhcl_pros_no, True)
            results_front: List[Tuple[float, Dict[str, Any]]] = vector_db_manager.manager.search(vehicle_front_bytes, vhno_f1, vhno_f2, k)
            results = results + results_front

            for idx, (score, vehicle_info) in enumerate(results_front):
                log_utils.write_slog(f"tool3_search_f: {idx}:{score:.4f}, info={vehicle_info}")
                database_service.insert_tool_exec_log(  # db history: MCP tool log
                    request_id=request_id, tool_number="tool3", tool_name="유사차량검색_by이미지_F", input1_image_name=vehicle_front_image_name,
                    output1_value=vehicle_info.get("vhno"), output2_value=str(f"{idx}:{score:.4f}"), output3_value=vehicle_info.get("pgthr_id"), output1_image_name=vehicle_info.get("image_name"))

        # search similar images with vehicle 'back' image
        if vehicle_back_bytes:
            vehicle_back_image_name: str = str_utils.get_image_name_by_pgthr_elements(work_dates, tolof_cd, work_no, vhcl_pros_no, False)
            results_back: List[Tuple[float, Dict[str, Any]]] = vector_db_manager.manager.search(vehicle_back_bytes, vhno_b1, vhno_b2, k)
            results = results + results_back

            for idx, (score, vehicle_info) in enumerate(results_back):
                log_utils.write_slog(f"tool3_search_b: {idx}:{score:.4f}, info={vehicle_info}")
                database_service.insert_tool_exec_log(  # db history: MCP tool log
                    request_id=request_id, tool_number="tool3", tool_name="유사차량검색_by이미지_B", input1_image_name=vehicle_back_image_name,
                    output1_value=vehicle_info.get("vhno"), output2_value=str(f"{idx}:{score:.4f}"), output3_value=vehicle_info.get("pgthr_id"), output1_image_name=vehicle_info.get("image_name"))

        # sort with score
        sorted_results = sorted(results, key=lambda x: x[0])
        return sorted_results, 'R1'


service = Tool3Service()
