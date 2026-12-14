import sys
import numpy as np

PASSO_HW_MS = 10.0
PASSO_SIM_MS = 4.0


def analisar_malha(t, passo_ms):
    """Período efetivo e deriva de uma malha a partir dos carimbos de tempo [s]."""
    dt = np.diff(t) * 1000.0
    n = len(t)
    # Deriva: tempo de relógio decorrido menos o tempo que (n-1) passos deveriam durar
    deriva_ms = (t[-1] - t[0]) * 1000.0 - (n - 1) * passo_ms
    return {
        "n": n,
        "periodo_medio": dt.mean(),
        "periodo_std": dt.std(),
        "periodo_mediana": np.median(dt),
        "periodo_p99": np.percentile(dt, 99),
        "periodo_max": dt.max(),
        "pct_acima_passo": 100.0 * np.mean(dt > 1.5 * passo_ms),
        "deriva_ms": deriva_ms,
    }


def imprimir(nome, r, passo_ms, mostrar_pct=True):
    print(f"\n--- {nome} (passo nominal {passo_ms:.0f} ms) ---")
    print(f"Ciclos: {r['n']} | Período: média {r['periodo_medio']:.2f} ms, desvio {r['periodo_std']:.2f} ms, "
          f"mediana {r['periodo_mediana']:.2f} ms, P99 {r['periodo_p99']:.2f} ms, máx {r['periodo_max']:.1f} ms")
    extra = f"Períodos > 1,5x o passo: {r['pct_acima_passo']:.2f}% | " if mostrar_pct else ""
    print(f"{extra}Deriva acumulada em relação à grade ideal: {r['deriva_ms']:+.1f} ms")


def main(perfil):
    d = np.load(f"dados_ensaio_{perfil}.npz")
    r_hw = analisar_malha(d["tempos_hardware_fisico"], PASSO_HW_MS)
    r_sim = analisar_malha(d["tempos_simulacao_digital"], PASSO_SIM_MS)
    lat = d["latencias_comunicacao_ms"]

    print(f"=== TEMPORIZAÇÃO DAS MALHAS - {perfil} ===")
    imprimir("Malha de hardware", r_hw, PASSO_HW_MS)
    print(f"Latência de comunicação: média {lat.mean():.2f} ms, desvio {lat.std():.2f} ms, "
          f"P99 {np.percentile(lat, 99):.2f} ms, máx {lat.max():.1f} ms, "
          f"dentro do passo {100.0 * np.mean(lat <= PASSO_HW_MS):.1f}%")
    imprimir("Malha digital RK4", r_sim, PASSO_SIM_MS, mostrar_pct=False)  # rajadas de recuperação tornam esse % não representativo


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else input("Perfil (NATURAL, RAMPA...): ").strip())