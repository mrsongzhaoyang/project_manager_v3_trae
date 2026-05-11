FROM python:3.9-slim

WORKDIR /app

RUN sed -i 's/deb.debian.org/mirrors.ustc.edu.cn/g' /etc/apt/sources.list && \
    apt-get update && apt-get install -y gcc python3-dev default-libmysqlclient-dev && \
    rm -rf /var/lib/apt/lists/*

RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt && \
    pip install gunicorn gevent

COPY . .

ENV DJANGO_SETTINGS_MODULE=config.settings_production

RUN python manage.py collectstatic --noinput

EXPOSE 8000

CMD ["gunicorn", "--workers=4", "--worker-class=gevent", "--bind=0.0.0.0:8000", "config.wsgi:application"]