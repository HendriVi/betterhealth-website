# STATUS — Weizmann-inspired precision-nutrition backend extension (2026-12-03)

Branch `claude/dreamy-galileo-xmbam9`. Source was a ZIP archive whose original Git history is
not recovered (see `BASELINE.md` for the archive checksum and the baseline test run).

## Done and verified

**Backend**
- Router `/api/v1/precision` with 19 OpenAPI paths and request examples.
- Migration `436d45658528`: upgrade/downgrade round-trip and `alembic check` are clean.

**Tests and checks**
- SQLite: 101 passed, 2 skipped.
- PostgreSQL 16: 102 passed, 1 skipped.
- ruff, format and mypy are clean.

**Container stack (backend-only Compose)**
- Migrations run to head and readiness returns 200.
- HTTP E2E: 38/38 checks across the 16 acceptance steps, including negative variants
  (`research/weizmann/reports/e2e-acceptance.json`).

**Science**
- `documentation/weizmann-extension-results.md` covers population models, personalization,
  ablation, external validation, response-definition sensitivity, food memory and synthetic
  controls.
- All numbers come from `research/weizmann/reports/*.json`.

**Evidence ledger**
- 67 A-records are kept, 6 of them gaining a `weizmann_review` access status.
- W1–W3 are added, for 70 records in total.

**Data**
- Data acquisition and governance are documented in
  `documentation/weizmann-extension-data-acquisition.md`.

## Main findings (negative findings kept)

**CGMacros, unseen individuals**
- CatBoost reaches iAUC R 0.60 and R² 0.36.
- Carbohydrate-only reaches R 0.16.
- Microbiome adds no value: +3.2 MAE, CI includes 0.

**Duke and external validation**
- Duke R² is at most 0.13.
- No external transfer.
- Duke→BUT R² is near zero, and the NHANES PHQ-9 null results from Phase 4 are preserved.

**Personalization**
- On CGMacros, a shrunken individual offset gives small gains (k=10: −10.5 MAE [−17.6, −3.6]).
- On Duke there is no gain.
- k=40 is not evaluable.

**Synthetic controls**
- The heterogeneous scenario detects a gain.
- The null scenario does not (n=100 and n=1000).

## Not done / limits (do not overstate)

**Calibration and modelling**
- No trusted population prior is installed, so experimental calibration abstains by design.
- CGMacros is CC BY-NC-SA, so no CGMacros-trained artifact may be deployed commercially.
- No prospective or interventional validation has been done, and nothing shows clinical efficacy.
- Nothing has regulatory approval or is production-ready.

**Data access**
- HPP and the Weizmann/DayTwo data were not accessed.
- Shanghai is blocked by the release/rights guard.

**Infrastructure and frontend**
- The full Compose stack (Redis, object storage, frontend) was not re-verified.
- The frontend is untouched; API changes are additive only.
- The backend-only stack containers are stopped and their volume is kept.
