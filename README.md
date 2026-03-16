# Ecological Sensitivity Evaluation Tool

This project implements an ArcGIS Pro workflow for county-scale ecological sensitivity evaluation. It covers data preprocessing, single-factor evaluation, weighted overlay, classification, statistics, and outputs.

## Requirements
- ArcGIS Pro 2.8+ with Spatial Analyst
- Windows 10/11
- Python environment that includes `arcpy` (ArcGIS Pro Python)

## Quick Start
1. Update paths in `sample_project.json`.
2. Run:
```bash
python run.py --config sample_project.json
```

## What It Does
- Reprojects and clips all inputs to the study area.
- Extracts terrain factors (slope, aspect, elevation classes).
- Builds factor rasters (distance, line density, vector-to-raster).
- Reclassifies each factor to 1-5 sensitivity levels.
- Calculates weights (AHP or manual) and builds a weighted sum.
- Classifies the composite result (natural breaks or equal interval).
- Outputs raster and vector results and a statistics table.
- Generates a report in Markdown and optional Word.

## Files
- `run.py`: CLI entry point.
- `eco_tool/`: Core modules.
- `sample_project.json`: Example configuration.

## Notes
- Word report requires `python-docx` to be installed in the ArcGIS Python environment.
- Excel output uses `pandas`. If unavailable, the tool will keep CSV only.
- Thematic map export requires an ArcGIS Pro `.aprx` template with a map and layout.
