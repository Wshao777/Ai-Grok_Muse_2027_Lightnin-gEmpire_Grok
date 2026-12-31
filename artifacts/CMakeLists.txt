cmake_minimum_required(VERSION 3.16)
project(LightningEmpireCOVID19ResearchCore VERSION 1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_CXX_EXTENSIONS OFF)

add_compile_options(-Wall -Wextra -Wpedantic)

# Core library
add_library(research_core
    src/EvidenceLevel.cpp
    src/HistoricalRecord.cpp
    src/DrugEntry.cpp
    src/TemperatureObservation.cpp
    src/AuditLog.cpp
    src/ResearchCore.cpp
)

target_include_directories(research_core PUBLIC include)

# Optional executable for demo / report generation
add_executable(research_cli src/main.cpp)
target_link_libraries(research_cli PRIVATE research_core)

# Install rules (optional)
install(TARGETS research_core research_cli
    LIBRARY DESTINATION lib
    ARCHIVE DESTINATION lib
    RUNTIME DESTINATION bin
)
install(DIRECTORY include/ DESTINATION include)
