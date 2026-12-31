#pragma once

#include "EvidenceLevel.hpp"
#include <string>
#include <optional>

struct TemperatureObservation {
    std::string location;               // "室外氣象站" or "舍房" or "隔離空間"
    std::optional<double> outdoorC;     // e.g. 27.0
    std::optional<double> indoorC;      // actual measured or reported
    std::string period;                 // date or range
    std::string notes;                  // ventilation status, etc.
    EvidenceLevel evidence = EvidenceLevel::NotObtained;

    TemperatureObservation() = default;
};
