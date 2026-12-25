# Braking Bad AI

**Regenerative Elevator Energy Analysis & Estimation Assistant**

*مساعد ذكي لتحليل وتقدير استرجاع طاقة الكبح المتجددة في المصاعد الكهربائية بحبال الجر.*

🏆 **1st Place** — Electrical Power & Machines Engineering Project, Faculty of Engineering, Cairo University  
🌐 **Live Demo:** [brakingbad-ai.up.railway.app](https://brakingbad-ai.up.railway.app)

---

## Overview

**Braking Bad AI** is a bilingual engineering decision-support platform and conversational assistant for analyzing regenerative braking energy recovery in counterweighted traction elevators. Built as the software and pre-feasibility companion to the **Braking Bad** Hybrid Energy Storage System (HESS) engineering project, it combines a deterministic Python calculation engine with a grounded Gemini conversational layer to estimate:

- **Annual Gross Regenerative Energy** (`kWh/year`)
- **Annual Usable Energy** after conversion and storage charge/discharge losses (`kWh/year`)
- **Annual Financial Savings** (defaulting to `EGP`, or any user-specified currency)
- **Estimated Simple Payback Period** (when an incremental system cost is provided)

---

## Project Highlights (Case Study & HESS Simulation)

Alongside the web assistant, the underlying engineering study models a **Hybrid Energy Storage System (HESS)** (`48 V / 80 Ah` 13S NMC Li-ion battery + `48 V / 165 F` supercapacitor bank) coupled to the DC-link of a gearless traction elevator (**Alberto Sassi G-180 T3**, `630 kg`, `0.80 m/s`, `2:1` roping, **Altivar 71** drive) while retaining the original OEM braking resistor and safety circuits as an automatic fallback:

| Metric | Result |
| :--- | :--- |
| **Traction-Drive Grid Energy Saving** (`10 m` trip, analytical) | **~48.7%** |
| **Net Returned Energy** (`500 trips/day`) | **303.9 kWh/year** (`2.002 Wh` regen → `1.826 Wh` stored → `1.665 Wh` returned per trip) |
| **Peak Battery Current Reduction** (HESS stress test, `60 s` LPF EMS) | **-77.0%** (`137.0 A` → `31.5 A`) |
| **Overvoltage Protection** (saturation stress test) | **48.0 V** clamping with **zero overshoot** + OEM braking resistor spillover |
| **Battery 2-ESC Model Accuracy** (`+25 °C` dynamic profile) | **-85.6% RMSE** (`31.2 mV` → `4.5 mV`) |

---

## Key Features

- **Two Analysis Modes:**
  - **Expert / Case Study Mode:** Evidence-grounded Q&A and deterministic full-input modeling aligned with the project's analytical traction-elevator study.
  - **Simple Estimation Mode:** Fast, range-based annual estimates from plain inputs—building height or floor count, passenger capacity, daily usage level or operating hours, installation type (new or existing), electricity tariff, and optional system cost.
- **Deterministic Calculation Engine + Gemini Conversational Layer:**
  - All numerical results are computed by deterministic Python modules—never guessed in free text.
  - **Verification & Safety Guardrails:** Strict numeric grounding (blocks any draft response containing unverified figures), prompt-injection sanitization, and safety boundaries (no invented numbers, no safety/wiring/bypass advice, and no field-measurement claims).
- **Modern Bilingual Web UI:**
  - Single-window chat interface with **Arabic (RTL)** and **English (LTR)** support (automatic per-message direction + manual toggle).
  - Mobile-responsive layout with automatic and manual **Light / Dark** themes and theme-aware branding.
  - Zero external CDN dependencies and a lightweight Python standard-library HTTP server.

---

## Quick Start (Local)

### Prerequisites

- Python **3.13+** (standard library only for the server and core engine)
- A Gemini API key and model name configured in your environment (or a local `.env` file, which is ignored by Git):
  - `GEMINI_API_KEY`
  - `GEMINI_MODEL`

### Run the Local Web App

```bash
python -B -m engineering.chatbot.web
```

Then open **http://127.0.0.1:8765** in your browser.

### Run the Test Suite

```bash
python -m unittest discover -s engineering/tests
```

*(Verified offline test suite: **315** tests passing on `main`, **317** on `render-deploy`.)*

---

## Cloud Deployment (Railway)

The live deployment runs from the **`render-deploy`** branch on **Railway**:

- **Live URL:** [https://brakingbad-ai.up.railway.app](https://brakingbad-ai.up.railway.app)
- **Start Command:** `python -B -m engineering.chatbot.web`
- **Port:** `8080` (`0.0.0.0`)
- **Required Environment Variables:** `GEMINI_API_KEY`, `GEMINI_MODEL`

---

## Project Structure

```text
engineering/
├── chatbot/
│   ├── conversation/      # Gemini REST function-calling agent, tools, and session memory
│   ├── expert/            # Deterministic full-input calculation engine and formatter
│   ├── simple/            # Plain-language interview session, defaults loader, and range engine
│   ├── web/               # Stdlib HTTP server and single-file chat UI (static/)
│   ├── guardrails.py      # Numeric grounding, sanitization, and safety checks
│   ├── knowledge.py       # Read-only manifest retrieval with provenance
│   └── gemini_provider.py # Stdlib urllib Gemini REST adapter
└── tests/                 # Offline unit and integration test suite
```

---

## Team & Supervision

**Faculty of Engineering, Cairo University** — Electrical Power & Machines Engineering Department

- **Team Members:** Ahmed Sayed, Eslam Ahmed, Ahmed Maged, Ahmed Safwat, Ahmed Khaled, Soheil Sameh, Mohamed Ashour, Mohamed Nasser, Mohamed Yasser, Youssef Salama
- **Supervised By:** Dr. Mohamed Nady

---

## Note / Disclaimer

All numerical outputs produced by **Braking Bad AI** are **analytical engineering estimates** derived from declared assumptions, deterministic equations, and standard references—**not field measurements or datasheet verifications**. Always consult a qualified elevator engineer and OEM supplier before equipment sizing, procurement, or installation.