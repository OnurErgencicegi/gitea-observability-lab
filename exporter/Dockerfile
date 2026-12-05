FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir opentelemetry-sdk opentelemetry-exporter-otlp-proto-http
COPY exporter.py .
USER nobody
CMD ["python", "-u", "exporter.py"]
