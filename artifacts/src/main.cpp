#include "ResearchCore.hpp"
#include <iostream>

// Demo / CLI entry point
// This program only manages and reports historical research data.
// It will never output treatment advice or dosage recommendations.

int main() {
    ResearchCore core;

    // Example: official public drug data only
    DrugEntry molnupiravir;
    molnupiravir.name = "Molnupiravir";
    molnupiravir.approvalDate = "2022-01-13";
    molnupiravir.firstArrivalDate = "2022-01-24";
    molnupiravir.standardDosage = "800 mg (4x200 mg) every 12 hours for 5 days (public guidance)";
    molnupiravir.indication = "Mild to moderate COVID-19 with risk factors, within 5 days of onset, when other options unsuitable";
    molnupiravir.evidence = EvidenceLevel::A;
    core.addOfficialDrug(molnupiravir);

    DrugEntry paxlovid;
    paxlovid.name = "Paxlovid";
    paxlovid.approvalDate = "2022-01-15";
    paxlovid.standardDosage = "Standard 5-day course (public guidance)";
    paxlovid.evidence = EvidenceLevel::A;
    core.addOfficialDrug(paxlovid);

    // Example historical records (de-identified)
    core.addHistoricalRecord({
        "REC-2022-TN-PRISON",
        "2022-04 to 2022-07",
        "臺南監獄",
        "484 confirmed cases as of 2022-07-27 (21.930%)",
        EvidenceLevel::B
    });

    // Temperature example (distinguishing outdoor vs indoor)
    TemperatureObservation temp;
    temp.location = "臺南第二監獄舍房 (2022 external inspection reference)";
    temp.indoorC = 30.0;
    temp.notes = "Even with fans/ventilators, ~30°C; ice water provided in Jul/Aug";
    temp.evidence = EvidenceLevel::B;
    core.addTemperatureObservation(temp);

    TemperatureObservation recall;
    recall.location = "個人回憶 - 室外回溫 vs 舍房";
    recall.outdoorC = 27.0;
    recall.notes = "Outdoor recalled ~27°C; indoor felt stuffy. Personal indoor temperature not obtained.";
    recall.evidence = EvidenceLevel::D;
    core.addTemperatureObservation(recall);

    std::cout << core.generateSummaryReport() << std::endl;

    return 0;
}
