from datetime import datetime
import json

# Regras de completude (dimension == "completeness") são MÉTRICAS: o % de faltantes é
# informado sem julgamento, e o "porquê" fica nas regras de consistência.
# Por isso as entradas delas não têm expected_failures.
# Nas demais, a falha só é "explicada" enquanto failures <= expected_failures.
EXPLANATIONS = {
    "position_completeness": {
        "scope": "geral",
        "explanation": (
            "Pilotos sem posição não foram classificados: status OUTSTND (não completou), "
            "NOTFINISHFIRST (não largou ou não completou a 1ª volta), NOTSTARTED (não largou), "
            "DISQUALIFIED (desclassificado), OUTOFLAPS (completou menos de 75% das voltas), "
            "OUTOFTIME (melhor volta acima de 105% da melhor volta da sessão), NOTONRESTARTGRID (não reiniciou a corrida)"
            "A regra position_status_consistency confirma que toda posição nula tem um desses status."
        ),
    },
    "best_lap_completeness": {
        "scope": "geral",
        "explanation": (
            "Pilotos de treino/qualificação sem posição (não entraram na pista ou não completaram volta) "
            "vêm com best_lap.time vazio (''). "
            "A regra position_best_lap_consistency confirma que sem posição equivale a sem melhor volta."
            "OUTOFTIME é a exceção: ele não tem posição, mas tem melhor volta."
        ),
    },
    "gap_zero_consistency": {
        "scope": "MotoGP 2025 e MotoE 2024",
        "expected_failures": 2,
        "explanation": (
            "Empate exato entre Bezzecchi (P1) e Acosta (P2), ambos com 01:46.199. "
            "Mesmo ocorreu para Jordi Torres (P1) e Garzó (P2), amsbos com  01:39.965."
            "O desempate é pela segunda melhor volta, então o gap '0.000' de um P2 é real."
        ),
    },
    "race_time_status_consistency": {
        "scope": "geral",
        "expected_failures": 2,
        "explanation": (
            "Status OUTSTND com 0 voltas e sem tempo, significa que cai antes de completar a 1ª volta."
            "Pelo padrão seria NOTFINISHFIRST, mas a API registrou OUTSTND. Dado real, não bug de coleta."
            "Casos conhecidos: Aldeguer e Arbolino (Moto2 - 2024)"
        ),
    },
    "position_best_lap_consistency": {
        "scope": "Moto2",
        "expected_failures": 1,
        "explanation": (
            "Xabi Zurutuza não retornou ao grid de relargada depois da bandeira vermelha, ficando com status NOTONRESTARTGRID"
        ),
    },
}

STATUS_ICONS = {
    "ok": "✅",
    "metric": "%",
    "explained": "!",
    "unknown": "x",
}

STATUS_LEGEND = {
    "ok": "sem falhas",
    "metric": "métrica de completude (% de faltantes)",
    "explained": "falhas investigadas",
    "unknown": "falhas desconhecidas",
}

def _status(result: dict) -> str:
    if result["failures"] == 0:
        return "ok"

    if result["dimension"] == "completeness":
        return "metric"

    explanation = EXPLANATIONS.get(result["rule"])
    if explanation and result["failures"] <= explanation.get("expected_failures", 0):
        return "explained"

    return "unknown"

def _summary_table(results: list[dict]) -> str:
    lines = [
        "| Regra | Dimensão | Total | Falhas | Status |",
        "|---|---|---|---|---|",
    ]

    for r in results:
        icon = STATUS_ICONS[_status(r)]
        lines.append(
            f"| `{r["rule"]}` | `{r["dimension"]}` | `{r["total"]}` | `{r["failures"]}` | `{icon}` |"
        )
    return "\n".join(lines)

def _failure_section(result: dict) -> str:
    status = _status(result)
    icon = STATUS_ICONS[status]
    lines = [f"## `{result["rule"]}` {icon}", ""]

    line = f"{result["failures"]} falha(s) em {result["total"]}"
    if "missing_pct" in result:
        line += f" ({result['missing_pct']}%)"
    lines += [line + ".", ""]

    explanation = EXPLANATIONS.get(result["rule"])
    if status == "metric":
        lines += ["**Métrica de completude:** o valor é informado sem julgamento.", ""]
        if explanation:
            lines += [f"**O que significa ({explanation['scope']}):** {explanation['explanation']}", ""]
    elif status == "explained":
        lines += [f"**Explicação ({explanation['scope']}):** {explanation['explanation']}", ""]
    elif explanation:
        lines += [
            f"**Atenção:** {result['failures']} falhas, acima das "
            f"{explanation['expected_failures']} investigadas ({explanation['scope']}). "
            "Investigar os casos novos.",
            "",
        ]
    else:
        lines += ["**Sem explicação registrada:** investigar (dado real × bug de coleta).", ""]

    if result.get("examples"):
        examples = json.dumps(result["examples"], default=str, ensure_ascii=False, indent=2)
        lines += ["Exemplos:", "",  "```json", examples, "```", ""]

    return "\n".join(lines)

def render_report(results: list[dict], db_name: str, generated_at: datetime) -> str:
    counts = {status: 0 for status in STATUS_ICONS}
    for r in results:
        counts[_status(r)] += 1

    summary = " · ".join(f"{counts[s]} {icon}" for s, icon in STATUS_ICONS.items())

    parts = [
        "# Relatório de qualidade de dados (Validação)",
        "",
        f"Base de dados: `{db_name}` | Gerado em: `{generated_at:%d-%m-%Y %H:%M:%S}` UTC",
        "",
        f"Resumo: {summary} ({len(results)} regras)",
        "",
        "Legenda:",
        "",
        *(f"- {STATUS_ICONS[k]} {text}" for k, text in STATUS_LEGEND.items()),
        "",
        _summary_table(results),
        ""
    ]

    for r in results:
        if r["failures"] > 0:
            parts.append(_failure_section(r))

    return "\n".join(parts)
