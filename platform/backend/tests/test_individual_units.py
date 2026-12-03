"""Unit tests for individual-only learners, quality-v1 and the calibration-protocol designer."""

import math
import random
from datetime import UTC, datetime, timedelta

import pytest
from app.glucose.processing import CONVENTION, HARMONIZED_CONVENTION, response_profile
from app.glucose.quality import (
    contamination,
    decimate,
    reproducibility_assessment,
    rise_onset,
    sensor_metadata,
    timestamp_confidence,
    usable_for_learning,
)

from ml.individual import learners as L
from ml.individual import protocol

T0 = datetime(2026, 5, 1, 6, 0, tzinfo=UTC)


def trace(meal_offsets, step=5, hours=8, amp=2.0, seed=1):
    rng = random.Random(seed)
    rows = []
    for k in range(int(hours * 60 / step)):
        t = T0 + timedelta(minutes=step * k)
        v = 5.0
        for start in meal_offsets:
            dt = (t - (T0 + timedelta(minutes=start))).total_seconds() / 60
            if dt >= 0:
                v += amp * math.exp(-(((dt - 45) / 30) ** 2))
        rows.append((t, v + rng.gauss(0, 0.02)))
    return rows


def people(n_meals, slope=2.0, intercept=20.0, noise=15.0, seed=3, keys=4):
    rng = random.Random(seed)
    out = []
    for i in range(n_meals):
        carb = rng.uniform(10, 90)
        out.append(
            {
                "y": max(0.0, intercept + slope * carb + rng.gauss(0, noise)),
                "carbohydrate": carb,
                "fat": rng.uniform(5, 30),
                "protein": rng.uniform(5, 30),
                "fiber": None,
                "baseline_glucose": 5 + rng.gauss(0, 0.3),
                "key": f"meal{i % keys}",
            }
        )
    return out


def test_learners_abstain_on_insufficient_history():
    h = people(2)
    q = people(1, seed=9)[0]
    for name, fn in L.ALL.items():
        r = fn(h, q)
        assert r["status"] == "abstained", name
        assert r["reason"]


def test_bayes_learns_carbohydrate_sensitivity_and_is_calibrated():
    hits, errs_bayes, errs_mean = 0, [], []
    total = 0
    for seed in range(20):
        data = people(40, seed=seed)
        for i in range(25, 40):
            b = L.individual_bayes(data[:i], data[i])
            m = L.individual_mean(data[:i], data[i])
            assert b["status"] == "estimated"
            lo, hi = b["interval90"]
            hits += lo <= data[i]["y"] <= hi
            total += 1
            errs_bayes.append(abs(b["estimate"] - data[i]["y"]))
            errs_mean.append(abs(m["estimate"] - data[i]["y"]))
    # Conservative (over-covering) when residual noise is far below the prior scale.
    assert hits / total >= 0.8
    assert sum(errs_bayes) < 0.6 * sum(errs_mean)
    effects = L.individual_bayes(people(60), people(1, seed=7)[0])["effects"]
    assert 70 < effects["carbohydrate"] < 130  # 2 per g = 100 per 50 g


def test_repeated_and_similar_meal_memory():
    h = people(12, keys=3)
    q = dict(h[0])
    r = L.repeated_meal(h, q)
    assert r["status"] == "estimated" and r["n_matches"] == 4
    assert L.repeated_meal(h, {**q, "key": "never"})["status"] == "abstained"
    far = {**q, "carbohydrate": 400.0, "fat": 200.0, "protein": 200.0}
    assert L.similar_meal(h, far)["status"] == "abstained"


def test_out_of_range_and_auto_never_forces():
    h = people(30)
    q = {**people(1, seed=11)[0], "carbohydrate": 600.0}
    for name in ["individual-ridge-v1", "individual-bayes-v1", "sequential-kalman-v1"]:
        assert "range" in L.ALL[name](h, q)["reason"]
    assert L.individual_auto(h, q)["status"] == "abstained"
    ok = L.individual_auto(h, people(1, seed=11)[0])
    assert ok["status"] == "estimated" and ok["selected"] in L.ALL
    assert all("mae_minus_mean" in t or t["n"] < 5 for t in ok["track_record"].values())


def test_kalman_tracks_drift():
    data = people(30, intercept=20.0)
    for i, d in enumerate(data):
        if i >= 15:
            d["y"] += 120.0  # abrupt change in the person's response level
    k = L.sequential_kalman(data, {**data[-1]})
    m = L.individual_mean(data, {**data[-1]})
    assert abs(k["estimate"] - data[-1]["y"]) < abs(m["estimate"] - data[-1]["y"])


def test_quality_timestamp_confidence_and_onset():
    rows = trace([60])
    meal = T0 + timedelta(minutes=60)
    onset = rise_onset(rows, meal)
    assert onset["status"] == "ok" and -6 <= onset["onset_minutes"] <= 15
    assert timestamp_confidence(rows, meal, 50)["confidence"] == "high"
    # Logged 25 min after eating started: glucose already rising before the logged time.
    late = timestamp_confidence(rows, meal + timedelta(minutes=25), 50)
    assert late["confidence"] == "low" and late["suggested_offset_minutes_for_review"] < 0
    # Logged 40 min late: the baseline itself is contaminated and no clear rise remains.
    assert timestamp_confidence(rows, meal + timedelta(minutes=40), 50)["confidence"] == "low"
    flat = trace([])
    assert timestamp_confidence(flat, meal, 60)["confidence"] == "low"
    assert timestamp_confidence(flat, meal, 5)["confidence"] == "unverifiable"


def test_contamination_flags_and_policy():
    rows = trace([60])
    meal = T0 + timedelta(minutes=60)
    rows = [
        (t, v - 2.5)
        if meal + timedelta(minutes=50) <= t <= meal + timedelta(minutes=60)
        else (t, v)
        for t, v in rows
    ]
    flags = contamination(rows, meal, [meal + timedelta(minutes=60)])["flags"]
    assert "compression_artefact_suspected" in flags
    assert "other_meal_within_2h_after" in flags
    decision = usable_for_learning("ok", "high", flags)
    assert decision["usable"] is False
    assert usable_for_learning("ok", "low", [])["usable"]  # default keeps low-confidence meals
    strict = {"exclude_low_timestamp_confidence": True}
    assert not usable_for_learning("ok", "low", [], strict)["usable"]
    sensor = contamination(
        trace([60]), meal, sensor_started_at=meal - timedelta(hours=3), warmup_hours=2
    )
    assert "first_sensor_day" in sensor["flags"]


def test_harmonized_convention_comparable_across_sampling():
    rows = trace([60])
    meal = T0 + timedelta(minutes=60)
    dense = response_profile(rows, meal, (), HARMONIZED_CONVENTION)
    sparse = response_profile(decimate(rows, 15), meal, (), HARMONIZED_CONVENTION)
    v1 = response_profile(rows, meal, (), CONVENTION)
    assert dense["status"] == sparse["status"] == "ok" and v1["status"] == "ok"
    assert abs(dense["iauc_positive"] - sparse["iauc_positive"]) / sparse["iauc_positive"] < 0.1
    assert len(decimate(rows, 15)) < len(rows) / 2.5
    meta = sensor_metadata("libre", decimate(rows, 15))
    assert meta["native_interval_minutes"] == 15 and meta["mismatch"] is False


def test_reproducibility_assessment():
    r = reproducibility_assessment({"a": [100, 110, 95], "b": [50, 150], "c": [80]})
    assert r["groups"]["a"]["status"] == "reproducible"
    assert r["groups"]["b"]["status"] == "not_reproducible"
    assert r["groups"]["c"]["status"] == "single_measurement"


def test_protocol_designer():
    plan = protocol.schedule()
    days = {d["day"]: d for d in plan["days"]}
    refs = [
        d for d in plan["days"] if any(s["kind"] == "reference_challenge" for s in d["structured"])
    ]
    assert len(refs) == 2 and refs[-1]["day"] - refs[0]["day"] >= 7
    assert days[1]["structured"] == [] and days[14]["structured"] == []
    assert all(len(d["structured"]) <= 1 for d in plan["days"])
    cmp = protocol.compare()["designs"]
    assert (
        cmp["default"]["expected_scorable_responses"]["median"]
        > cmp["habitual_logging_only"]["expected_scorable_responses"]["median"]
    )
    assert cmp["default"]["expected_posterior_sd"]["carbohydrate_per_50g_mmol_l_min"] < 150
    with pytest.raises(ValueError):
        protocol.schedule({"days": 7, "contrast_carb_g": list(range(10, 100, 10))})


def test_dataset_rights_registry():
    from ml.research.cohort_series import LICENSES

    assert LICENSES["cgmacros"]["commercial_use"] is False
    assert LICENSES["duke"]["commercial_use"] and LICENSES["but"]["commercial_use"]
    assert LICENSES["hall"]["license"] == "CC-BY-4.0" and LICENSES["hall"]["commercial_use"]


def test_hall_standardized_meals_transcription():
    from app.glucose.quality import SENSORS

    from ml.research.cohort_series import HALL_MEALS, SENSOR

    # S5 Table of Hall et al. 2018 (whole meal, grams / kcal)
    assert HALL_MEALS["PB"]["carbohydrate"] == 51 and HALL_MEALS["Bar"]["carbohydrate"] == 48
    assert HALL_MEALS["CF"] == {
        "energy": 280.0,
        "fat": 2.5,
        "carbohydrate": 54.0,
        "fiber": 3.3,
        "protein": 11.0,
    }
    assert SENSOR["hall"] in SENSORS


def test_protocol_reports_assumption_basis():
    from ml.individual import protocol

    info = protocol.expected_information()
    basis = info["assumptions"]["basis"]
    assert basis["structured_after_overnight_fast"]["status"] == "measured"
    assert basis["habitual_with_spacing_instruction"]["status"] == "assumed"
    for key, entry in basis.items():
        if key in protocol.DEFAULTS["expected_scorable_fraction"]:
            assert entry["value"] == protocol.DEFAULTS["expected_scorable_fraction"][key]
