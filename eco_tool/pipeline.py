from __future__ import annotations

import os
from typing import Dict, List, Optional

from .ahp import compute_ahp_weights
from .backend import get_backend
from .classify import equal_interval_breaks, jenks_breaks
from .config import ProjectConfig
from .report import generate_report_md, try_generate_report_docx
from .map_export import export_thematic_map
from .utils import ensure_dir, setup_logger, write_json


def run_project(config: ProjectConfig, log_dir: Optional[str] = None) -> Dict[str, str]:
    config.validate()

    logger = setup_logger(log_dir or os.path.join(config.workspace, "logs"))
    logger.info("Starting project: %s", config.project_name)

    Backend = get_backend()
    backend = Backend(config.workspace, config.target_spatial_reference, config.study_area)
    backend.setup()

    pre_dir = ensure_dir(os.path.join(config.workspace, "preprocessed"))
    factor_dir = ensure_dir(os.path.join(config.workspace, "factors"))
    output_dir = ensure_dir(os.path.join(config.workspace, "outputs"))
    report_dir = ensure_dir(os.path.join(config.workspace, "reports"))
    scheme_dir = ensure_dir(os.path.join(config.workspace, "schemes"))

    if config.scheme_name:
        scheme_path = os.path.join(scheme_dir, f"{config.scheme_name}.json")
        write_json(scheme_path, _config_to_dict(config))
        logger.info("Scheme saved: %s", scheme_path)

    logger.info("Preprocessing inputs...")
    preprocessed: Dict[str, str] = {}
    for key, path in config.inputs.items():
        reproj_path = _derive_out_path(os.path.join(pre_dir, f"{key}_proj"), path)
        clip_path = _derive_out_path(os.path.join(pre_dir, f"{key}_clip"), path)
        backend.reproject(path, reproj_path)
        backend.clip(reproj_path, clip_path)
        preprocessed[key] = clip_path

    logger.info("Generating factor rasters...")
    factor_rasters: Dict[str, str] = {}
    for factor in config.factors:
        base_out = os.path.join(factor_dir, f"{factor.name}_base.tif")
        source_path = preprocessed.get(factor.source, factor.source)

        if factor.kind == "slope":
            backend.slope(source_path, base_out)
        elif factor.kind == "aspect":
            backend.aspect(source_path, base_out)
        elif factor.kind == "elevation":
            backend.elevation_classes(source_path, base_out, factor.reclass_ranges)
        elif factor.kind == "distance":
            backend.euclidean_distance(source_path, base_out)
        elif factor.kind == "line_density":
            backend.line_density(source_path, base_out)
        elif factor.kind == "vector_to_raster":
            if not factor.field:
                raise ValueError(f"Factor {factor.name} requires field for vector_to_raster.")
            backend.vector_to_raster(source_path, base_out, factor.field)
        elif factor.kind == "raster":
            base_out = source_path
        else:
            raise ValueError(f"Unsupported factor kind: {factor.kind}")

        reclass_out = os.path.join(factor_dir, f"{factor.name}_class.tif")
        if factor.reclass_ranges:
            backend.reclassify_ranges(base_out, reclass_out, factor.reclass_ranges)
        elif factor.reclass_categories:
            backend.reclassify_categories(base_out, reclass_out, factor.reclass_categories)
        else:
            reclass_out = base_out

        factor_rasters[factor.name] = reclass_out

    weights = _resolve_weights(config, logger)
    raster_weights = {factor_rasters[name]: weights[name] for name in weights}

    logger.info("Computing weighted sum...")
    composite_raw = os.path.join(output_dir, "composite_raw")
    backend.weighted_sum(raster_weights, composite_raw)

    logger.info("Classifying composite raster...")
    values = backend.sample_values(composite_raw)
    if config.classification_method == "natural_breaks":
        breaks = jenks_breaks(values, classes=5)
    else:
        breaks = equal_interval_breaks(values, classes=5)
    composite_class = os.path.join(output_dir, "composite_class")
    backend.classify(composite_raw, composite_class, breaks)

    logger.info("Generating statistics...")
    stats_csv = os.path.join(output_dir, "class_stats.csv")
    backend.stats_by_class(composite_class, stats_csv, classes=[1, 2, 3, 4, 5])

    stats_xlsx = ""
    if config.report.get("export_excel", True):
        try:
            stats_xlsx = os.path.join(output_dir, "class_stats.xlsx")
            backend.export_table_to_excel(stats_csv, stats_xlsx)
        except Exception as exc:  # pragma: no cover
            logger.warning("Excel export skipped: %s", exc)

    outputs: Dict[str, str] = {
        "composite_raw": composite_raw,
        "composite_class": composite_class,
        "stats_csv": stats_csv,
    }
    if stats_xlsx:
        outputs["stats_xlsx"] = stats_xlsx

    logger.info("Exporting outputs...")
    if "tif" in config.output_formats:
        outputs["composite_tif"] = backend.export_raster(
            composite_class, os.path.join(output_dir, "composite_class.tif")
        )
    if "shp" in config.output_formats:
        outputs["composite_shp"] = backend.raster_to_polygon(
            composite_class, os.path.join(output_dir, "composite_class.shp")
        )

    map_aprx = config.report.get("map_template_aprx")
    map_name = config.report.get("map_name")
    if map_aprx and map_name:
        jpg_path = os.path.join(output_dir, "thematic_map.jpg")
        pdf_path = os.path.join(output_dir, "thematic_map.pdf")
        try:
            export_thematic_map(map_aprx, map_name, composite_class, jpg_path, pdf_path)
            outputs["thematic_map_jpg"] = jpg_path
            outputs["thematic_map_pdf"] = pdf_path
        except Exception as exc:  # pragma: no cover
            logger.warning("Map export skipped: %s", exc)

    logger.info("Generating report...")
    report_md = os.path.join(report_dir, "report.md")
    generate_report_md(report_md, config, weights, breaks, outputs)
    outputs["report_md"] = report_md

    if config.report.get("export_word", False):
        report_docx = os.path.join(report_dir, "report.docx")
        if try_generate_report_docx(report_md, report_docx, logger):
            outputs["report_docx"] = report_docx

    logger.info("Project completed.")
    return outputs


def _resolve_weights(config: ProjectConfig, logger) -> Dict[str, float]:
    if config.ahp_matrix:
        weights, cr = compute_ahp_weights(config.ahp_matrix)
        if cr > 0.1:
            logger.warning("AHP consistency ratio is high (CR=%.3f).", cr)
        return {factor.name: weights[i] for i, factor in enumerate(config.factors)}

    weights = {}
    total = 0.0
    for factor in config.factors:
        if factor.weight is None:
            raise ValueError(f"Factor {factor.name} requires a weight or ahp_matrix.")
        weights[factor.name] = float(factor.weight)
        total += float(factor.weight)

    if total == 0:
        raise ValueError("Sum of weights must be > 0.")
    return {k: v / total for k, v in weights.items()}


def _config_to_dict(config: ProjectConfig) -> Dict[str, object]:
    return {
        "project_name": config.project_name,
        "workspace": config.workspace,
        "study_area": config.study_area,
        "target_spatial_reference": config.target_spatial_reference,
        "inputs": config.inputs,
        "classification_method": config.classification_method,
        "output_formats": config.output_formats,
        "ahp_matrix": config.ahp_matrix,
        "scheme_name": config.scheme_name,
        "report": config.report,
        "factors": [
            {
                "name": f.name,
                "source": f.source,
                "kind": f.kind,
                "weight": f.weight,
                "field": f.field,
                "reclass_ranges": f.reclass_ranges,
                "reclass_categories": f.reclass_categories,
                "output": f.output,
            }
            for f in config.factors
        ],
    }


def _derive_out_path(base: str, src: str) -> str:
    ext = os.path.splitext(src)[1].lower()
    if ext in {".tif", ".tiff", ".img"}:
        return base + ".tif"
    if ext in {".shp"}:
        return base + ".shp"
    return base
