# Stage 2C — Extra Text-Layer Candidates (Unreviewed)

- **Source file:** `project_sources/Full Report/final report.pdf`
- **SHA-256 (verified):** `262e97cf805a6294a0dc2433808ba55c758a5787c11c21ebef33c1bfae9b223f`
- **Extraction method:** `pypdf` text layer only (Table 4 on PDF p24, Section 5.2.1 peak-power statement on PDF p25, Section 8.3 boundary quotes & raw equation lines on PDF p41).
- **Review status:** `unreviewed` (no value written into Data Contract V1.1, SourceCatalog, or any parameter record; nothing promoted).

## Extracted Records

| `candidate_id` | Page (PDF / Printed) | Table / Section | Row Label | `value_raw` | `value_numeric` | `unit_raw` | Proposed Class | Boundary Stated | Status | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `s2c-t4-dcdc` | 24 / 23 | Table 4 | Bidirectional DC-DC converter, each direction | `0.95` | 0.95 | `dimensionless` | `assumed` | not stated | `unreviewed` | Note column: "Assumed". |
| `s2c-t4-battery` | 24 / 23 | Table 4 | Battery charge or discharge, each direction | `0.96` | 0.96 | `dimensionless` | `assumed` | not stated | `unreviewed` | Note column: "Assumed". |
| `s2c-t4-oneway` | 24 / 23 | Table 4 | Charge path ηin = discharge path ηout | `0.912` | 0.912 | `dimensionless` | `calculated/model output` | not stated | `unreviewed` | Note column: "0.95 × 0.96". |
| `s2c-t4-roundtrip` | 24 / 23 | Table 4 | Storage round trip ηrt = ηin·ηout | `0.832` | 0.832 | `dimensionless` | `calculated/model output` | not stated | `unreviewed` | Note column: "0.912 × 0.912" (exact product 0.831744, printed 0.832). |
| `s2c-s521-peak-regen-power` | 25 / 24 | Section 5.2.1 | Peak regenerative DC-link power (full-car stop) | `about 2.6 kW` | 2.6 | `kW` | `calculated/model output` | drive DC link | `unreviewed` | Exact raw pypdf text: "because the peak regenerative DC -link power reaches about 2.6 kW at the start of the full-car stop." |
| `s2c-s83-boundary-quote-1` | 41 / 40 | Section 8.3 | DC-link vs storage-port measurement separation | `the energy actually accepted by storage is measured separately at the storage port` | null | `text` | `assumed` | drive DC link / storage terminals | `unreviewed` | Verbatim 13-word excerpt (< 20 words) from PDF p41. |
| `s2c-s83-boundary-quote-2` | 41 / 40 | Section 8.3 | Prevention of conflating DC-link and stored energy | `This distinction prevents DC-link recovered energy being reported as stored energy` | null | `text` | `assumed` | drive DC link / storage terminals | `unreviewed` | Verbatim 11-word excerpt (< 20 words) from PDF p41. |
| `s2c-s83-eq121-raw` | 41 / 40 | Section 8.3 | Eq. (121) DC-link regenerative power | `𝑷𝒅𝒄(𝒕) = 𝑽𝒅𝒄(𝒕) 𝑰𝒅𝒄,𝐫𝐞𝐠𝐞𝐧(𝒕) (121)` | null | `equation_raw` | `assumed` | drive DC link | `unreviewed` | Raw text line from pypdf. |
| `s2c-s83-eq122-raw` | 41 / 40 | Section 8.3 | Eq. (122) DC-link energy integral | `𝑬𝐫𝐞𝐠𝐞𝐧,𝐃𝐂 = ∫ 𝐦𝐚𝐱 𝑻 𝟎 (𝑷𝒅𝒄(𝒕),𝟎) 𝒅𝒕 (122)` | null | `equation_raw` | `assumed` | drive DC link | `unreviewed` | Raw text lines collapsed to single line from pypdf. |
| `s2c-s83-eq123-raw` | 41 / 40 | Section 8.3 | Eq. (123) storage-port energy integral | `𝑬𝐬𝐭𝐨𝐫𝐞𝐝 = ∫ 𝐦𝐚𝐱 𝑻 𝟎 (𝑽𝐬𝐭𝐨𝐫𝐞(𝒕) 𝑰𝐬𝐭𝐨𝐫𝐞(𝒕),𝟎) 𝒅𝒕 (123)` | null | `equation_raw` | `assumed` | storage terminals | `unreviewed` | Raw text lines collapsed to single line from pypdf. |
