from __future__ import annotations

import os
from datetime import datetime
from typing import Dict, List

from .config import ProjectConfig


def generate_report_md(
    path: str,
    config: ProjectConfig,
    weights: Dict[str, float],
    breaks: List[float],
    outputs: Dict[str, str],
) -> None:
    lines = []
    lines.append(f"# Ecological Sensitivity Report")
    lines.append("")
    lines.append(f"Project: {config.project_name}")
    lines.append(f"Generated: {datetime.now().isoformat(timespec='seconds')}")
    lines.append("")
    lines.append("## Inputs")
    lines.append(f"- Study area: {config.study_area}")
    lines.append(f"- Target spatial reference: {config.target_spatial_reference}")
    for key, path_val in config.inputs.items():
        lines.append(f"- {key}: {path_val}")
    lines.append("")
    lines.append("## Factors and Weights")
    for factor in config.factors:
        w = weights.get(factor.name, 0.0)
        lines.append(f"- {factor.name}: {w:.4f}")
    lines.append("")
    lines.append("## Classification")
    lines.append(f"- Method: {config.classification_method}")
    lines.append(f"- Breaks: {', '.join(f'{b:.4f}' for b in breaks)}")
    lines.append("")
    lines.append("## Outputs")
    for key, path_val in outputs.items():
        lines.append(f"- {key}: {path_val}")

    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


def try_generate_report_docx(md_path: str, docx_path: str, logger) -> bool:
    try:
        from docx import Document
    except Exception:  # pragma: no cover
        logger.warning("python-docx not available; Word report skipped.")
        return False

    doc = Document()
    with open(md_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("# "):
                doc.add_heading(line[2:], level=1)
            elif line.startswith("## "):
                doc.add_heading(line[3:], level=2)
            elif line.startswith("- "):
                doc.add_paragraph(line[2:], style="List Bullet")
            else:
                doc.add_paragraph(line)
    doc.save(docx_path)
    return True
