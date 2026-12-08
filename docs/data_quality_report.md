# Relatório de qualidade de dados (Validação)

Base de dados: `motogp` | Gerado em: `08-12-2026 09:53:02` UTC

Resumo: 8 ✅ · 2 % · 7 ! · 0 x (17 regras)

Legenda:

- ✅ sem falhas
- % métrica de completude (% de faltantes)
- ! falhas investigadas
- x falhas desconhecidas

| Regra | Dimensão | Total | Falhas | Status |
|---|---|---|---|---|
| `classification_unique_session_rider` | `uniqueness` | `205695` | `0` | `✅` |
| `classification_session_ref` | `referential_integrity` | `205695` | `0` | `✅` |
| `session_event_ref` | `referential_integrity` | `8899` | `0` | `✅` |
| `best_lap_completeness` | `completeness` | `166965` | `1850` | `%` |
| `position_completeness` | `completeness` | `205695` | `11119` | `%` |
| `gap_completeness` | `completeness` | `205695` | `0` | `✅` |
| `position_sequence` | `validity` | `8036` | `2` | `!` |
| `best_lap_time_format` | `validity` | `165115` | `0` | `✅` |
| `race_time_format` | `validity` | `37398` | `0` | `✅` |
| `gap_first_format` | `validity` | `205695` | `0` | `✅` |
| `gap_lap_format` | `validity` | `38730` | `3` | `!` |
| `known_status` | `validity` | `205695` | `53` | `!` |
| `position_status_consistency` | `consistency` | `205695` | `8` | `!` |
| `position_best_lap_consistency` | `consistency` | `166965` | `0` | `✅` |
| `race_time_status_consistency` | `consistency` | `38730` | `89` | `!` |
| `gap_zero_consistency` | `consistency` | `205695` | `22` | `!` |
| `riders_per_session_consistency` | `consistency` | `6830` | `1` | `!` |

## `best_lap_completeness` %

1850 falha(s) em 166965 (1.11%).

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

11119 falha(s) em 205695 (5.41%).

**Métrica de completude:** o valor é informado sem julgamento.

**O que significa (geral):** Pilotos sem posição não foram classificados: status OUTSTND (não completou), NOTFINISHFIRST (não largou ou não completou a 1ª volta), NOTSTARTED (não largou), DISQUALIFIED (desclassificado), OUTOFLAPS (completou menos de 75% das voltas), OUTOFTIME (melhor volta acima de 105% da melhor volta da sessão), NOTONRESTARTGRID (não reiniciou a corrida), WILLNOTSTART (nem começou a corrida).A regra position_status_consistency confirma que toda posição nula tem um desses status. 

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

2 falha(s) em 8036.

**Explicação (Moto3, Moto2):** 1. Ricardo Rossi e Kaito Toba fizeram o mesmo tempo (01:47.606), mas a API deu P11 para ambos e pulou a P12 na Moto3 POR Q2 2023Empate diferente do caso conhecido de gap_zero_consistency; Não houve critério de desempate; 2. Yonny Hernández EXCLUDED depois do término da corrida, deixando a P23 vaga na 2011 MAL Moto2 RAC. 

Exemplos:

```json
[
  {
    "_id": "1d40ad47-89f0-4b75-a3e7-a7cd419cd5a5",
    "n": 23,
    "min": 1,
    "max": 24,
    "n_distinct": 23
  },
  {
    "_id": "2480a41c-f61c-4dd5-8e4e-b4963aafa959",
    "n": 18,
    "min": 1,
    "max": 18,
    "n_distinct": 17
  }
]
```

## `gap_lap_format` !

3 falha(s) em 38730.

**Explicação (2005 SPA 125cc RAC):** CASO DE VERACIDADE!Apesar de os dados existirem na internet, a API retornou o dado errado:  'lap': '-2' Pilotos: Joan Olive ficou em 8º na corrida, Aleix Espargaró ficou em 14º e Raffaele de Rosa realmente não terminou pois sofreu acidente; Além disso, race_time_format passa porque o formato do tempo está certo, mas o valor (01:48.817) não faz sentido. 

Exemplos:

```json
[
  {
    "_id": "b9c81865-6999-4127-bc90-df85d61fd04d",
    "gap": {
      "lap": "-2"
    },
    "rider": {
      "full_name": "Joan Olive"
    },
    "session_id": "5cff1a54-dc35-49b5-8999-0cdf1e145c12"
  },
  {
    "_id": "4d30594c-ea65-462d-b7cc-d96c1ed32740",
    "gap": {
      "lap": "-2"
    },
    "rider": {
      "full_name": "Raffaele De Rosa"
    },
    "session_id": "5cff1a54-dc35-49b5-8999-0cdf1e145c12"
  },
  {
    "_id": "b9772bc7-8c72-4423-addb-e29f0055d771",
    "gap": {
      "lap": "-2"
    },
    "rider": {
      "full_name": "Aleix Espargaro"
    },
    "session_id": "5cff1a54-dc35-49b5-8999-0cdf1e145c12"
  }
]
```

## `known_status` !

53 falha(s) em 205695.

**Explicação (2003 POR MotoGP (24) + 250cc (29)):** Lacuna da fonte: apesar de os dados existirem na internet, a API retornou dados faltantes:  'status': '', 'total_laps': 0, 'time': '' A mesma lacuna explica falhas em position_status_consistency, race_time_status_consistency e gap_zero_consistency. 

Exemplos:

```json
[
  {
    "_id": "b8d68026-defb-46eb-a898-013e81ee4df7",
    "position": 1,
    "rider": {
      "full_name": "Valentino Rossi"
    },
    "session_id": "ed3de3af-0bf4-471f-a4aa-58643c3c8afd",
    "status": ""
  },
  {
    "_id": "9eb10b26-77e9-4eb4-9af5-8036bfb2d5d7",
    "position": 2,
    "rider": {
      "full_name": "Max Biaggi"
    },
    "session_id": "ed3de3af-0bf4-471f-a4aa-58643c3c8afd",
    "status": ""
  },
  {
    "_id": "46622f38-152c-4707-8f0c-e60bb3ed4b28",
    "position": 3,
    "rider": {
      "full_name": "Loris Capirossi"
    },
    "session_id": "ed3de3af-0bf4-471f-a4aa-58643c3c8afd",
    "status": ""
  },
  {
    "_id": "6f83da31-7c73-4d3d-aedf-4e32a8d6a80e",
    "position": 4,
    "rider": {
      "full_name": "Sete Gibernau"
    },
    "session_id": "ed3de3af-0bf4-471f-a4aa-58643c3c8afd",
    "status": ""
  },
  {
    "_id": "be7a8b75-2387-491e-bdf8-904b33e9a433",
    "position": 5,
    "rider": {
      "full_name": "Tohru Ukawa"
    },
    "session_id": "ed3de3af-0bf4-471f-a4aa-58643c3c8afd",
    "status": ""
  }
]
```

## `position_status_consistency` !

8 falha(s) em 205695.

**Explicação (2003 POR):** Lacuna da fonte: apesar de os dados existirem na internet, a API retornou dados faltantes:  'status': '', 'total_laps': 0, 'time': '', 'position': nullA mesma lacuna explica falhas em known_status, race_time_status_consistency e gap_zero_consistency. 

Exemplos:

```json
[
  {
    "_id": "1c418c4b-a9b4-4682-88f5-37620bea6b90",
    "position": null,
    "rider": {
      "full_name": "Chris Burns"
    },
    "session_id": "ed3de3af-0bf4-471f-a4aa-58643c3c8afd",
    "status": ""
  },
  {
    "_id": "46b2b1a1-cded-45ec-a6ea-c178adc408a1",
    "position": null,
    "rider": {
      "full_name": "Garry Mccoy"
    },
    "session_id": "ed3de3af-0bf4-471f-a4aa-58643c3c8afd",
    "status": ""
  },
  {
    "_id": "97f8d34c-1cdb-4f02-9a1f-a65dcefbdf1f",
    "position": null,
    "rider": {
      "full_name": "Johan Stigefelt"
    },
    "session_id": "41344832-7502-4020-914d-979d21f5c3e9",
    "status": ""
  },
  {
    "_id": "34adaa34-45ea-4480-83a1-a5fb0fc3fca2",
    "position": null,
    "rider": {
      "full_name": "Joan Olive"
    },
    "session_id": "41344832-7502-4020-914d-979d21f5c3e9",
    "status": ""
  },
  {
    "_id": "bf24f3ea-c503-4ebf-86d1-e7cddd171c25",
    "position": null,
    "rider": {
      "full_name": "Katja Poensgen"
    },
    "session_id": "41344832-7502-4020-914d-979d21f5c3e9",
    "status": ""
  }
]
```

## `race_time_status_consistency` !

89 falha(s) em 38730.

**Explicação (Moto2 e Moto3 THA 2022 e 2024, 2026 POR Moto2 + 2026 HUN Moto3 | 2003 POR + 2012 AUS Moto2):** 1. Status NOTFINISHFIRST (não completou a 1ª volta) com tempo parcial da primeira volta registrado: Beaubier (2022, 00:57.951), Aldeguer (2024, 00:50.985), Arbolino (2024, 00:50.683),  Rueda (Moto2 POR 2026, 01:25.426), Moodley (Moto3 HUN 2026, 00:37.279) e Pini (Moto3 HUN 2026, 00:18.041).Pelo padrão, NOTFINISHFIRST vem sem tempo. Dado real, não bug de coleta.2. Lacuna da fonte: apesar de os dados existirem na internet, a API retornou dados faltantes:  'status': '', 'total_laps': 0, 'time': '', 'position': nullA mesma lacuna explica falhas em known_status, position_status_consistency e gap_zero_consistency.  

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
  },
  {
    "_id": "ddefc667-6f93-4283-9c37-fee0a480976d",
    "position": 1,
    "rider": {
      "full_name": "Pol Espargaro"
    },
    "status": "INSTND",
    "time": "",
    "s": {
      "type": "RAC"
    }
  },
  {
    "_id": "40ebcfe7-c254-4c58-9689-8cd1659d3ca9",
    "position": 2,
    "rider": {
      "full_name": "Marc Marquez"
    },
    "status": "INSTND",
    "time": "",
    "s": {
      "type": "RAC"
    }
  }
]
```

## `gap_zero_consistency` !

22 falha(s) em 205695.

**Explicação (geral):** Empate exato entre pilotos. O desempate é pela segunda melhor volta, então o gap '0.000' de um P2 é real.Acosta, MotoGP ITA FP1 2025, empatado com Bezzecchi (P1), os dois com 01:46.199;Garzó, MotoE NED P2 2024, empatado com Torres, os dois com 01:39.965;Canet, Moto2 GER Q1 2023, P2 com gap 0.000;Guevara, Moto3 ITA RAC 2022, P2 com gap 0.000;outros... 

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
  },
  {
    "_id": "0eaf483c-2338-4405-aab3-641335060181",
    "best_lap": {
      "time": "01:58.136"
    },
    "gap": {
      "first": "0.000",
      "prev": "0.000"
    },
    "position": 2,
    "rider": {
      "full_name": "Luca Marini"
    },
    "session_id": "1cfd47cb-5245-4a69-95aa-56ac395b0330"
  }
]
```

## `riders_per_session_consistency` !

1 falha(s) em 6830.

**Explicação (2010 GER MotoGP RAC2):** Houve bandeira vermelha e apenas 17 pilotos relargaram. Desses, somente 12 terminaram a corrida. 

Exemplos:

```json
[
  {
    "session_id": "83720824-96f1-43a6-b80e-b6bf35df122a",
    "n": 13,
    "event_riders": 17,
    "ratio": 0.76
  }
]
```
