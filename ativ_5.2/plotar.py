import json
from datetime import datetime
import sys
import matplotlib.dates as mdates
import matplotlib.pyplot as plt

ENTRADA = "dados_prometheus.json"
SAIDA = "autoscaling.png"

with open(ENTRADA, encoding="utf-8") as f:
    dados = json.load(f)

def serie(nome):
    """Lista de (pod, xs, ys) de cada série."""
    out = []
    for s in dados["series"].get(nome, []):
        xs = [datetime.fromtimestamp(t) for t, _ in s["values"]]
        ys = [float(v) for _, v in s["values"]]
        out.append((s["metric"].get("pod", "")[-5:], xs, ys))
    return out


fig, axs = plt.subplots(2, 1, figsize=(10, 6), sharex=True)

# 1) req/s x réplicas
ax = axs[0]
for _, xs, ys in serie("req_por_segundo"):
    ax.plot(xs, ys, color="tab:blue", label="Req/s")
ax.set_ylabel("Req/s")
ax.set_title("Requisições por segundo x réplicas")
ax2 = ax.twinx()
for _, xs, ys in serie("replicas_atuais"):
    ax2.step(xs, ys, where="post", color="tab:red", linewidth=2, label="Réplicas atuais")
# for _, xs, ys in serie("replicas_desejadas_hpa"):
#     ax2.step(xs, ys, where="post", color="tab:orange", linestyle="--", label="Réplicas desejadas")
ax2.set_ylabel("Réplicas")
ax2.set_yticks([0, 1, 2, 3])
ax2.set_ylim(0, 3.5)
h1, l1 = ax.get_legend_handles_labels()
h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, loc="upper left")

# 2) p95
ax = axs[1]
for _, xs, ys in serie("p95_segundos"):
    ax.plot(xs, ys, color="tab:purple", label="p95")
# ax.axhline(ALVO_P95, color="gray", linestyle=":", label="Alvo HPA")
ax.set_ylabel("p95 (s)")
ax.set_title("Latência p95")
ax.legend(loc="upper left")

# # 3) CPU uso x request
# ax = axs[2]
# for pod, xs, ys in serie("cpu_uso_por_pod"):
#     ax.plot(xs, ys, label=f"uso {pod}")
# for pod, xs, ys in serie("cpu_request_por_pod"):
#     ax.step(xs, ys, where="post", linestyle="--", alpha=0.7, label=f"request {pod}")
# ax.set_ylabel("CPU (cores)")
# ax.set_title("CPU: uso x request")
# ax.legend(loc="upper left", ncol=2, fontsize=8)

# # 4) Memória uso x request
# ax = axs[3]
# for pod, xs, ys in serie("memoria_uso_por_pod"):
#     ax.plot(xs, [y / 2**20 for y in ys], label=f"uso {pod}")
# for pod, xs, ys in serie("memoria_request_por_pod"):
#     ax.step(xs, [y / 2**20 for y in ys], where="post", linestyle="--", alpha=0.7, label=f"request {pod}")
# ax.set_ylabel("Memória (MiB)")
# ax.set_title("Memória: uso x request")
# ax.legend(loc="upper left", ncol=2, fontsize=8)

for a in axs:
    a.grid(alpha=0.3)
axs[-1].xaxis.set_major_formatter(mdates.DateFormatter("%H:%M:%S"))
axs[-1].set_xlabel("Horário")

fig.suptitle(f"Autoscaling de {dados['meta']['deployment']} — periodo de {dados['meta']['minutos']} min")
fig.tight_layout()
fig.savefig(SAIDA, dpi=150)
print(f"Gráfico salvo em {SAIDA}")
# plt.show()