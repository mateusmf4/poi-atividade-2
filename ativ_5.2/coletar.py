import json
import time
import sys
import requests

NAME = sys.argv[1] # io-bound

PROM = "http://localhost:9090"
MINUTOS = 8
PASSO = 5  # segundos
SAIDA = "dados_prometheus.json"

DEPLOY = f"app-{NAME}"
HPA = f"{NAME}-hpa"
POD = f"{DEPLOY}.*"

QUERIES = {
    "req_por_segundo": f'sum(rate(http_server_requests_seconds_count{{pod=~"{POD}", uri!="/actuator/prometheus"}}[1m]))',
    "p95_segundos": f'histogram_quantile(0.95, sum(rate(http_server_requests_seconds_bucket{{pod=~"{POD}", uri!="/actuator/prometheus"}}[1m])) by (le))',
    "replicas_atuais": f'kube_deployment_status_replicas{{deployment="{DEPLOY}"}}',
    "replicas_desejadas_hpa": f'kube_horizontalpodautoscaler_status_desired_replicas{{horizontalpodautoscaler="{HPA}"}}',
    "cpu_uso_por_pod": f'sum(rate(container_cpu_usage_seconds_total{{pod=~"{POD}", container="{DEPLOY}"}}[1m])) by (pod)',
    "cpu_request_por_pod": f'sum(kube_pod_container_resource_requests{{pod=~"{POD}", resource="cpu", container="{DEPLOY}"}}) by (pod)',
    "memoria_uso_por_pod": f'sum(container_memory_working_set_bytes{{pod=~"{POD}", container="{DEPLOY}"}}) by (pod)',
    "memoria_request_por_pod": f'sum(kube_pod_container_resource_requests{{pod=~"{POD}", resource="memory", container="{DEPLOY}"}}) by (pod)',
}

fim = time.time()
inicio = fim - MINUTOS * 60
dados = {"meta": {"inicio": inicio, "fim": fim, "minutos": MINUTOS, "deployment": DEPLOY}, "series": {}}

for nome, query in QUERIES.items():
    r = requests.get(
        f"{PROM}/api/v1/query_range",
        params={"query": query, "start": inicio, "end": fim, "step": PASSO},
        timeout=30,
    )
    r.raise_for_status()
    resultado = r.json()["data"]["result"]
    dados["series"][nome] = resultado
    print(f"{nome}: {len(resultado)} série(s), {sum(len(s['values']) for s in resultado)} pontos")

with open(SAIDA, "w", encoding="utf-8") as f:
    json.dump(dados, f)
print(f"Salvo em {SAIDA}")