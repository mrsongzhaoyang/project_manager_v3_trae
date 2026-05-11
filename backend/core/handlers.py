from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.response import Response

from core.utils.response import err


def custom_exception_handler(exc, context):
    """DRF 异常转为统一信封。"""
    response = drf_exception_handler(exc, context)
    if response is None:
        return None

    status = response.status_code
    detail = response.data
    errors = None
    message = '请求处理失败'

    if isinstance(detail, dict):
        if 'detail' in detail:
            message = str(detail['detail'])
        else:
            errors = detail
            message = '参数校验失败'
    elif isinstance(detail, list):
        message = ', '.join(str(x) for x in detail)

    code_map = {
        400: 40001,
        401: 40101,
        403: 40301,
        404: 40401,
        409: 40901,
    }
    biz_code = code_map.get(status, 50001)

    payload = err(biz_code, message, errors=errors)
    return Response(payload, status=status)
