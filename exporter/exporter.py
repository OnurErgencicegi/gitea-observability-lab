"""Gitea'nın sağlık adresini yoklayıp sonucu Prometheus formatında sunar."""
import os
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

try:
    from opentelemetry import trace
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
except ImportError:  # paketler yoksa tracing kapalı çalışır
    trace = None

TARGET_URL = os.environ.get("TARGET_URL", "http://localhost:3000/api/healthz")


def setup_tracing():
    if trace and os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT"):
        provider = TracerProvider()
        provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
        trace.set_tracer_provider(provider)


def traced_check(url):
    """check() çağrısını bir span içine alır ve sonucu loglar."""
    if not trace:
        up, seconds = check(url)
    else:
        with trace.get_tracer(__name__).start_as_current_span("gitea-health-check") as span:
            up, seconds = check(url)
            span.set_attribute("gitea.up", up)
            if not up:
                span.set_status(trace.StatusCode.ERROR)
    print(f"health up={int(up)} duration={seconds:.4f}", flush=True)
    return up, seconds


def check(url, timeout=5):
    """(ayakta_mi, saniye) döndürür."""
    start = time.monotonic()
    try:
        with urllib.request.urlopen(url, timeout=timeout) as response:
            up = response.status == 200
    except OSError:  # bağlantı hatası, zaman aşımı, HTTP 4xx/5xx
        up = False
    return up, time.monotonic() - start


def render(up, seconds):
    return (
        "# TYPE gitea_health_up gauge\n"
        f"gitea_health_up {int(up)}\n"
        "# TYPE gitea_health_duration_seconds gauge\n"
        f"gitea_health_duration_seconds {seconds:.4f}\n"
    )


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/metrics":
            self.send_error(404)
            return
        body = render(*traced_check(TARGET_URL)).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; version=0.0.4")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


if __name__ == "__main__":
    setup_tracing()
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
