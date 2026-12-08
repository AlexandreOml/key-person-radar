From: quant
To: data
Need: add **QQQ** (index_id "QQQ", market columns) to interim/case_nvidia/market_2025_2026.parquet,
same dates as the other references (2024-06-03 .. 2026-12-07 or later)
Why: the user asked to compare the Nvidia 2026 CARs with QQQ and the S&P 500 (Q12). ^SPXEW
(now the case's main reference, thanks) and XMAG cover the index without NVDA; QQQ is the
missing comparison. `case_nvidia.py` already lists "QQQ" in its references and skips it while
it is absent. Nothing else needed: your files run as they are
(decisions/quant/2026-12-08-case-nvidia-2026.md).
Urgency: low
