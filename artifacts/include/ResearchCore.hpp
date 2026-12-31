#pragma once

#include "EvidenceLevel.hpp"
#include "HistoricalRecord.hpp"
#include "DrugEntry.hpp"
#include "TemperatureObservation.hpp"
#include "AuditLog.hpp"
#include <vector>
#include <string>
#include <stdexcept>

// ResearchCore: manages historical research data only.
// HARD CONSTRAINTS (enforced at design and runtime):
// - Never generates treatment recommendations
// - Never suggests dosage increases (e.g. triple dose)
// - Never creates or forges medical records
// - All patient-related data must be de-identified
// - Evidence level must be respected; NotObtained cannot be filled with specific claims

class ResearchCore {
public:
    ResearchCore();

    // Historical public drug data only
    void addOfficialDrug(const DrugEntry& drug);
    const std::vector<DrugEntry>& drugs() const { return drugs_; }

    // Historical records (de-identified)
    void addHistoricalRecord(const HistoricalRecord& rec);
    const std::vector<HistoricalRecord>& records() const { return records_; }

    // Temperature observations
    void addTemperatureObservation(const TemperatureObservation& obs);
    const std::vector<TemperatureObservation>& temperatures() const { return temperatures_; }

    // Audit
    AuditLog& audit() { return audit_; }
    const AuditLog& audit() const { return audit_; }

    // Safety guards
    void assertNoTreatmentAdvice() const; // called internally; throws if violated

    std::string generateSummaryReport() const;

private:
    std::vector<DrugEntry> drugs_;
    std::vector<HistoricalRecord> records_;
    std::vector<TemperatureObservation> temperatures_;
    AuditLog audit_;

    void validateEvidence(const EvidenceLevel level, const std::string& context) const;
};
