"""开发时常有人打开 http://127.0.0.1:8000/login，但 Django 只提供 API，导致 404。此处给出说明页。"""
from django.http import HttpResponse


def spa_frontend_hint(request):
    html = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>项目管理系统 · 后端 API</title></head>
<body style="font-family:system-ui,sans-serif;padding:24px;line-height:1.6;max-width:720px;margin:0 auto;">
<h1 style="color:#1e3a5f;">这是 Django 后端（API）</h1>
<p><strong>登录页面由前端 Vue 提供，不在 http://127.0.0.1:8000。</strong></p>
<p>请另外打开终端，在项目里执行：</p>
<pre style="background:#f1f5f9;padding:16px;border-radius:8px;overflow:auto;">cd frontend
npm run dev</pre>
<p>根据终端提示，在浏览器访问类似 <code>http://localhost:5173/login</code>（端口可能是 5174、5175 等）。</p>
<p>登录接口地址：<code>POST /api/v1/auth/login/</code>（由前端自动调用，无需手动打开）。</p>
<hr style="border:none;border-top:1px solid #e2e8f0;margin:24px 0;">
<p><a href="/admin/">进入 Django Admin</a></p>
</body></html>"""
    return HttpResponse(html)
