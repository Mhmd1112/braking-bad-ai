# Regenerative Elevator AI - Project Overview

## Audit scope

This document records the repository audit completed on 2026-12-08. Original files under
`project_sources/` were not modified. Page references below mean PDF page numbers unless
otherwise stated; where a report prints a different page number, both are noted.

## What the project actually is

The research project is an analytical and simulation study of recovering regenerative energy
from a traction elevator. Its concrete case study is a gearless Alberto Sassi G-180 T3 machine,
fed by an Altivar 71 drive, with a proposed battery/supercapacitor hybrid storage branch connected
to the drive DC link. The existing braking resistor remains as the safety/fallback path.

The AI platform is a future extension, not a demonstrated controller. The source report explicitly
places physics-based accounting and measured electrical power ahead of any AI layer, and prohibits
AI from overriding BMS limits, safety trips, or certified elevator braking functions.
[Full Report/final report.pdf, pp. 36-40, especially pp. 39-40]

## Established technical baseline

- Case-study payload: 630 kg; 2:1 roping; 0.8 m/s; 10 m trip.
- Empty car: 900 kg; balance factor: 0.45; counterweight: 1,183.5 kg.
- Modelled machine: gearless, 20 poles, 3.5 kW and 130 N·m at the selected operating point.
- Trip profile: 2.5 s acceleration, 8 m cruise, 2.5 s deceleration; acceleration 0.32 m/s².
- Assumed shaft efficiency: 0.85; motor/drive regenerative efficiency: 0.90; aggregate: 0.765.
- Mean gross recovery: 2.002 Wh per one-way trip at the DC link.
- Assumed storage-path result: 1.826 Wh stored and 1.665 Wh returned per mean trip.
- At 500 trips/day and 365 days/year: 303.9 kWh/year returned and an estimated 48.7%
  traction-drive grid-energy saving.
- Peak regenerative DC-link power: approximately 2.6 kW in the case study.
- Proposed storage: 13S NMC, 80 Ah, nominal 48 V, plus 48 V/165 F supercapacitor;
  60 s low-pass frequency split; 40-46 V supercapacitor reserve ramp.
[Full Report/final report.pdf, pp. 21-24, 36-38]

These are analytical/simulation results under stated assumptions. They are not field-validated
results from the real elevator.

## Evidence hierarchy

1. **Primary project report:** `Full Report/final report.pdf`.
2. **Method/model source:** `Math Model/Braking_Bad_Methodology & Problem Formulation.pdf`.
3. **Project-specific problem statement:** `Problem Definition/Braking Bad_Problem Definition.pdf`.
4. **Project literature synthesis:** `Literature Review/Braking_Bad_literature_review.pdf`.
5. **Supporting references and paper summaries:** `References/References.pdf` and files under
   `Math Model/Researches/`.
6. **Non-core/administrative files:** citation guide, unrelated `ChestQuest` report, and three
   zero-byte PDFs.

## Main audit conclusions

The research has a coherent engineering direction and a useful physics-based baseline. The most
important unresolved items are the real Altivar 71 model/interface and DC-link voltage, certified
integration constraints, measured trip data, validated efficiencies, thermal/battery parameters,
and cost/payback. The repository does not contain a complete experimental dataset; the supplied
experimental-results PDF is 7.36 MiB but yielded only 267 extractable characters, so its figures
and tables require visual/OCR review before being treated as evidence.

## Recommended next phase

After approval, implement the platform as a traceable engineering-analysis system:

1. document and reference registry;
2. source/page evidence store;
3. unit-checked physics engine;
4. measurement ingestion and quality-control pipeline;
5. storage/converter simulation;
6. scenario, sensitivity, and uncertainty analysis;
7. economic analysis;
8. AI supervisory prediction/optimization layer with deterministic safety interlocks;
9. report and audit-trail generation.

No application implementation was started in this audit.
