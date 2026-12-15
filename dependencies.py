from typing import Annotated
from fastapi import Request, Depends


def get_configs(request: Request) -> dict:
    return request.app.state.configs

ConfigsDep = Annotated[dict, Depends(get_configs)]  # Annotated[参数类型, 附加描述信息]

def get_unverify_timeout(configs: ConfigsDep) -> int:
    return configs["unverify_timeout"]

UnverifyTimeoutDep = Annotated[int, Depends(get_unverify_timeout)]