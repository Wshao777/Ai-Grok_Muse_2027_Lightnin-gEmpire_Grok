#pragma once

#include "EvidenceLevel.hpp"
#include <string>
#include <optional>

struct DrugEntry {
    std::string name;                   // e.g. "Molnupiravir"
    std::string approvalDate;           // e.g. "2022-01-13"
    std::string firstArrivalDate;       // optional
    std::string standardDosage;         // public guidance only, e.g. "800 mg q12h x 5 days"
    std::string indication;             // official indication summary
    EvidenceLevel evidence = EvidenceLevel::A; // for public official data
    std::optional<std::string> source;

    // Explicitly no personal dosage or prescription fields
    DrugEntry() = default;
};
