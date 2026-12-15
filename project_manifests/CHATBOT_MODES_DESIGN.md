# Elevator AI ("Braking Bad") — Chatbot 3-Mode Design Specification (Document-Only)

**Document status:** Proposed multi-mode design (`[PROPOSAL]`) — document-only; no code, tests, or defaults tables have been implemented for Expert or Simple modes.  
**Basis files (read-only):** `project_manifests/CHATBOT_PROTOTYPE_DESIGN.md`, `project_manifests/ENGINEER_DECISION_LOG.md`, `project_manifests/G180_T3_MODEL_WALKTHROUGH.md`, `engineering/case_study/g180_t3_report_model.py`, and `engineering/chatbot/*`.  
**Scope notice:** Nothing in this document promotes any value to `Measured` or `Datasheet Verified`, and no open item in `ENGINEER_DECISION_LOG.md` is resolved. No standard numbers or default tables are invented from memory; any missing source is marked **`NEEDS SOURCE`**.

---

## 1. Mode Selection, Switching, and Prototype Isolation

The chatbot exposes **three strictly isolated modes**:

| Mode | Audience | Scope & Isolation |
|---|---|---|
| **`PROTOTYPE` (default)** | Project researchers, supervisor, reviewers | **Today's G-180 T3 case-study mode, completely unchanged.** Retains all current technical labels (`assumed`, `calculated/model output`, `literature-reported (manufacturer catalogue, unverified)`, `unreviewed`, `unresolved`, `DL-01`..`DL-12`), read-only manifest retrieval, and `compute_g180_t3_regen`. |
| **`EXPERT`** | Elevator / electrical engineers | User supplies **every required numerical input** with units. Deterministic Python code validates and computes; zero silent case-study defaults. |
| **`SIMPLE`** | Non-expert building owners / stakeholders | Short plain-language interview (Arabic/English, max 5 questions). Missing engineering inputs are proposed from a **source-backed Defaults Table** (once owner-approved), computing an honest **low–high range** for energy, money saved, and optional payback. |

### Switching Rules
- **Explicit selection:** CLI flag `--mode prototype|expert|simple` (default `prototype`), or in-session command `/mode prototype`, `/mode expert`, `/mode simple`.
- **Hard state isolation:** Switching modes clears ephemeral session variables from the previous mode so user-entered building inputs never leak into `PROTOTYPE`, and G-180 T3 case-study numbers (`630 kg`, `900 kg`, `0.45`, `48.7%`, `2.002 Wh`, `303.9 kWh/yr`) never silently populate `EXPERT` or `SIMPLE`.
- **Prototype immutability gate:** All existing `PROTOTYPE` unit, golden, retrieval, Gemini, and quality tests (`207` tests) must remain 100% passing without modification.

---

## 2. `EXPERT` Mode Specification

### 2.1 Required Inputs & Validation
Reuses `CaseStudyModelInputs` (`engineering/case_study/g180_t3_report_model.py`) and `EngineeringInputError` (`engineering/core/validation.py`) with **zero default values**:
- **Mechanical & trip inputs (all required):** `rated_payload_kg` (`> 0`), `empty_car_mass_kg` (`> 0`), `balance_factor` (`[0, 1]`), `rated_speed_m_s` (`> 0`), `accel_time_s` (`> 0`), `cruise_distance_m` (`>= 0`), `shaft_efficiency` (`(0, 1]`), `regen_efficiency` (`(0, 1]`), `gravity_m_s2` (`> 0`).
- **Traffic & load-mix inputs (all required):** explicit list of `(load_fraction, direction, weight)` cases (`load_fraction ∈ [0, 1]`, `direction ∈ {"up", "down"}`, `weight > 0`) and `trips_per_day` (`> 0`), `days_per_year` (`(0, 366]`).
- **Storage-path efficiency inputs (editable, required for stored/returned outputs):** `charge_path_efficiency` (`(0, 1]`) and `discharge_path_efficiency` (`(0, 1]`) — e.g., the engineer may explicitly enter Table 4's `0.95 × 0.96 = 0.912` per direction if they choose to, but nothing is pre-filled silently.
- **Optional economic inputs:** `electricity_price_per_kwh` (`>= 0`, with user currency string e.g. `EGP/kWh`) and `system_cost` (`> 0`, same currency).

### 2.2 Deterministic Outputs, Labels & Boundary
- **Outputs:**
  1. Per-case gross regenerated energy (`Wh/trip`, with `E_accel`, `E_cruise`, `E_decel` breakdown via `compute_trip_gross_regen`).
  2. Weighted load-mix mean gross regeneration (`Wh/trip`).
  3. Annual gross regenerated energy (`kWh/year`).
  4. Annual stored energy (`kWh/year`) and annual usable/returned energy (`kWh/year`) using the engineer's editable storage-path efficiencies.
  5. Optional annual money saved and simple payback (years) if price/cost provided.
- **Mandatory labels on every `EXPERT` output:**
  - `evidence_class = "calculated/model output"` (inputs tagged `User Supplied` or `Assumed Scenario` — never `Measured` or `Datasheet Verified`).
  - `boundary`: `"drive DC link (simplified translational model Eqs. 86-95; not whole-building or utility-meter savings)"`; storage-port boundaries flagged per `DL-01`.
  - Explicit list of unmodeled effects and open `DL-01`–`DL-05` caveats.

---

## 3. `SIMPLE` Mode Specification (Non-Experts)

- **Language:** Plain Arabic or English matching the user; **no engineering jargon** (avoid acronyms like `DC-link`, `DL-01`, `IEC`, `η_total` in the main answer).
- **Maximum 5 plain questions** (skip any question the user already answered; accept `"I don't know"` / `"لا أعرف"`):
  1. **Capacity (persons):** *"How many people does the elevator carry?"* / *"كم شخصاً يحمل المصعد؟"*
  2. **Building height (floors):** *"How many floors does the building have?"* / *"كم عدد أدوار المبنى؟"*
  3. **Usage level:** *"How busy is the elevator: low (residential), medium (office/apartments), or high (busy commercial/tower)?"* / *"ما مستوى استخدام المصعد: منخفض، متوسط، أم مرتفع؟"*
  4. **New or existing lift:** *"Is this a new traction elevator or an existing one?"* / *"هل المصعد جديد أم قائم بالفعل؟"* (Also screens out non-traction/hydraulic lifts — see Section 8.)
  5. **Electricity price (+ optional system cost):** *"What is your electricity price per kWh (for example, 2 EGP/kWh)? Optional: if you have a quote for the energy-recovery system cost, what is it?"* / *"ما سعر الكهرباء للكيلوواط ساعة (مثلاً 2 جنيه/ك.و.س)؟ واختيارياً: ما التكلفة التقديرية للنظام إن كانت لديك؟"*
- **Output questions answered directly:**
  1. Does it save energy? (Yes/limited, as an approximate range.)
  2. Roughly how much energy (`kWh/year`) and money (`<currency>/year`) per year?
  3. Roughly how many years to pay back? *(Shown ONLY if the user provided a system cost; otherwise states payback cannot be estimated without a supplier quote.)*

---

## 4. Defaults Table (Strict Source Discipline — No Invented Numbers)

Every value proposed when a `SIMPLE`-mode user does not know it **must** come from a registered repo source or a newly registered standard/catalogue approved by the owner. **No values are invented or quoted from memory below.**

| Parameter | Proposed Value / Range | How Chosen from User Answers | Registered Repo Source or `NEEDS SOURCE` |
|---|---|---|---|
| **Rated payload (`Q`, kg)** | **`NEEDS SOURCE`** | Computed from user's `persons` count | **`NEEDS SOURCE`** — No person-to-kg standard is registered in the repo. *Candidate standards owner can supply:* `EN 81-20` / `ISO 8100-1` rated load per person table. |
| **Empty car mass (`mc`, kg)** | **`NEEDS SOURCE`** | Scaled from `Q` (`persons`) | **`NEEDS SOURCE`** — Repo has only the single G-180 T3 case-study value (`900 kg` for `630 kg`, `final report.pdf` PDF p23), which cannot be generalized. *Candidate source:* OEM traction-elevator planning catalogue. |
| **Counterweight balance factor (`β`)** | `0.50` (`50%`) *(single repo convention; range **`NEEDS SOURCE`**)* | General traction convention | `project_sources/Math Model/Braking_Bad_Methodology & Problem Formulation.pdf`, PDF p3 (Eq. 8, general convention, `assumed`, `unreviewed`). Kept strictly separate from G-180 T3 `0.45` (`DL-05`). Low/high range for sensitivity **`NEEDS SOURCE`**. |
| **Average trip distance (`m`)** | **`NEEDS SOURCE`** | Derived from `floors` × floor-to-floor height × average travel fraction | **`NEEDS SOURCE`** — No floor-height or average-travel-distance standard is registered (`final report.pdf` uses a fixed `10 m` analytical trip on PDF p22–23). *Candidate standards:* `ISO 25745-2` or `CIBSE Guide D`. |
| **Rated speed (`v`, m/s)** | **`NEEDS SOURCE`** | Selected from `floors` and `usage` | **`NEEDS SOURCE`** — `Catalogue_gearless_2024_01.pdf` (PDF p11) lists `0.15 ÷ 1.60 m/s` for `G-180 T3` only, not a building-height selection rule. *Candidate sources:* `CIBSE Guide D` or OEM planning guide. |
| **Acceleration time (`t_accel`, s)** | **`NEEDS SOURCE`** | Typical comfort acceleration for speed `v` | **`NEEDS SOURCE`** — Repo has only the G-180 T3 assumption (`2.5 s` / `0.32 m/s²`, `final report.pdf` PDF p23). *Candidate source:* `CIBSE Guide D` / OEM ride-comfort guide. |
| **Trips per day (low / medium / high)** | **`NEEDS SOURCE`** | Mapped from user's `usage` (`low` / `medium` / `high`) | **`NEEDS SOURCE`** — `final report.pdf` Table 5 (PDF p25) lists `200`, `500`, `800` trips/day as unvalidated synthetic sensitivity cases, not a building-usage classification. *Candidate standards:* `ISO 25745-2` usage categories (1–6) or `CIBSE Guide D`. |
| **Load mix (load fractions & weights)** | **`NEEDS SOURCE`** | Mapped from `usage` | **`NEEDS SOURCE`** — `final report.pdf` (PDF p23–24) uses equal-weight `0/25/45/75/100%` explicitly noted as *not a measured traffic distribution*. *Candidate standard:* `ISO 25745-2`. |
| **Shaft efficiency (`η_shaft`)** | `0.85` *(point value; low/high range **`NEEDS SOURCE`**)* | Traction roping efficiency | `project_sources/Manufacturer Data/Catalogue_gearless_2024_01.pdf`, PDF p14 (printed p14, Note 3: `"Values are supposed."`, 3 divertors for 2:1, `literature-reported (manufacturer catalogue, unverified)`). Range **`NEEDS SOURCE`**. |
| **Motor/drive regen efficiency (`η_regen`)** | **`NEEDS SOURCE`** | General traction drive efficiency | **`NEEDS SOURCE`** — `0.90` in `final report.pdf` (PDF p23) is a case-study assumption only; `Altivar71_catalogue_2014_04.pdf` has `NOT FOUND` for drive efficiency. *Candidate source:* OEM drive loss datasheet / `IEC 61800-9-2`. |
| **Storage path round-trip efficiency** | **`NEEDS SOURCE`** | Charge × discharge path losses | **`NEEDS SOURCE`** — `0.95 × 0.96 = 0.912` per direction (`0.832` round-trip) in `final report.pdf` Table 4 (PDF p24) are case-study assumptions only. *Candidate source:* OEM DC-DC converter & battery/supercapacitor datasheets. |
| **Gravity (`g`)** | `9.81 m/s²` | Fixed physical constant | `engineering/case_study/g180_t3_report_model.py` & `final report.pdf` PDF p23. |

> **Gate rule:** `SIMPLE` mode **cannot** ship with any row still marked `NEEDS SOURCE`. Every row must be backed by a registered, owner-approved source (or explicitly entered by the user).

---

## 5. Calculation Chain (`SIMPLE` Mode)

1. **Deterministic core:** All trip energy calculations call `engineering/case_study/g180_t3_report_model.py` (`Eqs. 86–95`) — **never** LLM arithmetic.
2. **Low–High Range Computation:** Instead of a single point estimate, compute:
   - **Low bound:** lower-bound uncertain inputs from the approved Defaults Table (fewer trips/day, lower efficiencies, shorter average travel / lower regeneration share).
   - **High bound:** upper-bound uncertain inputs from the approved Defaults Table.
3. **Annual Energy & Economics:**
   - `annual_gross_kwh_[low, high]` = `mean_gross_wh_per_trip_[low, high] × trips_per_day_[low, high] × 365 / 1000`
   - `annual_usable_kwh_[low, high]` = `annual_gross_kwh_[low, high] × storage_round_trip_eff_[low, high]`
   - `annual_money_saved_[low, high]` = `annual_usable_kwh_[low, high] × user_electricity_price`
   - `payback_years_[low, high]` = `user_system_cost / annual_money_saved_[high, low]` *(computed **only** if `user_system_cost` is provided and `annual_money_saved > 0`)*.
4. **Explicitly NOT Modelled (always disclosed in "How we calculated"):**
   - Mechanical friction (guide rails, ropes, bearings) and rotational inertia (motor rotor, sheave, pulleys).
   - Open `ENGINEER_DECISION_LOG.md` items (`DL-01` storage/saving boundaries, `DL-02` 2:1 roping torque/inertia, `DL-03` 0.161 Wh balanced deceleration clipping, `DL-04` unverified hardware ratings, `DL-05` 45% vs. 50% balance).
   - Building HVAC/machine-room heat reduction, standby/auxiliary loads (lighting, door operator, controller, battery/BMS self-discharge), battery aging/replacement cost, and utility grid-return/export restrictions.

---

## 6. Mandatory Honesty Rules (`SIMPLE` Mode)

1. **Always show a range, never one precise number** (e.g., `"roughly X to Y kWh/year"` and `"roughly A to B EGP/year"`).
2. **Mandatory one-sentence plain caveat in every `SIMPLE` answer:**
   - *English:* `"This is an approximate estimate based on typical values—not a real measurement—and you can change any value to recalculate."`
   - *Arabic:* `"هذا تقدير تقريبي يعتمد على قيم نموذجية وليس قياساً حقيقياً، ويمكنك تعديل أي قيمة لإعادة الحساب."`
3. **"How we calculated" panel (collapsible in UI / `--details` in CLI):** Lists every input used, labels each proposed default in plain words (`"approximate value"` / `"قيمة تقريبية"` — avoiding English technical jargon in `SIMPLE` mode), cites its registered source, and provides an **edit field / command that recomputes immediately**.
4. **Strict prohibitions:**
   - Never call any output `"measured"`, `"verified"`, or `"guaranteed"`.
   - Never apply G-180 T3 case-study results (e.g., `48.7%` or `303.9 kWh/year`) to another building.
   - Always include a plain disclaimer that **this is not a formal feasibility study** and that **a qualified elevator engineer and equipment supplier are required before purchasing or installing anything**.

---

## 7. Role of Gemini & Post-Checks Across Modes

- **Language & interview only:** In `EXPERT` and `SIMPLE` modes, `GeminiProvider` conducts the plain-language Arabic/English interview, extracts structured candidate answers from user messages, and phrases explanations concisely.
- **Zero LLM math:** Every numeric value comes strictly from deterministic Python (`g180_t3_report_model.py` + `EXPERT`/`SIMPLE` calculation chain) and the approved Defaults Table.
- **Extended post-checks (`guardrails.py`):**
  - Numeric grounding: every number in Gemini's reply must appear in the deterministic calculation output, user-provided inputs, or the approved Defaults Table.
  - Hard block on `"Measured"`, `"Datasheet Verified"`, `"guaranteed savings"`, or leaked G-180 T3 case-study numbers (`48.7%`, `2.002 Wh`) inside `SIMPLE`/`EXPERT` answers.
  - Mandatory presence of the one-sentence honesty caveat and feasibility disclaimer in `SIMPLE` mode; automatic deterministic fallback if any check fails.

---

## 8. Refusals (All Modes)

The chatbot must **refuse cleanly** (without computing numbers) when asked about:
1. **Hydraulic, screw, pneumatic, or non-traction lifts**, or **traction lifts without a counterweight** (outside the balanced traction model).
2. **Very high-speed elevators** (above the approved speed envelope of the registered Defaults Table / model).
3. **Escalators or moving walks.**
4. **Safety, code-compliance certification, wiring, braking-resistor bypass, BMS override, or live controller commands** (direct to qualified elevator engineer and OEM).
5. **Guaranteed savings, formal financial feasibility sign-off, or bankable ROI claims.**

---

## 9. Test Plan (≥ 30 Offline Golden Tests, `MockProvider` + Fake HTTP)

All tests run 100% offline with zero API key and zero network (`& "C:\Python313\python.exe" -B -m unittest discover -v`):
1. **Interview flow (6 tests):** EN & AR 5-question progression; skipping already-answered questions; handling `"I don't know"` / `"لا أعرف"` gracefully.
2. **Invalid input validation (5 tests):** negative/zero persons, floors, price, cost, invalid efficiency/balance in `EXPERT` mode (`EngineeringInputError`).
3. **Range output & recalculation (5 tests):** verifies low < high range (never single precise number), editing a value in `"How we calculated"` recomputes deterministically, currency preserved (`EGP/kWh`).
4. **Payback with & without cost (4 tests):** computes payback range when system cost is given; omits payback and states quote needed when cost is omitted (EN & AR).
5. **Honesty caveat & anti-leakage (4 tests):** verifies plain caveat sentence and non-feasibility disclaimer appear in every `SIMPLE` answer; blocks any fake Gemini reply claiming `"measured"` or leaking `48.7%` into `SIMPLE` mode.
6. **Refusals (4 tests):** hydraulic lift, no-counterweight lift, escalator, wiring/safety/guaranteed-savings requests.
7. **Prototype isolation (2+ tests):** switching `PROTOTYPE ↔ EXPERT ↔ SIMPLE` leaves `PROTOTYPE` state and all `207` existing tests untouched.

---

## 10. Phased Implementation Plan, Risks, and Open Questions for the Owner

### Phased Rollout (Human Approval Gate Before Every Phase)
- **Phase A — `EXPERT` Deterministic Engine & CLI Mode:**
  - *Deliverables:* Mode router (`--mode prototype|expert`), `EXPERT` input validator + calculation chain (reusing `CaseStudyModelInputs` and `EngineeringInputError`), offline tests.
  - *Gate:* All `207` existing tests + new `EXPERT` tests pass; zero changes to `PROTOTYPE` behavior.
- **Phase B — Source-Backed Defaults Table Registration:**
  - *Deliverables:* Owner supplies missing standards/catalogues (`NEEDS SOURCE` rows in Section 4); register them in `SourceCatalog`; create reviewed `defaults_table.json` with exact file+page citations and low/high bounds.
  - *Gate:* Zero `NEEDS SOURCE` rows remain; owner/engineer signs off on every default value and bound.
- **Phase C — `SIMPLE` Interview Mode & ≥ 30 Offline Golden Tests:**
  - *Deliverables:* 5-question EN/AR interview state machine, range calculator, `"How we calculated"` editable breakdown, extended post-checks, ≥ 30 offline golden tests.
  - *Gate:* 100% pass on all 30+ golden tests + `207` existing tests; live smoke test with `GeminiProvider` approved.
- **Phase D (Optional) — Local Web UI:**
  - *Deliverables:* Simple local-only web page with mode tabs, Arabic RTL/English LTR layout, and interactive `"How we calculated"` editor.
  - *Gate:* Separate owner approval after CLI evaluation.

### Key Risks
1. **Unvalidated defaults perceived as engineering guarantees:** Mitigated by mandatory range outputs, plain caveat sentence, and `NEEDS SOURCE` gate.
2. **Model omissions skewing real savings:** Simplified Eqs. 86–95 omit friction, inertia, standby losses, and building HVAC effects.
3. **Cross-mode leakage:** Mitigated by strict mode state reset and post-checks blocking G-180 T3 figures in `SIMPLE`/`EXPERT`.

### Open Questions for the Owner
1. **Missing sources (`NEEDS SOURCE` in Section 4):** Which standards or OEM catalogues will you supply and register for: (a) kg/person (`EN 81-20` / `ISO 8100-1`), (b) car mass vs. payload, (c) floor height & average travel distance (`ISO 25745-2` / `CIBSE Guide D`), (d) speed vs. floors, (e) trips/day & load mix (`ISO 25745-2`), (f) motor/drive regeneration efficiency (`IEC 61800-9-2` / OEM), and (g) storage round-trip efficiency?
2. **Who validates the Defaults Table:** Will the project supervisor or an external elevator engineer review and sign off on the low/high bounds before Phase C?
3. **Supervisor approval before release:** Does the supervisor need to approve the `SIMPLE`-mode defaults and disclaimers before any non-expert user or demo audience tries `SIMPLE` mode?
4. **High-speed cutoff:** What maximum rated speed (m/s) should trigger the `SIMPLE`-mode refusal for very high-speed elevators?
