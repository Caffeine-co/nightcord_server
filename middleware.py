from time import perf_counter
from fastapi import Request


async def request_logger(request: Request, call_next):
    start = perf_counter()
    response = await call_next(request)
    elapsed = (perf_counter() - start) * 1000
    print(f"{request.method} {request.url.path} {response.status_code} {elapsed:.2f}ms")
    """
    GET /v1/health 200 4.80ms
    INFO:     127.0.0.1:63569 - "GET /v1/health HTTP/1.1" 200 OK
    两条日志语意重复，可通过启动参数 --no-access-log 关闭 Uvicorn 的访问日志
    """
    response.headers["X-Process-Time-Ms"] = f"{elapsed:.2f}"
    return response