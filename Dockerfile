FROM python:3.10-slim

WORKDIR /app

COPY src/bridge/bridge.py /app/bridge.py
COPY gcp-key.json /app/gcp-key.json

RUN pip install boto3 google-cloud-pubsub

ENV PYTHONUNBUFFERED=1

CMD ["python", "/app/bridge.py"]
