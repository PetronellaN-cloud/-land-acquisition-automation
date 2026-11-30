# -land-acquisition-automation
Python and ArcPy-based geospatial automation tool for land acquisition matching, spatial data validation, KMZ generation, status conflict detection and automated Excel reporting.
# Land Acquisition Automation — V2

## Project Overview

A geospatial automation solution developed using Python and ArcPy to streamline land acquisition mapping, spatial data validation and automated reporting within ArcGIS Pro.

## Problem Statement

Manual land acquisition mapping involves repetitive spreadsheet processing, spatial matching, status classification and report generation. This project automates these operations while identifying data quality issues.

## Key Features

- Automated Excel and CSV processing
- Dynamic field selection
- Flexible column name recognition
- Spatial acquisition matching
- Preservation of multiple polygon geometries
- Automated shapefile and KMZ generation
- Status-based boundary symbology
- Duplicate record detection
- Conflicting status detection
- Unmatched record reporting
- Automated Excel dashboards
- Geographic coordinate transformation

## Technologies Used

- Python
- ArcPy
- ArcGIS Pro
- OpenPyXL
- XML and KML
- Google Earth Pro
- Visual Studio Code

## Regression Testing

| Test scenario | Match rate | Runtime | Result |
|---|---:|---:|---|
| Original dataset | 100% | 2.20s | Passed |
| Unmatched and unknown status | 96.30% | 2.23s | Passed |
| Duplicate and status conflict | 100% | 4.06s | Passed |

Execution times reflect the tested datasets and environment.

## Version History

- V1: Automated spatial matching, KMZ generation and Excel reporting.
- V2: Enhanced data validation, MultiGeometry support, conflict detection and detailed dashboard metrics.
- V3: Planned batch processing and consolidated project analytics.

## Data Privacy

Only synthetic or anonymised datasets are intended for demonstration. Confidential operational data is excluded.

## Project Status

V2 development completed and three regression test scenarios passed. V3 is planned.

## Career Development

This project forms part of my professional transition from GIS Specialist to Geospatial Data Scientist, with a focus on spatial automation, data engineering and geospatial analytics.
