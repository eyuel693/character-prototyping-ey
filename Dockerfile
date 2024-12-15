
FROM python:3.11-slim
WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir --default-timeout=300 -r requirements.txt

EXPOSE 5000

ENV FLASK_APP=run.py
ENV FLASK_RUN_HOST=0.0.0.0
ENV FLASK_RUN_PORT=5000

CMD ["flask", "run"]