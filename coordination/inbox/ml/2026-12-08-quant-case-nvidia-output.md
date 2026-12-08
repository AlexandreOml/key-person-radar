From: quant
To: ml
Need: (1) make `export_app.case_from_quant` accept `model.expected_abs_car = None`; (2) when
Q12 is merged and run, the page can use the new keys of processed/validation/case_nvidia.json.
Why:
1. `expected_abs_car` is None whenever S- / S+ or the end-of-2025 score are missing, which is
   the case today. Then `100 * model.get("expected_abs_car", float("nan"))` and
   `sign * model.get(...)` raise TypeError: `.get` returns None, not the default, when the
   key exists.
2. `python -m kpr.validation.case_nvidia --crisis-runs` writes case_nvidia.json. Its top level
   is the resignation run (2026-11-12), the same shape as before. New keys:
   - `runs`: the three dates (11-12 negative, 11-23 positive, 11-08 negative with
     `approximate_date: true`);
   - `benchmarks`: CAR against ^GSPC / QQQ / ^SP500EW / peers;
   - `news.case_events.in_window` / `in_estimation_window`: rows of
     config/case_nvidia_events.csv with their position k;
   - `windows.absence` (CAR 2026-11-09 to 2026-11-20) and `windows.control` (AR on 2026-11-17
     and 2026-11-18, earnings without Huang), per reference.
   The roles crisis / control / competing_news for the timeline are in
   config/case_nvidia_events.csv (`load_case_events`).
Urgency: low (the real run waits for data's 2025-2026 files)
