# NEXT STEPS

1. **Decide the population-prior source.**
   - Use Duke/BUT (commercial use with attribution) or the organisation's own consented data.
   - Or get written commercial permission for CGMacros.
   - Only then write `model_artifact_root/precision/population-state.json` and its manifest
     (licence plus `allowed_uses`).
2. **Run a prospective pilot** under ethics approval to test individual calibration.
   - Pre-register the primary outcome: per-person MAE versus the population model at k=10/20 meals.
   - Include a null-gain stopping rule.
3. **Literature still owed.**
   - Full text of Ben-Yacov 2021, Howard 2020 and Wolever 2025.
   - A complete PMC retrieval of Mendes-Soares 2019.
   - Update `weizmann_review` access statuses honestly.
4. **Shanghai:** review the new figshare release and licence, then update the guard in
   `scripts/research_download_cgm.py`.
5. **HPP:** pursue access only through a pheno.ai data-access agreement. Keep any data outside
   this repository.
6. **Allergen metadata:** complete the manual review for the Swiss V7.1 foods used in planning.
   Automatic planning stays blocked until that is done.
7. **Full stack:** re-verify the full Compose stack (Redis, object storage, frontend) against the
   new API. Add frontend views only if clinicians request them.
8. **Synthetic scale-up:** consider parallelising `weizmann_synthetic_validation.py`, which takes
   about 88 s per scenario at n=1000.
