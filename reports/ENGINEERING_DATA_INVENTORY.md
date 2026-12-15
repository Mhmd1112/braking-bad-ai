# Engineering Data Inventory

## Verified or explicitly stated in the sources

| Category | Data | Status / source |
|---|---|---|
| Elevator | 10 m model trip; 0.8 m/s; 2:1 roping | Case-study input; Full Report, PDF pp. 21-22 |
| Rated payload | 630 kg | Case-study input; Full Report, PDF p. 21 |
| Empty car | 900 kg | Case-study input; Full Report, PDF p. 22 |
| Counterweight | 1,183.5 kg from 0.45 balance factor | Calculated case-study input; Full Report, PDF p. 22 |
| Machine | Alberto Sassi G-180 T3, gearless, 20 poles, 3.5 kW, 130 N·m selected point | Reported input; Full Report, PDF p. 21 |
| Drive | Altivar 71 | Named, exact model unresolved; Full Report, PDF pp. 21, 36 |
| Motion | 2.5 s accel, 8 m cruise, 2.5 s decel; 0.32 m/s² | Analytical profile; Full Report, PDF p. 22 |
| Efficiency | Shaft 0.85; motor/drive regeneration 0.90; aggregate 0.765 | Assumed; Full Report, PDF p. 22 |
| Traffic | 0, 25, 45, 75, 100% load x both directions, equal weights | Synthetic assumption; Full Report, PDF p. 22 |
| Recovery | 2.002 Wh gross, 1.826 Wh stored, 1.665 Wh returned | Analytical result; Full Report, PDF pp. 21, 23-24 |
| Annual scenario | 500 trips/day, 365 days/year; 303.9 kWh/year returned | Scenario result; Full Report, PDF pp. 21, 24 |
| Peak power | Approximately 2.6 kW regenerative DC-link peak | Case-study result; Full Report, PDF pp. 23-24 |
| Storage | 13S NMC, 80 Ah, 48 V bus; 48 V/165 F supercapacitor | Proposed model configuration; Full Report, PDF p. 36 |
| EMS | 60 s low-pass split; 40-46 V reserve ramp | Proposed baseline control; Full Report, PDF pp. 27, 36 |
| Protection | DC-link, current, temperature, SOC, sensor/communications validity; OEM resistor fallback | Design requirement; Full Report, PDF p. 35 |
| Standards | ISO 25745-1/-2; IEC 61800-5-1/-5-2; ISO 8100-1:2026; IEC 62619:2022 | Reference list/design boundary; Full Report, PDF pp. 35, 41-44 |

## Claimed model/simulation outputs requiring reproducibility

- Battery ESC validation metrics: RMSE values and cross-temperature charge acceptance.
- Supercapacitor series-RC versus three-branch response.
- HESS stress scenarios: 10 kW/6 kW and 12 kW pulses, current reduction, 48 V clamp.
- Grid saving sensitivity to storage round-trip and motor/drive efficiency.
[Full Report/final report.pdf, PDF pp. 27-35]

The report contains the outputs but the repository does not contain the simulation source code,
input files, or a machine-readable result dataset. Reproducibility is therefore incomplete.

## Not found or not verified

- Exact Altivar 71 part number, firmware, rated DC bus, braking-unit configuration, and terminal
  wiring.
- Motor nameplate voltage/current, rated speed, torque-speed curve, stator resistance,
  inductances, PM flux linkage, inverter switching frequency, and encoder data.
- Actual sheave diameter/gear/traction details as installed; the case study mentions 120 mm and
  254.6 rpm but field confirmation is absent.
- Measured trip speed, acceleration, deceleration, DC-link voltage/current, AC input power,
  regenerative pulses, temperature, SOC, and storage-port power.
- Converter inductance, semiconductor ratings, switching/control implementation, current limits,
  thermal design, EMC/protection, and isolation requirements.
- Battery cell make/model, BMS limits, usable SOC window, thermal parameters, ageing model,
  charge/discharge C-rates, and pack construction.
- Supercapacitor ESR, voltage limits, balancing, temperature range, lifetime, and safety data.
- Braking-resistor rating and certified fallback response.
- Installation cost, maintenance cost, tariff, demand charges, and payback calculation.
