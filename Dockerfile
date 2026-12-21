FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install -r requirements.txt

COPY . .

CMD flask --app "job_tracker:create_app('production')" db upgrade && exec gunicorn --bind "0.0.0.0:${PORT:-8000}" "job_tracker:create_app('production')"