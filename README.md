---
title: Braking Bad AI
sdk: gradio
app_file: app.py
pinned: false
---

# Braking Bad AI

**Regenerative Elevator Energy Analysis & Estimation Assistant**

*مساعد ذكي لتحليل وتقدير استرجاع طاقة الكبح المتجددة في المصاعد الكهربائية بحبال الجر.*

---

## Overview

**Braking Bad AI** is an engineering decision-support platform and conversational assistant for analyzing regenerative braking energy recovery in counterweighted traction elevators. It combines a deterministic Python calculation engine with a grounded conversational layer to estimate:

- **Annual Gross Regenerative Energy** (`kWh/year`)
- **Annual Usable Energy** after storage charge/discharge losses (`kWh/year`)
- **Annual Financial Savings** (defaulting to `EGP`, or any user-specified currency)
- **Estimated Simple Payback Period** (when a supplier system cost is provided)

---

## Key Features

- **Two Analysis Modes:**
  - **Case Study Mode:** Evidence-grounded Q&A and deterministic modeling based on the project's analytical traction-elevator case study.
  - **Simple Estimation Mode:** Fast, range-based annual estimates from plain inputs—building height or floor count, passenger capacity, daily usage level or operating hours, installation type (new or existing), electricity tariff, and optional system cost.
- **Deterministic Calculation Engine + Gemini Conversational Layer:**
  - All numerical results are computed by deterministic Python modules—never guessed in free text.
  - Strict numeric grounding, prompt-injection sanitization, and safety guardrails (no invented figures, no safety/wiring/bypass advice, and no field-measurement claims).
- **Modern Local Web UI:**
  - Single-window chat interface with bilingual **Arabic (RTL)** and **English (LTR)** support (automatic per-message direction + manual toggle).
  - Mobile-responsive layout with automatic and manual **Light / Dark** themes and theme-aware branding.
  - Zero external CDN dependencies, stdlib-only local HTTP server pinned to `127.0.0.1`.

---

## Quick Start (Local)

### Prerequisites

- Python **3.13+** (standard library only for the server and core engine)
- A Gemini API key and model name configured in your local environment (or a local `.env` file, which is ignored by Git):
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

---

## Project Structure

```text
engineering/
├── chatbot/
│   ├── conversation/      # Gemini REST function-calling agent, tools, and session memory
│   ├── expert/            # Deterministic full-input calculation engine and formatter
│   ├── simple/            # Plain-language interview session, defaults loader, and range engine
│   ├── web/               # Local 127.0.0.1 HTTP server and single-file chat UI (static/)
│   ├── guardrails.py      # Numeric grounding, sanitization, and safety checks
│   ├── knowledge.py       # Read-only manifest retrieval with provenance
│   └── gemini_provider.py # Stdlib urllib Gemini REST adapter
└── tests/                 # Offline unit and integration test suite
```

---

## Note / Disclaimer

All numerical outputs produced by **Braking Bad AI** are **analytical engineering estimates** derived from declared assumptions, deterministic equations, and standard references—**not field measurements or datasheet verifications**. Always consult a qualified elevator engineer and OEM supplier before equipment sizing, procurement, or installation.
