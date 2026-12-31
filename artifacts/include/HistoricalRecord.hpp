#pragma once

#include "EvidenceLevel.hpp"
#include <string>
#include <chrono>
#include <optional>

struct HistoricalRecord {
    std::string id;                     // Internal unique id (not patient id)
    std::string period;                 // e.g. "2021" or "2022-04"
    std::string facility;               // e.g. "臺南監獄"
    std::string description;
    EvidenceLevel evidence = EvidenceLevel::NotObtained;
    std::optional<std::string> sourceUrl;
    std::chrono::system_clock::time_point recordedAt;

    // Safety: never store identifiable patient info here
    HistoricalRecord() = default;
    HistoricalRecord(std::string i, std::string p, std::string f, std::string d, EvidenceLevel e)
        : id(std::move(i)), period(std::move(p)), facility(std::move(f)),
          description(std::move(d)), evidence(e),
          recordedAt(std::chrono::system_clock::now()) {}
};
