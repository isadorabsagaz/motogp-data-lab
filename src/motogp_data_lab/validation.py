#validation.py: verificação da estrutura e dos tipos dos dados.
import re

RACE_TYPES = ["RAC", "SPR"]
UNCLASSIFIED_STATUS = ["DISQUALIFIED", "NOTFINISHFIRST", "OUTSTND", "NOTSTARTED", "OUTOFLAPS",
                       "OUTOFTIME", "FINISHEDTHRUPITS", "NOTONRESTARTGRID", "EXCLUDED", "WILLNOTSTART"]
KNOWN_STATUS = ["INSTND"] + UNCLASSIFIED_STATUS
NO_TIME_STATUS = ["NOTFINISHFIRST", "DISQUALIFIED", "NOTSTARTED", "NOTONRESTARTGRID", "EXCLUDED", "WILLNOTSTART"]
LAP_WITHOUT_POSITION_STATUS = ["OUTOFTIME", "DISQUALIFIED"]
MIN_SESSION_RIDERS_RATIO = 0.8
LAP_TIME_PATTERN = r"^\d{2}:\d{2}\.\d{3}$"
GAP_PATTERN = r"^\d{1,3}(,\d{3})*\.\d{3}$"
LAPS_PATTERN = r"^\d+$"

def _find_orphans(db, child, local_field, parent) -> dict:
    total = db[child].count_documents({})
    orphans = list(db[child].aggregate([
        { "$lookup": { "from": parent, "localField": local_field, "foreignField": "_id", "as": "parent_docs" } },
        { "$match": { "parent_docs": { "$size": 0 } } },
        { "$project": { local_field: 1 } },
    ]))

    return {
        "total": total,
        "failures": len(orphans),
        "examples": orphans[:5],
    }


def _find_missing(db, field, session_filter=None) -> dict:
    base = [
        { "$lookup": { "from": "sessions", "localField": "session_id", "foreignField": "_id", "as": "s" } },
        { "$unwind": "$s" },
    ]
    if session_filter is not None:
        base.append({ "$match": { "s.type": session_filter } })

    total_list = list(db["classification"].aggregate(base + [
        { "$count": "n"}
    ]))

    total = total_list[0]["n"] if total_list else 0

    missing_list = list(db["classification"].aggregate(base + [
        { "$match": { field: {"$in": [None, ""]} } },
        { "$project": { field: 1, "status": 1, "rider.full_name": 1, "s.type": 1} },
    ]))

    missing_pct = round(len(missing_list) / total * 100, 2) if total else 0

    return {
        "total": total,
        "failures": len(missing_list),
        "missing_pct": missing_pct,
        "examples": missing_list[:5],
    }


def _find_unparseable(db, field, pattern) -> dict:
    filled = { field: { "$nin": [None, ""] } }
    total = db["classification"].count_documents(filled)

    invalid = { field: { "$nin": [None, ""] , "$not": re.compile(pattern) } }
    failures = db["classification"].count_documents(invalid)

    examples = list(db["classification"].find(
        invalid, { field: 1, "session_id": 1, "rider.full_name": 1}
    ).limit(5))

    return {
        "total": total,
        "failures": failures,
        "examples": examples,
    }


def _session_type_stage(type_filter) -> list:
    return [
        {"$lookup": {"from": "sessions", "localField": "session_id", "foreignField": "_id", "as": "s"}},
        {"$unwind": "$s"},
        {"$match": {"s.type": type_filter}},
    ]


def check_unique_session_rider(db) -> dict:
    group_stage = { "$group": {
        "_id": { "session_id": "$session_id", "rider_id": "$rider_id" },
        "count": { "$sum": 1 },
    }}

    duplicates = list(db["classification"].aggregate([
        group_stage,
        {"$match": {"count": {"$gt": 1}}}
    ]))

    total_result = list(db["classification"].aggregate([
        group_stage,
        { "$count": "count_groups" }
    ]))

    total = total_result[0]["count_groups"] if total_result else 0

    return {
        "rule": "classification_unique_session_rider",
        "dimension": "uniqueness",
        "total": total,
        "failures": len(duplicates),
        "examples": duplicates[:5],
    }


def check_classification_session_ref(db) -> dict:
    result = _find_orphans(db, "classification", "session_id", "sessions")
    return {
        "rule": "classification_session_ref",
        "dimension": "referential_integrity",
        **result,
    }


def check_session_event_ref(db) -> dict:
    result = _find_orphans(db, "sessions", "event.id", "events")
    return {
        "rule": "session_event_ref",
        "dimension": "referential_integrity",
        **result,
    }


def check_best_lap_completeness(db) -> dict:
    result = _find_missing(db, "best_lap.time", {"$nin": RACE_TYPES})
    return {
        "rule": "best_lap_completeness",
        "dimension": "completeness",
        **result,
    }


def check_position_completeness(db) -> dict:
    result = _find_missing(db, "position")
    return {
        "rule": "position_completeness",
        "dimension": "completeness",
        **result,
    }


def check_gap_completeness(db) -> dict:
    result = _find_missing(db, "gap.first")
    return {
        "rule": "gap_completeness",
        "dimension": "completeness",
        **result,
    }


def check_position_sequence(db) -> dict:
    base = [
        { "$match": { "position": { "$ne": None } } },
        { "$group": {
            "_id": "$session_id",
            "n": { "$sum": 1 },
            "min": { "$min": "$position" },
            "max": { "$max": "$position" },
            "distinct": { "$addToSet": "$position" }
            }
        },
    ]

    failure_filter = [
        {"$project": {"n": 1, "min": 1, "max": 1, "n_distinct": {"$size": "$distinct"} }},
        {"$match": {"$expr": {"$or": [
            { "$ne": ["$min", 1]},
            { "$ne": ["$max", "$n"]},
            { "$ne": ["$n_distinct", "$n"]},
        ]}}}
    ]

    failures = list(db["classification"].aggregate(base + failure_filter))

    total_result = list(db["classification"].aggregate(base + [
        {"$count": "count_groups"}
    ]))

    total = total_result[0]["count_groups"] if total_result else 0

    return {
        "rule": "position_sequence",
        "dimension": "validity",
        "total": total,
        "failures": len(failures),
        "examples": failures[:5],
    }


def check_best_lap_time_format(db) -> dict:
    result = _find_unparseable(db, "best_lap.time", LAP_TIME_PATTERN)
    return {
        "rule": "best_lap_time_format",
        "dimension": "validity",
        **result,
    }


def check_race_time_format(db) -> dict:
    result = _find_unparseable(db, "time", LAP_TIME_PATTERN)
    return {
        "rule": "race_time_format",
        "dimension": "validity",
        **result,
    }


def check_gap_first_format(db) -> dict:
    result = _find_unparseable(db, "gap.first", GAP_PATTERN)
    return {
        "rule": "gap_first_format",
        "dimension": "validity",
        **result,
    }


def check_gap_lap_format(db) -> dict:
    result = _find_unparseable(db, "gap.lap", LAPS_PATTERN)
    return {
        "rule": "gap_lap_format",
        "dimension": "validity",
        **result,
    }


def check_known_status(db) -> dict:
    unknown = {"status": {"$nin": KNOWN_STATUS}}
    total = db["classification"].count_documents({})
    failures = db["classification"].count_documents(unknown)

    examples = list(db["classification"].find(
        unknown,
        {"status": 1, "position": 1, "session_id": 1, "rider.full_name": 1}
    ).limit(5))

    return {
        "rule": "known_status",
        "dimension": "validity",
        "total": total,
        "failures": failures,
        "examples": examples,
    }


def check_position_status_consistency(db) -> dict:
    inconsistent = { "$or": [
        { "position": None, "status": { "$nin": UNCLASSIFIED_STATUS } },
        { "position": { "$ne": None }, "status": { "$in": UNCLASSIFIED_STATUS } },
    ]}

    total = db["classification"].count_documents({})
    failures = db["classification"].count_documents(inconsistent)

    examples = list(db["classification"].find(
        inconsistent, { "position": 1, "status": 1, "session_id": 1, "rider.full_name": 1 }
    ).limit(5))

    return {
        "rule": "position_status_consistency",
        "dimension": "consistency",
        "total": total,
        "failures": failures,
        "examples": examples,
    }


def check_position_best_lap_consistency(db) -> dict:
    base = _session_type_stage({"$nin": RACE_TYPES})

    inconsistent = { "$match": { "$or": [
        { "position": None, "best_lap.time": { "$nin": [None, ""] },
          "status": { "$nin": LAP_WITHOUT_POSITION_STATUS } },
        { "position": { "$ne": None }, "best_lap.time": { "$in": [None, ""] } },
    ] }}

    total_result = list(db["classification"].aggregate(base + [
        { "$count": "n" }
    ]))

    total = total_result[0]["n"] if total_result else 0

    failures = list(db["classification"].aggregate(base + [
        inconsistent,
        { "$project": { "position": 1, "best_lap.time": 1, "status": 1, "s.type": 1, "rider.full_name": 1 } },
    ]))

    return {
        "rule": "position_best_lap_consistency",
        "dimension": "consistency",
        "total": total,
        "failures": len(failures),
        "examples": failures[:5],
    }


def check_race_time_status_consistency(db) -> dict:
    base = _session_type_stage({"$in": RACE_TYPES})

    inconsistent = { "$match": { "$or": [
        { "time": { "$in": [None, ""] }, "status": { "$nin": NO_TIME_STATUS },
          "$nor": [ { "status": "OUTSTND", "total_laps": 0 } ] },
        { "time": { "$nin": [None, ""] }, "status": { "$in": NO_TIME_STATUS } },
    ]}}

    total_result = list(db["classification"].aggregate(base + [
        { "$count": "n" }
    ]))

    total = total_result[0]["n"] if total_result else 0

    failures = list(db["classification"].aggregate(base + [
        inconsistent,
        { "$project": { "time": 1, "status": 1, "position": 1, "s.type": 1, "rider.full_name": 1 } },
    ]))

    return {
        "rule": "race_time_status_consistency",
        "dimension": "consistency",
        "total": total,
        "failures": len(failures),
        "examples": failures[:5],
    }


def check_gap_zero_consistency(db) -> dict:
    inconsistent = { "$or": [
        { "gap.first": "0.000",
          "position": { "$nin": [None, 1] },
           "gap.lap": { "$in": [None, "", "0"] } },
        { "position": 1, "gap.first": { "$ne": "0.000"} },
    ]}

    total = db["classification"].count_documents({})

    failures = db["classification"].count_documents(inconsistent)

    examples = list(db["classification"].find(
        inconsistent,
        {"position": 1, "gap": 1, "best_lap.time": 1, "session_id": 1, "rider.full_name": 1 }
    ).limit(5))

    return {
        "rule": "gap_zero_consistency",
        "dimension": "consistency",
        "total": total,
        "failures": failures,
        "examples": examples,
    }


def check_riders_per_session_consistency(db) -> dict:
    event_list = list(db["classification"].aggregate([
        {"$group": {
            "_id": {"event": "$event_id", "cat": "$category_id"},
            "riders": {"$addToSet": "$rider_id"},
        }},
        {"$project": { "n": {"$size": "$riders"} }}
    ]))

    event_riders = {}
    for e in event_list:
        key = (e["_id"]["event"], e["_id"]["cat"])
        event_riders[key] = e["n"]

    session_list = list(db["classification"].aggregate(
        _session_type_stage({ "$ne": "Q" }) + [
            {
                "$group": {
                    "_id": {"session": "$session_id", "event": "$event_id", "cat": "$category_id"},
                    "n": {"$sum": 1}
                }
            }
        ],
    ))

    failures = []
    for s in session_list:
        key = (s["_id"]["event"], s["_id"]["cat"])
        total_event = event_riders[key]
        ratio = s["n"] / total_event
        if ratio < MIN_SESSION_RIDERS_RATIO:
            failures.append({
                "session_id": s["_id"]["session"],
                "n": s["n"],
                "event_riders": total_event,
                "ratio": round(ratio, 2),
            })

    return {
        "rule": "riders_per_session_consistency",
        "dimension": "consistency",
        "total": len(session_list),
        "failures": len(failures),
        "examples": failures[:5],
    }

ALL_RULES = [check_unique_session_rider, check_classification_session_ref, check_session_event_ref, check_best_lap_completeness,
             check_position_completeness, check_gap_completeness, check_position_sequence, check_best_lap_time_format, check_race_time_format,
             check_gap_first_format, check_gap_lap_format, check_known_status, check_position_status_consistency,
             check_position_best_lap_consistency, check_race_time_status_consistency, check_gap_zero_consistency, check_riders_per_session_consistency]


def run_validate_all(db) -> list[dict]:
    all_results = []
    for function in ALL_RULES:
        all_results.append(function(db))

    return all_results
