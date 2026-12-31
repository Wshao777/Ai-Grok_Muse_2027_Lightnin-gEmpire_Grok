#pragma once

#include <string>

enum class EvidenceLevel {
    A,          // Original prescription, medicine bag, dispensing record
    B,          // Formal medical record from hospital
    C,          // Nursing notes, CCTV (legally obtained)
    D,          // Subject self-report / recollection
    NotObtained // Must not fill drug name or dosage
};

std::string toString(EvidenceLevel level);
EvidenceLevel fromString(const std::string& s);
