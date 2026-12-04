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
        "scope": "geral",
        "expected_failures": 4,
        "explanation": (
            "Empate exato entre pilotos. O desempate é pela segunda melhor volta, então o gap '0.000' de um P2 é real."
            "Acosta, MotoGP ITA FP1 2025, empatado com Bezzecchi (P1), os dois com 01:46.199;"
            "Garzó, MotoE NED P2 2024, empatado com Torres, os dois com 01:39.965;"
            "Canet, Moto2 GER Q1 2023, P2 com gap 0.000;"
            "Guevara, Moto3 ITA RAC 2022, P2 com gap 0.000;"
        ),
    },
    "race_time_status_consistency": {
        "scope": "Moto2 THA 2022 e 2024",
        "expected_failures": 3,
        "explanation": (
            "Status NOTFINISHFIRST (não completou a 1ª volta) com tempo parcial registrado: "
            "Beaubier (2022, 00:57.951), Aldeguer (2024, 00:50.985) e Arbolino (2024, 00:50.683). "
            "Pelo padrão, NOTFINISHFIRST vem sem tempo. Dado real, não bug de coleta."
        ),
    },
    "position_best_lap_consistency": {
        "scope": "Moto2",
        "expected_failures": 1,
        "explanation": (
            "Xabi Zurutuza não retornou ao grid de relargada depois da bandeira vermelha, ficando com status NOTONRESTARTGRID"
        ),
    },
    "position_sequence": {
        "scope": "Moto3 POR Q2 2023",
        "expected_failures": 1,
        "explanation": (
            "Ricardo Rossi e Kaito Toba fizeram o mesmo tempo (01:47.606), mas a API deu P11 para ambos e pulou a P12."
            "Empate diferente do caso conhecido de gap_zero_consistency; Não houve critério de desempate."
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
