# NEXT STEPS

1. **Prospective pilot.** Obtain ethics approval, a medical-device/regulatory assessment, registry
   entry and a DPIA for `documentation/prospective-validation-protocol.md` (draft v0.1), and have it
   reviewed by clinicians and a biostatistician. Nothing may start before then.
2. **Replace protocol assumptions with data.** The scorable fractions in
   `ml/individual/protocol.py` (0.85 / 0.45 / 0.30) are assumptions; update them from pilot
   calibration data and re-run `compare()`.
3. **Population prior decision.** `population-prior-duke-but-v1` is commercially licensable but
   validates weakly; keep it uninstalled unless a research comparison needs it
   (`build_commercial_prior.py --install`). The better route is the organisation's own consented
   data. CGMacros stays research-only unless written commercial permission is obtained.
4. **Individual learning.** Re-evaluate on BetterHealth pilot data, especially beyond 40 meals
   (not evaluable in public data), and check interval calibration prospectively before any
   clinician-facing use.
5. **Sensor switching.** Decide a policy for patients who change sensor type (recalibration is
   recommended; cross-sensor conversion failed).
6. **Literature still owed.** Full text of Ben-Yacov 2021, Howard 2020 and Wolever 2025; a complete
   PMC retrieval of Mendes-Soares 2019; update `weizmann_review` access statuses honestly.
7. **Shanghai:** re-check only if the figshare record gains an explicit licence.
8. **HPP:** pursue access only through a pheno.ai data-access agreement; keep data outside this
   repository.
9. **Allergen metadata:** complete the manual review for the Swiss V7.1 foods used in planning.
   Automatic planning stays blocked until that is done.
10. **Full stack:** re-verify the full Compose stack (Redis, object storage, frontend) against the
    new API. Add frontend views only if clinicians request them.
