# Relatório de qualidade de dados (Validação)

Base de dados: `motogp` | Gerado em: `04-12-2026 18:41:32` UTC

Resumo: 12 ✅ · 2 % · 3 ! · 0 x (17 regras)

Legenda:

- ✅ sem falhas
- % métrica de completude (% de faltantes)
- ! falhas investigadas
- x falhas desconhecidas

| Regra | Dimensão | Total | Falhas | Status |
|---|---|---|---|---|
| `classification_unique_session_rider` | `uniqueness` | `40803` | `0` | `✅` |
| `classification_session_ref` | `referential_integrity` | `40803` | `0` | `✅` |
| `session_event_ref` | `referential_integrity` | `1852` | `0` | `✅` |
| `best_lap_completeness` | `completeness` | `31927` | `359` | `%` |
| `position_completeness` | `completeness` | `40803` | `2057` | `%` |
| `gap_completeness` | `completeness` | `40803` | `0` | `✅` |
| `position_sequence` | `validity` | `1847` | `1` | `!` |
| `best_lap_time_format` | `validity` | `31568` | `0` | `✅` |
| `race_time_format` | `validity` | `8632` | `0` | `✅` |
| `gap_first_format` | `validity` | `40803` | `0` | `✅` |
| `gap_lap_format` | `validity` | `8876` | `0` | `✅` |
| `known_status` | `validity` | `40803` | `0` | `✅` |
| `position_status_consistency` | `consistency` | `40803` | `0` | `✅` |
| `position_best_lap_consistency` | `consistency` | `31927` | `0` | `✅` |
| `race_time_status_consistency` | `consistency` | `8876` | `3` | `!` |
| `gap_zero_consistency` | `consistency` | `40803` | `4` | `!` |
| `riders_per_session_consistency` | `consistency` | `1297` | `0` | `✅` |

## `best_lap_completeness` %

359 falha(s) em 31927 (1.12%).

**Métrica de completude:** o valor é informado sem julgamento.

**O que significa (geral):** Pilotos de treino/qualificação sem posição (não entraram na pista ou não completaram volta) vêm com best_lap.time vazio (''). A regra position_best_lap_consistency confirma que sem posição equivale a sem melhor volta.OUTOFTIME é a exceção: ele não tem posição, mas tem melhor volta.

Exemplos:

```json
[
  {
    "_id": "6cfb0e54-ee6a-4343-b34f-aecea0c1e466",
    "best_lap": {
      "time": ""
    },
    "rider": {
      "full_name": "Alex Rins"
    },
    "status": "OUTSTND",
    "s": {
      "type": "PR"
    }
  },
  {
    "_id": "5e7c21e3-653b-49ab-8c7f-39fbdb9d1e92",
    "best_lap": {
      "time": ""
    },
    "rider": {
      "full_name": "Ai Ogura"
    },
    "status": "OUTSTND",
    "s": {
      "type": "PR"
    }
  },
  {
    "_id": "0c9db08b-86bc-4b5d-8fb6-2d857b1988f9",
    "best_lap": {
      "time": ""
    },
    "rider": {
      "full_name": "Enea Bastianini"
    },
    "status": "OUTSTND",
    "s": {
      "type": "FP"
    }
  },
  {
    "_id": "ae955918-28ac-4acb-9c7f-5fa9fbf2aa4c",
    "best_lap": {
      "time": ""
    },
    "rider": {
      "full_name": "Enea Bastianini"
    },
    "status": "OUTSTND",
    "s": {
      "type": "PR"
    }
  },
  {
    "_id": "0acd68ce-c0d7-48ae-966f-bbd37b2cac91",
    "best_lap": {
      "time": ""
    },
    "rider": {
      "full_name": "Maverick Viñales"
    },
    "status": "OUTSTND",
    "s": {
      "type": "Q"
    }
  }
]
```

## `position_completeness` %

2057 falha(s) em 40803 (5.04%).

**Métrica de completude:** o valor é informado sem julgamento.

**O que significa (geral):** Pilotos sem posição não foram classificados: status OUTSTND (não completou), NOTFINISHFIRST (não largou ou não completou a 1ª volta), NOTSTARTED (não largou), DISQUALIFIED (desclassificado), OUTOFLAPS (completou menos de 75% das voltas), OUTOFTIME (melhor volta acima de 105% da melhor volta da sessão), NOTONRESTARTGRID (não reiniciou a corrida)A regra position_status_consistency confirma que toda posição nula tem um desses status.

Exemplos:

```json
[
  {
    "_id": "6cfb0e54-ee6a-4343-b34f-aecea0c1e466",
    "position": null,
    "rider": {
      "full_name": "Alex Rins"
    },
    "status": "OUTSTND",
    "s": {
      "type": "PR"
    }
  },
  {
    "_id": "5a31e583-2307-48df-ac4c-b0476cd2e8f9",
    "position": null,
    "rider": {
      "full_name": "Fabio Di Giannantonio"
    },
    "status": "OUTSTND",
    "s": {
      "type": "SPR"
    }
  },
  {
    "_id": "bd607e88-c6db-490b-9902-72c64ed4d58c",
    "position": null,
    "rider": {
      "full_name": "Jack Miller"
    },
    "status": "OUTSTND",
    "s": {
      "type": "SPR"
    }
  },
  {
    "_id": "100dd348-2edf-4cec-8f65-0c4fb495de4f",
    "position": null,
    "rider": {
      "full_name": "Raul Fernandez"
    },
    "status": "OUTSTND",
    "s": {
      "type": "RAC"
    }
  },
  {
    "_id": "c1777d5c-6856-40d1-b491-484be9534b25",
    "position": null,
    "rider": {
      "full_name": "Joan Mir"
    },
    "status": "OUTSTND",
    "s": {
      "type": "RAC"
    }
  }
]
```

## `position_sequence` !

1 falha(s) em 1847.

**Explicação (Moto3 POR Q2 2023):** Ricardo Rossi e Kaito Toba fizeram o mesmo tempo (01:47.606), mas a API deu P11 para ambos e pulou a P12.Empate diferente do caso conhecido de gap_zero_consistency; Não houve critério de desempate.

Exemplos:

```json
[
  {
    "_id": "2480a41c-f61c-4dd5-8e4e-b4963aafa959",
    "n": 18,
    "min": 1,
    "max": 18,
    "n_distinct": 17
  }
]
```

## `race_time_status_consistency` !

3 falha(s) em 8876.

**Explicação (Moto2 THA 2022 e 2024):** Status NOTFINISHFIRST (não completou a 1ª volta) com tempo parcial registrado: Beaubier (2022, 00:57.951), Aldeguer (2024, 00:50.985) e Arbolino (2024, 00:50.683). Pelo padrão, NOTFINISHFIRST vem sem tempo. Dado real, não bug de coleta.

Exemplos:

```json
[
  {
    "_id": "77f3798c-2300-4366-a189-fdc9495ffd6c",
    "position": null,
    "rider": {
      "full_name": "Fermin Aldeguer"
    },
    "status": "NOTFINISHFIRST",
    "time": "00:50.985",
    "s": {
      "type": "RAC"
    }
  },
  {
    "_id": "7af6b155-7a2e-4a49-bb2d-a7166dfaf60d",
    "position": null,
    "rider": {
      "full_name": "Tony Arbolino"
    },
    "status": "NOTFINISHFIRST",
    "time": "00:50.683",
    "s": {
      "type": "RAC"
    }
  },
  {
    "_id": "58456422-1394-4ac2-8959-36ae6d71d304",
    "position": null,
    "rider": {
      "full_name": "Cameron Beaubier"
    },
    "status": "NOTFINISHFIRST",
    "time": "00:57.951",
    "s": {
      "type": "RAC"
    }
  }
]
```

## `gap_zero_consistency` !

4 falha(s) em 40803.

**Explicação (geral):** Empate exato entre pilotos. O desempate é pela segunda melhor volta, então o gap '0.000' de um P2 é real.Acosta, MotoGP ITA FP1 2025, empatado com Bezzecchi (P1), os dois com 01:46.199;Garzó, MotoE NED P2 2024, empatado com Torres, os dois com 01:39.965;Canet, Moto2 GER Q1 2023, P2 com gap 0.000;Guevara, Moto3 ITA RAC 2022, P2 com gap 0.000;

Exemplos:

```json
[
  {
    "_id": "cc045f6e-b18a-4950-b5c8-7e148a24b1b3",
    "best_lap": {
      "time": "01:46.199"
    },
    "gap": {
      "first": "0.000",
      "prev": "0.000"
    },
    "position": 2,
    "rider": {
      "full_name": "Pedro Acosta"
    },
    "session_id": "2d3ba1db-3e7c-4a85-bebb-d5392f65fc91"
  },
  {
    "_id": "94641998-6bce-4de4-ad54-5a954b8cbdc6",
    "best_lap": {
      "time": "01:39.965"
    },
    "gap": {
      "first": "0.000",
      "prev": "0.000"
    },
    "position": 2,
    "rider": {
      "full_name": "Hector Garzo"
    },
    "session_id": "93604c97-769c-456e-9948-c8cdd0ebebc3"
  },
  {
    "_id": "5d9efaab-f070-4c5e-b304-eaa7f777ea8c",
    "best_lap": {
      "time": "01:24.413"
    },
    "gap": {
      "first": "0.000",
      "prev": "0.000"
    },
    "position": 2,
    "rider": {
      "full_name": "Aron Canet"
    },
    "session_id": "ea2d11e4-f840-45a8-84bb-f9a232c288b1"
  },
  {
    "_id": "22ff0d50-0025-46b0-b61c-72c8173838ee",
    "gap": {
      "first": "0.000",
      "lap": "0"
    },
    "position": 2,
    "rider": {
      "full_name": "Izan Guevara"
    },
    "session_id": "6449f968-f019-40fa-b464-a1691107c470"
  }
]
```
