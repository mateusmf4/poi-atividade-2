import time
from flask import Flask, Response, g, request, jsonify
from prometheus_client import CONTENT_TYPE_LATEST, Histogram, generate_latest

app = Flask(__name__)

REQUISICOES = Histogram(
    "http_server_requests_seconds",
    "Duração das requisições HTTP",
    ["method", "uri", "status"],
    buckets=(0.005, 0.01, 0.025, 0.05, 0.1, 0.2, 0.3, 0.5, 1, 2, 5, 10),
)
IGNORAR = ("/metrics", "/health")


@app.before_request
def inicio_requisicao():
    g.inicio = time.perf_counter()


@app.after_request
def fim_requisicao(resp):
    if request.path not in IGNORAR and hasattr(g, "inicio"):
        uri = request.url_rule.rule if request.url_rule else "NOT_FOUND"
        REQUISICOES.labels(request.method, uri, resp.status_code).observe(
            time.perf_counter() - g.inicio
        )
    return resp


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), mimetype=CONTENT_TYPE_LATEST)


@app.get("/health")
def health():
    return jsonify(status="ok")

@app.get("/calcular")
def calcular():
    iteracoes = int(request.args.get("iteracoes", 50000))

    inicio = time.perf_counter()

    acumulador = 0.0
    for i in range(1, iteracoes + 1):
        acumulador += (i ** 0.5) * 1.000001

    tempo_total_ms = (time.perf_counter() - inicio) * 1000
    return jsonify(
        iteracoes=iteracoes,
        resultado=round(acumulador, 2),
        tempo_total_ms=round(tempo_total_ms, 2),
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, threaded=True)
