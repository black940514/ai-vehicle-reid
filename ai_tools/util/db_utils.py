from typing import Dict, Any

import pandas as pd
import sqlalchemy

from config import env


class DbManager:
    _db_engine = None

    def __init__(self) -> None:
        pass

    @staticmethod
    def get_engine() -> sqlalchemy.engine:
        if DbManager._db_engine is None:
            DbManager._db_engine = sqlalchemy.create_engine(
                f"mysql+pymysql://{env.db_username}:{env.db_password}@{env.db_host}/{env.db_database}",
                # "mysql+pymysql://scion:scion1234@127.0.0.1:3301/scion",
                poolclass=sqlalchemy.pool.QueuePool,  # 커넥션 풀 클래스
                pool_size=10,  # 풀에서 유지할 연결 수
                max_overflow=20,  # 풀 크기 초과시 허용되는 추가 연결 수
                pool_timeout=30,  # 풀에서 연결을 가져오기 위한 대기 시간 (초)
                pool_recycle=1800,  # 연결이 재활용되기 전의 최대 생존 시간 (초)
                pool_pre_ping=True  # 연결이 유효한지 사전에 확인
            )
        return DbManager._db_engine

    @staticmethod
    def close() -> None:
        DbManager._db_engine.dispose()
        DbManager._db_engine = None


# ##################################################
# Static Methods
# ##################################################
def _insert_or_update_df(table_name: str, df: pd.DataFrame, replace: bool, include_index: bool = False) -> None:
    if replace:
        if_exists = "replace"
    else:
        if_exists = "append"

    # try:
    if not df.empty:
        df.to_sql(table_name, con=DbManager.get_engine(), if_exists=if_exists, index=include_index)


def insert_df(table_name: str, df: pd.DataFrame, include_index: bool = False) -> None:
    _insert_or_update_df(table_name, df, False, include_index)


def update_df(table_name: str, df: pd.DataFrame, include_index: bool = False) -> None:
    _insert_or_update_df(table_name, df, True, include_index)


def update_query(query: str, data: dict) -> None:
    with DbManager.get_engine().begin() as connection:  # transaction
        connection.execute(sqlalchemy.text(query), data)
        connection.commit()


def execute_sql(query: str) -> None:
    with DbManager.get_engine().begin() as connection:  # transaction
        connection.execute(sqlalchemy.text(query))
        connection.commit()


def select_sql(query: str, params=None) -> list[Dict[str, Any]]:
    df: pd.pandas = pd.read_sql_query(query, DbManager.get_engine(), params=params)
    return df.to_dict('records')


def select_sql_offset(query: str, offset: int = 0, limit: int = 100, params=None) -> list[Dict[str, Any]]:
    """
    Execute SQL query with offset and limit for pagination.

    Args:
        query: SQL query string (should NOT include LIMIT/OFFSET clauses)
        offset: Number of rows to skip (default: 0)
        limit: Maximum number of rows to return (default: 100)
        params: Optional query parameters dictionary

    Returns:
        List of dictionaries representing query results

    Example:
        results = select_sql_offset(
            "SELECT * FROM t_iima_vhcl_info01m1 WHERE PROS_VHNO LIKE %(pattern)s",
            offset=0,
            limit=50,
            params={"pattern": "강원%"}
        )
    """
    # Add LIMIT and OFFSET to the query
    paginated_query = f"{query.rstrip(';')} LIMIT {limit} OFFSET {offset}"

    df: pd.pandas = pd.read_sql_query(paginated_query, DbManager.get_engine(), params=params)
    return df.to_dict('records')
