from rest_framework.renderers import JSONRenderer


class EnvelopeJSONRenderer(JSONRenderer):
    """
    若视图已返回带 code 的信封则原样输出；
    否则包装为 { code, message, data } —— api-documentation.md §1.4
    """

    def render(self, data, accepted_media_type=None, renderer_context=None):
        renderer_context = renderer_context or {}
        response = renderer_context.get('response')
        if response is not None and response.status_code == 204:
            return b''

        if data is not None and isinstance(data, dict) and 'code' in data:
            return super().render(data, accepted_media_type, renderer_context)

        wrapped = {'code': 0, 'message': 'ok', 'data': data}
        return super().render(wrapped, accepted_media_type, renderer_context)
