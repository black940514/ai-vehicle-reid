import database_service
from config import env
from cv.black_similarity_checker_tool2 import BlackSimilarityChecker
from util import log_utils


class Tool2Service:
    def __init__(self):
        self.similarity_checker = BlackSimilarityChecker.get_checker()

    def search_two_vehicle_number_for_nearby_vehicles(self, request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: str) -> (str, str, str, str):
        # vhno, target_class_cd
        (_, _, _, _, _, _, _, target_class_cd) = database_service.get_vhno_by_pgthr_elements(work_dates, tolof_cd, work_no, vhcl_pros_no)

        vhno_front: str = None
        vhno_back: str = None
        vhno: str = None
        # code: str = RevisionResult.COMPLETE

        # Step1: revision 'front' vehicle number
        is_front = True
        match target_class_cd:
            case "18" | "23":
                (vhno_front, _) = self.search_vehicle_number_for_nearby_vehicles(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no, is_front)
            case _:
                vhno_front = None

        # Step2: revision 'back' vehicle number
        is_front = False
        match target_class_cd:
            case "18" | "33":
                (vhno_back, _) = self.search_vehicle_number_for_nearby_vehicles(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no, is_front)
            case _:
                vhno_back = None

        # Step3: determine 'vhno' with 'vhno_front' and 'vhno_back'
        match target_class_cd:
            case "11" | "12" | "13" | "14" | "15" | "16" | "17" | "18":
                if vhno_front and vhno_back and vhno_front == vhno_back:
                    vhno = vhno_front
                else:
                    vhno = None

            case "21" | "22" | "23":
                if vhno_front:
                    vhno = vhno_front
                else:
                    vhno = None

            case "31" | "32" | "33":
                if vhno_back:
                    vhno = vhno_back
                else:
                    vhno = None
            case _:
                vhno = None

        return vhno, vhno_front, vhno_back, "R9"

    def search_vehicle_number_for_nearby_vehicles(self, request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: str, is_front: bool) -> (str, str):
        found_vhno = self.check_similarity(request_id, work_dates, tolof_cd, work_no, vhcl_pros_no, is_front)

        if found_vhno:
            return found_vhno, "R9"
        else:
            return None, "R9"

    def check_similarity(self, request_id: str, work_dates: str, tolof_cd: str, work_no: str, vhcl_pros_no: str, is_front: bool) -> str:
        similarity_threshold = env.tool2_similarity_threshold

        # current vehicle
        (current_vehicle_front, current_vehicle_back) = database_service.get_images_bytes_by_pgthr_elements(work_dates, tolof_cd, work_no, int(vhcl_pros_no))
        current_vehicle_front_image_name = f"img_f_{work_dates}_{tolof_cd}_{work_no}_{vhcl_pros_no}"
        current_vehicle_back_image_name = f"img_b_{work_dates}_{tolof_cd}_{work_no}_{vhcl_pros_no}"

        if is_front:  # Front - checking before_vehicle (vhcl_pros_no -1)
            before_vhcl_pros_no: int = int(vhcl_pros_no) - 1
            (before_vehicle_front, _) = database_service.get_images_bytes_by_pgthr_elements(work_dates, tolof_cd, work_no, before_vhcl_pros_no)
            (_, before_vhno_front, _, _, _, _, _, _) = database_service.get_vhno_by_pgthr_elements(work_dates, tolof_cd, work_no, before_vhcl_pros_no)
            before_vehicle_front_image_name = f"img_f_{work_dates}_{tolof_cd}_{work_no}_{before_vhcl_pros_no}"

            if current_vehicle_front and before_vehicle_front and before_vhno_front:
                is_same, similarity = self.similarity_checker.is_same_vehicle(current_vehicle_front, before_vehicle_front, similarity_threshold)
                log_utils.write_slog(f"tool2_similar_f: {current_vehicle_front_image_name}<->{before_vhcl_pros_no}: checking -> same?: {is_same}")

                database_service.insert_tool_exec_log(  # db history: MCP tool log
                    request_id=request_id, tool_number="tool2", tool_name="이전이미지비교_F", input1_image_name=current_vehicle_front_image_name,
                    output1_value=str(is_same), output2_value=f"{similarity:.4f}", output1_image_name=before_vehicle_front_image_name)
                if is_same:
                    return before_vhno_front
            else:
                log_utils.write_slog(f"tool2_similar_f: {current_vehicle_front_image_name}<->{before_vhcl_pros_no}: no checking")

                database_service.insert_tool_exec_log(  # db history: MCP tool log
                    request_id=request_id, tool_number="tool2", tool_name="이전이미지비교_F", input1_image_name=current_vehicle_front_image_name,
                    output1_value=str(False), output2_value="실행조건 불충족")
                return None


        else:  # Back - checking after_vehicle (vhcl_pros_no +1)
            after_vhcl_pros_no: int = int(vhcl_pros_no) + 1
            (_, after_vehicle_back) = database_service.get_images_bytes_by_pgthr_elements(work_dates, tolof_cd, work_no, after_vhcl_pros_no)
            (_, _, after_vhno_back, _, _, _, _, _) = database_service.get_vhno_by_pgthr_elements(work_dates, tolof_cd, work_no, after_vhcl_pros_no)
            after_vehicle_back_image_name = f"img_b_{work_dates}_{tolof_cd}_{work_no}_{after_vhcl_pros_no}"

            if current_vehicle_back and after_vehicle_back and after_vhno_back:
                is_same, similarity = self.similarity_checker.is_same_vehicle(current_vehicle_back, after_vehicle_back, similarity_threshold)
                log_utils.write_slog(f"tool2_similar_b: {current_vehicle_back_image_name}<->{after_vhcl_pros_no}: checking -> same?: {is_same}")

                database_service.insert_tool_exec_log(  # db history: MCP tool log
                    request_id=request_id, tool_number="tool2", tool_name="이후이미지비교_B", input1_image_name=current_vehicle_back_image_name,
                    output1_value=str(is_same), output2_value=f"{similarity:.4f}", output1_image_name=after_vehicle_back_image_name)
                if is_same:
                    return after_vhno_back
            else:
                log_utils.write_slog(f"tool2_similar_b: {current_vehicle_back_image_name}<->{after_vhcl_pros_no}: no checking")

                database_service.insert_tool_exec_log(  # db history: MCP tool log
                    request_id=request_id, tool_number="tool2", tool_name="이후이미지비교_B", input1_image_name=current_vehicle_back_image_name,
                    output1_value=str(False), output2_value="실행조건 불충족")
                return None

        # Not found
        return None


service = Tool2Service()
