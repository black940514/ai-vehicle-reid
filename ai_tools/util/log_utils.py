import json
import logging
import time
from functools import wraps
from logging.handlers import TimedRotatingFileHandler

from fastapi import Request

from config import env

_LOG_DIR = f"/var/log/{env.app_name}"

# ##################################################
# slog - system log
# ##################################################
slog_handler = TimedRotatingFileHandler(
    f"{_LOG_DIR}/{env.app_name}_system.log",  # 로그 파일 이름
    when='midnight',  # 매일 자정에 롤링
    interval=1,  # 인터벌, 'midnight'와 함께 사용
    backupCount=7,  # 최대 백업 파일 개수
    encoding='utf-8'  # 파일 인코딩 설정
)
slog_handler.setFormatter(logging.Formatter(u'%(asctime)s [%(levelname)s] %(message)s'))
slog = logging.getLogger('system_log')
slog.setLevel(logging.DEBUG)
slog.addHandler(slog_handler)


def write_slog(msg: str) -> None:
    if env.slog_enable:
        slog.info(msg)


def write_slog_trace(e: Exception) -> None:
    if env.slog_enable:
        slog.exception("StackTrace Info")


# ##################################################
# alog - access log
# ##################################################
alog_handler = TimedRotatingFileHandler(
    f"{_LOG_DIR}/{env.app_name}_access.log",  # 로그 파일 이름
    when='midnight',  # 매일 자정에 롤링
    interval=1,  # 인터벌, 'midnight'와 함께 사용
    backupCount=7,  # 최대 백업 파일 개수
    encoding='utf-8'  # 파일 인코딩 설정
)
alog_handler.setFormatter(logging.Formatter(u'%(asctime)s [%(levelname)s] %(message)s'))
alog = logging.getLogger('access_log')
alog.setLevel(logging.DEBUG)
alog.addHandler(alog_handler)


def write_alog(msg: str) -> None:
    if env.alog_enable:
        alog.info(msg)
    write_slog(msg)


body_max_size = 50


def access_log(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()
        request = None

        # Request 객체 찾기
        for arg in args:
            if isinstance(arg, Request):
                request = arg
                break

        # kwargs에서 Request 찾기
        if not request:
            for key, value in kwargs.items():
                if isinstance(value, Request):
                    request = value
                    break

        # Request 정보 로깅
        if not request:
            write_alog(f"REST_REQ")

            # 실제 함수 실행
            result = await func(*args, **kwargs)
            execution_time = round((time.time() - start_time) * 1000, 2)  # ms
            write_alog(f"REST_RES | Time: {execution_time}ms | Response: {result}")
        else:
            client_ip = request.client.host if request.client else "unknown"
            method = request.method
            url = str(request.url)

            # Request body 처리 (POST 등의 경우)
            body_info = ""
            if hasattr(request, '_body'):
                body = await request.body()
                if body:
                    # body_info = f"Body: {body.decode('utf-8')[:body_max_size]}..."  # 500자까지만
                    body_info = f"Body: {body.decode('utf-8')}"
            write_alog(f"REST_REQ | {client_ip} | {method} {url} | {body_info}")

            try:
                # 실제 함수 실행
                result = await func(*args, **kwargs)
                execution_time = round((time.time() - start_time) * 1000, 2)  # ms

                # Response 정보 로깅
                if request:
                    response_info = ""
                    if hasattr(result, 'dict'):
                        # Pydantic 모델인 경우
                        response_info = json.dumps(result.model_dump(), ensure_ascii=False, default=str)[:body_max_size]
                    elif isinstance(result, dict):
                        response_info = json.dumps(result, ensure_ascii=False, default=str)[:body_max_size]
                    else:
                        response_info = str(result)[:body_max_size]

                    write_alog(f"REST_RES | {client_ip} | {method} {url} | Status: 200 | Time: {execution_time}ms | Response: {response_info}")

                return result

            except Exception as e:
                write_slog_trace(e)

                # 에러 발생 시간 계산
                execution_time = round((time.time() - start_time) * 1000, 2)  # ms

                # 에러 정보 로깅
                if request:
                    status_code = getattr(e, 'status_code', 500)
                    error_detail = getattr(e, 'detail', str(e))

                    write_alog(f"REST_RES ERROR | {client_ip} | {method} {url} | Status: {status_code} | Time: {execution_time}ms | Error: {error_detail}")
                raise

    return wrapper


def access_mcp_log(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        start_time = time.time()

        # kwargs 내용 출력
        kwargs_log: dict = {}
        for key, value in kwargs.items():
            if isinstance(value, str):
                if len(value) > 20:
                    kwargs_log[key] = value[:20] + '...'
                else:
                    kwargs_log[key] = value
            else:
                kwargs_log[key] = "<object...>"

        write_alog(f"MCP_REQ {func.__module__}.{func.__name__}: {kwargs_log}")

        try:
            # 실제 함수 실행
            result = await func(*args, **kwargs)

            execution_time = round((time.time() - start_time) * 1000, 2)  # ms
            write_alog(f"MCP_RES {func.__module__}.{func.__name__}: {kwargs_log} -> '{result}' | T:{execution_time}ms")

            return result

        except Exception as e:
            write_slog_trace(e)

            error_detail = getattr(e, 'detail', str(e))
            execution_time = round((time.time() - start_time) * 1000, 2)  # ms
            write_alog(f"MCP_RES {func.__module__}.{func.__name__}: {kwargs_log} -> ERROR: {error_detail} | T:{execution_time}ms")
            raise

    return wrapper
