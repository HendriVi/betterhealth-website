# NEXT STEPS

1. **Prospective pilot.** Obtain ethics approval, a medical-device/regulatory assessment, registry
   entry and a DPIA for `documentation/prospective-validation-protocol.md` (draft v0.1), and have it
   reviewed by clinicians and a biostatistician. Nothing may start before then.
2. **Replace the remaining protocol assumption with data.** The structured (0.85, Hall 2018) and
   habitual-without-spacing (0.30, BUT) fractions are now measured. The spacing-instruction value
   (0.45) remains an assumption; take it from pilot data (`ASSUMPTION_BASIS` in
   `ml/individual/protocol.py`).
   - Reviewers should also decide on ≥12 test meals in weeks 11–12. The dry run shows power is
     low for modest individual effects (results §12).
   - Prefer a low-fat, high-carbohydrate reference meal (Hall 2018: ICC 0.84 vs 0.33–0.35).
3. **Population prior decision.** `population-prior-duke-but-v1` is commercially licensable but
   validates weakly; keep it uninstalled unless a research comparison needs it
   (`build_commercial_prior.py --install`). The better route is the organisation's own consented
   data. CGMacros stays research-only unless written commercial permission is obtained.
4. **Individual learning.** Re-evaluate on BetterHealth pilot data, especially beyond 40 meals
   (not evaluable in public data), and check interval calibration prospectively before any
   clinician-facing use.
5. **Timestamp quality.** quality-v2 (opt-in) and v1 trade specificity against late-logging
   sensitivity, and neither dominates (results §13). Collect independently recorded meal times
   in the pilot (for example supervised challenges) to validate either rule set before relying on
   it. Keep v1 as the default until then.
6. **Sensor switching.** Decide a policy for patients who change sensor type (recalibration is
   recommended; cross-sensor conversion failed).
7. **Literature still owed.** Full text of Ben-Yacov 2021, Howard 2020 and Wolever 2025; a complete
   PMC retrieval of Mendes-Soares 2019; update `weizmann_review` access statuses honestly.
8. **Shanghai:** re-check only if the figshare record gains an explicit licence.
9. **HPP:** pursue access only through a pheno.ai data-access agreement; keep data outside this
   repository.
10. **Allergen metadata:** complete the manual review for the Swiss V7.1 foods used in planning.
   Automatic planning stays blocked until that is done.
11. **Full stack:** re-verify the full Compose stack (Redis, object storage, frontend) against the
    new API. Add frontend views only if clinicians request them.
