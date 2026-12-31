#pragma once

#include <string>
#include <vector>
#include <chrono>

struct AuditEntry {
    std::chrono::system_clock::time_point timestamp;
    std::string action;                 // e.g. "ADD_RECORD", "UPDATE_EVIDENCE"
    std::string details;
    std::string actor;                  // e.g. "system" or user id
};

class AuditLog {
public:
    void record(const std::string& action, const std::string& details, const std::string& actor = "system");
    const std::vector<AuditEntry>& entries() const { return entries_; }
    std::string exportText() const;

private:
    std::vector<AuditEntry> entries_;
};
