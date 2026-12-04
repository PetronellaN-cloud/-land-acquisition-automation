# 🌍 Land Acquisition GIS Automation

### Project 002 | Geospatial Automation Portfolio

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![ArcGIS Pro](https://img.shields.io/badge/ArcGIS_Pro-2C7AC3?style=for-the-badge&logo=esri&logoColor=white)
![ArcPy](https://img.shields.io/badge/ArcPy-Spatial_Automation-green?style=for-the-badge)
![Version](https://img.shields.io/badge/Version-2.0-blue?style=for-the-badge)
![Status](https://img.shields.io/badge/V2-Regression_Tested-success?style=for-the-badge)

---

## 📌 Project Overview

A Python and ArcPy-based geospatial automation solution designed to streamline land acquisition mapping, spatial data validation, KMZ generation and automated management reporting within ArcGIS Pro.

This project forms part of my Geospatial Automation and Data Science Portfolio.

---

## 🎯 Business Problem

Traditional land acquisition mapping involves repetitive spreadsheet processing, spatial matching, status classification and report generation.

These manual processes can introduce challenges such as:

- Time-consuming spatial data processing
- Duplicate acquisition records
- Inconsistent status classification
- Unmatched acquisition records
- Conflicting acquisition statuses
- Repetitive map and report production

The solution automates these operations while identifying potential data quality issues.

---

## ⚙️ Key Features

- Automated Excel and CSV processing
- Dynamic field selection
- Flexible column name recognition
- Automated spatial acquisition matching
- Preservation of multiple polygon geometries
- Automated shapefile and KMZ generation
- Status-based boundary symbology
- Duplicate record detection
- Conflicting status detection
- Unmatched record reporting
- Automated Excel dashboards
- Geographic coordinate transformation

---

## 🔄 Automation Workflow

```mermaid
flowchart TD
    A[Excel or CSV Input] --> C[Input Validation]
    B[Spatial Acquisition Dataset] --> C
    C --> D[Spatial Record Matching]
    D --> E[Duplicate and Conflict Detection]
    E --> F[Status Classification]
    F --> G[Spatial Output Generation]
    F --> H[Quality Control Reporting]
    G --> I[Shapefile Output]
    G --> J[KMZ Output]
    H --> K[Excel Dashboard]
```

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Automation and business logic |
| ArcPy | Spatial data processing |
| ArcGIS Pro | GIS environment and toolbox execution |
| OpenPyXL | Excel reporting and dashboards |
| XML and KML | Geographic output generation |
| Google Earth Pro | KMZ visualisation |
| Visual Studio Code | Development and debugging |
| GitHub | Version control and documentation |

---

## 📥 Input Requirements

- Excel or CSV acquisition records
- Spatial acquisition dataset
- Compatible acquisition matching fields
- Acquisition status information
- Valid spatial reference information

---

## 📤 Expected Outputs

- Matched spatial features
- Shapefile outputs
- Status-based KMZ files
- Duplicate record reports
- Unmatched record reports
- Status conflict reports
- Excel management dashboards

---

## 🛡️ Quality Assurance and Validation

The application incorporates validation procedures designed to identify:

- Duplicate acquisition records
- Conflicting acquisition statuses
- Unmatched spatial records
- Unknown acquisition statuses
- Multiple polygon geometries associated with acquisition records

Automated validation supports quality assurance but does not replace professional review of the final outputs.

---

## 🧪 Regression Testing

| Test Scenario | Match Rate | Runtime | Result |
|---|---:|---:|---|
| Original dataset | 100% | 2.20s | Passed |
| Unmatched and unknown status | 96.30% | 2.23s | Passed |
| Duplicate and status conflict | 100% | 4.06s | Passed |

Execution times reflect the tested datasets and environment.

Results should not be interpreted as guaranteed performance across all datasets.

---

## 📈 Expected Business Benefits

- Reduced repetitive manual processing
- Improved spatial data consistency
- Enhanced quality assurance
- Improved reporting efficiency
- Reduced potential for human error
- Standardised spatial outputs
- Improved visibility of data quality issues

---

## 📂 Repository Structure

```text
land-acquisition-automation/
│
├── sample/
├── sample_outputs/
├── screenshots/
├── .gitignore
├── Land_Acquisition_Tools_V2.pyt
└── README.md
```

---

## 🚀 Getting Started

### Prerequisites

- ArcGIS Pro
- ArcPy-compatible Python environment
- OpenPyXL
- Compatible spatial and tabular datasets

### Usage

1. Download or clone the repository.
2. Open ArcGIS Pro.
3. Add Land_Acquisition_Tools_V2.pyt to the project toolboxes.
4. Open the automation tool.
5. Configure the required input datasets and parameters.
6. Execute the tool.
7. Review the generated spatial outputs and quality control reports.

Google Earth Pro can be used to inspect the generated KMZ outputs.

---

## 📋 Version History

| Version | Description |
|---|---|
| V1 | Automated spatial matching, KMZ generation and Excel reporting |
| V2 | Enhanced validation, MultiGeometry support, conflict detection and detailed dashboard metrics |
| V3 | Batch processing and consolidated project analytics |

---

## 🚧 Project Status

### Published Version: V2.0

- V2 development completed.
- Three regression test scenarios passed.
- Subsequent batch-processing enhancements are under development.
- Further testing and technical validation are required before publishing newer versions.

---

## 🔒 Data Privacy and Responsible Development

This portfolio is intended to demonstrate geospatial automation techniques using synthetic or appropriately anonymised datasets.

Confidential client information, proprietary operational datasets and unauthorised company materials must not be published.

---

## 🎓 Skills Demonstrated

- Geospatial automation
- Python programming
- ArcPy development
- Spatial data engineering
- Data validation
- Spatial ETL
- Automated reporting
- Regression testing
- Software documentation
- Version control
- AI-assisted software development

---

## 👩‍💻 Career Development

This project forms part of my professional transition from GIS Specialist to Geospatial Data Scientist.

My focus is on combining geospatial technology, Python, SQL, data engineering and artificial intelligence to develop practical, reliable and scalable automation solutions.

---

## 👤 Developer

**Petronella Ndlovu**

GIS Specialist | Aspiring Geospatial Data Scientist

[GitHub Profile](https://github.com/PetronellaN-cloud)

---

*Transforming spatial data into intelligent solutions, one project at a time.*

<img width="423" height="470" alt="image" src="https://github.com/user-attachments/assets/7d0603c4-9a2e-42d9-8b63-33b6ade2fcdb" />

