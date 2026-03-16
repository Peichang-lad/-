from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from .utils import ConfigError


@dataclass
class FactorConfig:
    name: str
    source: str
    kind: str
    weight: Optional[float] = None
    field: Optional[str] = None
    reclass_ranges: List[List[float]] = field(default_factory=list)
    reclass_categories: Dict[str, int] = field(default_factory=dict)
    output: Optional[str] = None

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "FactorConfig":
        return FactorConfig(
            name=data["name"],
            source=data["source"],
            kind=data["kind"],
            weight=data.get("weight"),
            field=data.get("field"),
            reclass_ranges=data.get("reclass_ranges", []),
            reclass_categories=data.get("reclass_categories", {}),
            output=data.get("output"),
        )


@dataclass
class ProjectConfig:
    project_name: str
    workspace: str
    study_area: str
    target_spatial_reference: str
    inputs: Dict[str, str]
    factors: List[FactorConfig]
    classification_method: str = "natural_breaks"
    output_formats: List[str] = field(default_factory=lambda: ["tif", "shp", "gdb"])
    ahp_matrix: Optional[List[List[float]]] = None
    scheme_name: Optional[str] = None
    report: Dict[str, Any] = field(default_factory=dict)

    @staticmethod
    def from_dict(data: Dict[str, Any]) -> "ProjectConfig":
        factors = [FactorConfig.from_dict(f) for f in data.get("factors", [])]
        return ProjectConfig(
            project_name=data["project_name"],
            workspace=data["workspace"],
            study_area=data["study_area"],
            target_spatial_reference=data["target_spatial_reference"],
            inputs=data.get("inputs", {}),
            factors=factors,
            classification_method=data.get("classification_method", "natural_breaks"),
            output_formats=data.get("output_formats", ["tif", "shp", "gdb"]),
            ahp_matrix=data.get("ahp_matrix"),
            scheme_name=data.get("scheme_name"),
            report=data.get("report", {}),
        )

    def validate(self) -> None:
        if not self.factors:
            raise ConfigError("At least one factor must be configured.")
        if self.classification_method not in {"natural_breaks", "equal_interval"}:
            raise ConfigError("classification_method must be natural_breaks or equal_interval.")
        if self.ahp_matrix:
            n = len(self.ahp_matrix)
            if n != len(self.factors):
                raise ConfigError("ahp_matrix size must match number of factors.")
            for row in self.ahp_matrix:
                if len(row) != n:
                    raise ConfigError("ahp_matrix must be a square matrix.")
