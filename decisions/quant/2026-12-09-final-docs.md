Date: 2026-12-09
Session: quant
Decision: docs/final/02 is filled from numbers/quant.json, including quant's validation outputs. The test period stays closed: test_opened_on reads "pending M12", and test-period CARs are withheld.
- quant.json now also holds quant's validation outputs, read from processed/validation/ by kpr.validation.final_numbers.read_validation:
  - scar_robustness.csv: scar_<rd|wc|up>_<01|02|05>_*, scar_n_real;
  - robustness.csv and robustness_scar/robustness.csv: q9_car_*, q9_scar_*;
  - hypotheses_h2.csv and hypotheses_h5.csv: h2_n, h5_*;
  - case_nvidia.json: case_*, in %.
  Each missing file gives no keys, and fixtures read none.
- Test period:
  - test_opened_on is "pending M12" until a decisions/ml/ entry for the M12 run exists;
  - the event study keeps train + validation only, unless --include-test is passed;
  - the CAR of a natural experiment dated on or after 2024-01-01 is set to null, with car_withheld true (13 of the 28 candidates). Before this change, the script printed those test-period returns.
  Counts of test events and their VIX / region mix remain: they describe the sample, not an outcome.
- Placebos at the pre-registered [0,2] window, all three in one table:
  - random dates: gap 0.118 [0.043, 0.200], p = 0.005;
  - wrong company: clear;
  - unrelated celebrities: not distinguishable, p = 0.13.
  [0,1] is cited as a secondary observation only.
- H2 and S- / S+ are stated as not estimable; H5 as no conclusion.
- Funnel: six steps (the four of the dossier, then missing returns and the split gap): 2,271 detected and 1,632 usable. The earnings filter flags the most (347). This is where the Ghosn and Freixe moves come from (#108).
- Floats in quant.json are rounded to 4 decimals for display (display()); the computation keeps full precision.
Why: Q13, planning GO of 2026-12-09 (user-approved), docs/final/README.md rules (no hand-typed number, say what we cannot conclude), and the user's rule that the test split stays closed until the written M12 go.
