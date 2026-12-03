from datetime import datetime
import json

EXPLANATIONS = {
    "position_completeness": {
       "scope": "MotoGP 2025",
        "expected_failures": 166,
        "explanation": (
            "Pilotos sem posição não foram nem classificados, ficando com status OUTSTND (não completou), "
            "NOTFINISHFIRST (não largou ou não completou a 1º volta) e DISQUALIFIED (desqualificado da corrida)."
            "A regra position_status_consistency confirma que toda posição nula deve ter 1 desses status"
        ),
    },
    "best_lap_completeness": {
        "scope": "MotoGP 2025",
        "expected_failures": 8,
        "explanation": (
            "Pilotos no treino/qualificação sem posição (nem entraram ou não completaram volta)"
            "vêm com best_lap.time VAZIO (''). "
            "A regra position_lap_consistency confirma que sem posição é equivalente a sem melhor volta"
        ),
    },
    "gap_zero_consistency": {
        "scope": "MotoGP 2025",
        "expected_failures": 1,
        "explanation": (
            "Esse é um caso engraçado em que ouve empate perfeito entre Bezzecchi (P1) e Acosta (P2), "
            "ambos com tempo de 1:46:199 . O desempate é pela segunda melhor volta, então o gap 'o.000' para um P2 é real."
        ),
    },
}

STATUS_ICONS = {
    "ok": "✅",
    "explained": "!",
    "unknown": "x",
}

def _status(result: dict) -> str:
    if result["failures"] == 0:
        return "ok"

    explanation = EXPLANATIONS.get(result["rule"])
    if explanation and result["failures"] <= explanation["expected_failures"]:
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
    if status == "explained":
        lines += [f"**Explicação ({explanation['scope']}):** {explanation['explanation']}", ""]
    elif explanation:
        lines += [
            f"**Atenção:** {result['failures']} falhas, acima das "
            f"{explanation['expected_failures']} investigadas ({explanation['scope']}). "
            "Investigar os casos novos.",
            "",
        ]
    else:
        lines += ["**Sem explicação registrada: ** investigar dado real x bug de coleta", ""]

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
        "✅  sem falhas",
        "!  falhas investigadas",
        "x  falhas desconhecidas",
        "",
        _summary_table(results),
        ""
    ]

    for r in results:
        if r["failures"] > 0:
            parts.append(_failure_section(r))

    return "\n".join(parts)
