# Lightning Empire COVID-19 Research Core

C++ research data management core for historical COVID-19 case investigation (Tainan Prison 2021-2022 period).

## Hard Constraints (enforced by design)

- No treatment recommendations
- No dosage advice (including any "triple dose" or unapproved regimens)
- No forging or inventing medical records
- All patient data must remain de-identified
- Evidence levels strictly respected (A/B/C/D/NotObtained)
- Outdoor temperature ≠ indoor temperature; always record separately

## Modules

| # | Module              | Purpose                          |
|---|---------------------|----------------------------------|
| 00| ResearchCore        | Central manager + safety guards  |
| 01| DrugDatabase        | Official public drug timeline only |
| 02| HistoricalRecords   | De-identified historical entries |
| 03| PatientRecords      | Placeholder for de-identified data (not yet implemented) |
| 04| DosageAudit         | Comparison only, no recommendations |
| 05| ClinicalEvidence    | Literature references            |
| 06| SafetyAudit         | Blocks unsafe operations         |
| 07| EthicsReview        | Ethics checklist tracking        |
| 08| ReportGenerator     | Summary report output            |

## Build

```bash
mkdir build && cd build
cmake ..
make
./research_cli
```

## Status

Initial skeleton with EvidenceLevel, HistoricalRecord, DrugEntry, TemperatureObservation, AuditLog, and ResearchCore.

All medical claims remain at "待核實 / NotObtained" until primary evidence is obtained through legal channels.
