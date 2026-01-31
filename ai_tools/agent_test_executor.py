import asyncio
import sys
from typing import List, Dict, Any

from agent_fastapi import VehicleRevisionRequest, revision_execute
from util import db_utils, str_utils


async def test1_daily_all(work_dates: str) -> None:
    print(f"Starting test1_daily_all for work_dates: {work_dates}")

    # First, get total count
    count_query = f"""
            SELECT COUNT(*) as total
            FROM t_iima_bbs_pctr
            WHERE WORK_DATES = '{work_dates}'
        """
    count_result: List[Dict[str, Any]] = db_utils.select_sql(count_query)

    if not count_result or count_result[0].get('total', 0) == 0:
        print(f"No records found for work_dates: {work_dates}")
        return

    total_count = count_result[0].get('total', 0)
    print(f"Found {total_count} records to process")

    # Process each record sequentially (foreground execution)
    success_count = 0
    failed_count = 0

    # Batch size for pagination
    batch_size = 500
    offset = 0
    global_idx = 0

    while offset < total_count:
        print(f"\n--- Loading batch: offset {offset}, limit {batch_size} ---")

        # Query to get records in batches of 500
        query = f"""
                SELECT
                    WORK_DATES,
                    TOLOF_CD,
                    WORK_NO,
                    VHCL_PROS_NO,
                    CRGW_RECG_FRSD_VHNO,
                    CRGW_RECG_BKSD_VHNO,
                    RPCS_FRSD_VHNO,
                    RPCS_BKSD_VHNO,
                    TRGT_CLSFC_CD
                FROM t_iima_bbs_pctr
                WHERE WORK_DATES = '{work_dates}'
                ORDER BY TOLOF_CD, WORK_NO, VHCL_PROS_NO
                LIMIT {batch_size} OFFSET {offset}
            """

        results: List[Dict[str, Any]] = db_utils.select_sql(query)

        if not results:
            print(f"No more records at offset {offset}")
            break

        print(f"Processing {len(results)} records in current batch")

        for record in results:
            global_idx += 1
            try:
                # Generate unique request ID
                request_id = str_utils.new_request_id()

                # Extract record fields
                work_dates_val = str(record.get('WORK_DATES', ''))
                tolof_cd = record.get('TOLOF_CD', '')
                work_no = record.get('WORK_NO', '')
                vhcl_pros_no = record.get('VHCL_PROS_NO', 0)
                vhno_front1 = record.get('CRGW_RECG_FRSD_VHNO', '') or ''
                vhno_back1 = record.get('CRGW_RECG_BKSD_VHNO', '') or ''
                vhno_front2 = record.get('RPCS_FRSD_VHNO', '') or ''
                vhno_back2 = record.get('RPCS_BKSD_VHNO', '') or ''
                target_class_cd = record.get('TRGT_CLSFC_CD', '') or None

                print(
                    f"[{global_idx}/{total_count}] Processing: {work_dates_val}|{tolof_cd}|{work_no}|{vhcl_pros_no} "
                    f"(front1={vhno_front1}, back1={vhno_back1}, front2={vhno_front2}, back2={vhno_back2})"
                )

                # Create request object
                request = VehicleRevisionRequest(
                    work_dates=work_dates_val,
                    tolof_cd=tolof_cd,
                    work_no=work_no,
                    vhcl_pros_no=vhcl_pros_no,
                    vhno_front1=vhno_front1,
                    vhno_back1=vhno_back1,
                    vhno_front2=vhno_front2,
                    vhno_back2=vhno_back2,
                    target_class_cd=target_class_cd
                )

                # Execute revision in foreground (await)
                vhno, vhcls1, vhcls2, revision_state = await revision_execute(request_id, request)

                if vhno:
                    success_count += 1
                    print(
                        f"[{global_idx}/{total_count}] SUCCESS - request_id: {request_id}, "
                        f"vhno: {vhno}, vhcls1: {vhcls1}, vhcls2: {vhcls2}, state: {revision_state}"
                    )
                else:
                    failed_count += 1
                    print(
                        f"[{global_idx}/{total_count}] FAILED - request_id: {request_id}, "
                        f"No result returned"
                    )

            except Exception as e:
                failed_count += 1
                print(f"[{global_idx}/{total_count}] ERROR processing record: {str(e)}")
                import traceback
                traceback.print_exc()

        # Move to next batch
        offset += batch_size

    # Summary
    print(
        f"Test completed for work_dates: {work_dates} - "
        f"Total: {total_count}, Success: {success_count}, Failed: {failed_count}"
    )


async def main():
    if len(sys.argv) < 2:
        print("Usage: python agent_test_executor.py <work_dates>")
        print("Example: python agent_test_executor.py 2025-01-01")
        sys.exit(1)

    work_dates = sys.argv[1]

    # Validate date format (basic check)
    if len(work_dates) != 10 or work_dates[4] != '-' or work_dates[7] != '-':
        print("Error: work_dates must be in format YYYY-MM-DD")
        sys.exit(1)

    print(f"Starting agent test executor with work_dates: {work_dates}")

    await test1_daily_all(work_dates)

    print("Agent test executor completed")


if __name__ == "__main__":
    asyncio.run(main())
