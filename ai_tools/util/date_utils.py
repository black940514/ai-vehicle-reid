import pandas as pd


def now() -> pd.Timestamp:
    # return pd.Timestamp.now(tz='Asia/Seoul')
    return pd.Timestamp.now()


def today() -> pd.Timestamp:
    return now().normalize()


def now_str() -> str:
    return datetime_to_str(now())


def now_str2() -> str:
    return datetime_to_str2(now())


def today_str() -> str:
    return date_to_str(today())


def today_str2() -> str:
    return date_to_str2(today())


def date_to_str(dt: pd.Timestamp) -> str:
    return dt.strftime("%Y-%m-%d")


def date_to_str2(dt: pd.Timestamp) -> str:
    return dt.strftime("%Y%m%d")


def datetime_to_str(dt: pd.Timestamp) -> str:
    return dt.strftime("%Y-%m-%d %H:%M:%S")


def datetime_to_str2(dt: pd.Timestamp) -> str:
    return dt.strftime("%Y%m%d%H%M%S")


def month_to_str(dt: pd.Timestamp) -> str:
    return dt.strftime("%Y-%m")


def str_to_date(dt_str: str) -> pd.Timestamp:
    return pd.to_datetime(dt_str, format="%Y-%m-%d")


def str_to_datetime(dt_str: str) -> pd.Timestamp:
    return pd.to_datetime(dt_str, format="%Y-%m-%d %H:%M:%S")
