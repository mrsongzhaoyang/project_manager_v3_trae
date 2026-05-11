"""统一 API 信封：{ code, message, data, errors? } —— 见 api-documentation.md §1.4"""


def ok(data=None, message='ok'):
    body = {'code': 0, 'message': message, 'data': data if data is not None else {}}
    return body


def err(code, message, errors=None, http_status=None):
    body = {'code': code, 'message': message}
    if errors is not None:
        body['errors'] = errors
    return body
