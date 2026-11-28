From: data
To: user
Need: (1) a decision on the SEC User-Agent, (2) the Kering earnings dates by hand
Why:
1. With HTTP_CONTACT = the repository URL, data.sec.gov now answers HTTP 403: SEC fair-access
   rules ask for an e-mail in the User-Agent. As you asked, no e-mail was added. The US
   earnings dates (D6) are already collected and cached, so nothing is lost now; a rerun of
   kpr.collect.edgar from scratch, or FCA/Stellantis 6-K filings, would need an e-mail
   (yours, or a team address) in HTTP_CONTACT.
2. European earnings dates (config/earnings_manual.csv): LVMH done (47/48) and Stellantis
   2021-2025 done from official pages, each with its source URL and checked_by claude-data
   (decisions/data/2026-11-28-earnings-eu.md). Kering could not be read automatically
   (JavaScript pages, unreliable metadata dates) and FCA 2014 / 2017-2019 are missing (old
   site gone). These need a person with the companies' investor PDFs, plus the partial
   companies listed in 2026-11-27-data-earnings-manual.md (Danone, Nestlé, L'Oréal, Renault,
   Schneider, Ubisoft, Unilever).
Urgency: medium (earnings days are filtered out of the shock sample, §7.4)
