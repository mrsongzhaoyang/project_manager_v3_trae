FROM python:3.9-slim

WORKDIR /app

RUN echo 'deb https://mirrors.aliyun.com/debian trixie main' > /etc/apt/sources.list && \
    echo 'deb https://mirrors.aliyun.com/debian trixie-updates main' >> /etc/apt/sources.list && \
    echo 'deb https://mirrors.aliyun.com/debian-security trixie-security main' >> /etc/apt/sources.list

RUN apt-get update && apt-get install -y \
    gcc \
    python3-dev \
    pkg-config \
    default-libmysqlclient-dev \
    file \
    make \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple && \
    pip config set global.trusted-host pypi.tuna.tsinghua.edu.cn

COPY requirements.txt .
RUN pip install --upgrade pip && pip install mysqlclient && pip install -r requirements.txt && pip install gunicorn gevent

COPY . .

ENV DJANGO_SETTINGS_MODULE=config.settings_production

RUN python manage.py collectstatic --noinput

EXPOSE 8000

CMD ["gunicorn", "--workers=4", "--worker-class=gevent", "--bind=0.0.0.0:8000", "config.wsgi:application"]
