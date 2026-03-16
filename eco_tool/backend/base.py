from __future__ import annotations

from typing import Dict, List


class GISBackend:
    def __init__(self, workspace: str, target_sr: str, study_area: str):
        self.workspace = workspace
        self.target_sr = target_sr
        self.study_area = study_area

    def setup(self) -> None:
        raise NotImplementedError

    def reproject(self, in_path: str, out_path: str) -> str:
        raise NotImplementedError

    def clip(self, in_path: str, out_path: str) -> str:
        raise NotImplementedError

    def slope(self, dem_path: str, out_path: str) -> str:
        raise NotImplementedError

    def aspect(self, dem_path: str, out_path: str) -> str:
        raise NotImplementedError

    def elevation_classes(self, dem_path: str, out_path: str, ranges: List[List[float]]) -> str:
        raise NotImplementedError

    def euclidean_distance(self, in_path: str, out_path: str) -> str:
        raise NotImplementedError

    def line_density(self, in_path: str, out_path: str) -> str:
        raise NotImplementedError

    def vector_to_raster(self, in_path: str, out_path: str, field: str) -> str:
        raise NotImplementedError

    def reclassify_ranges(self, in_path: str, out_path: str, ranges: List[List[float]]) -> str:
        raise NotImplementedError

    def reclassify_categories(self, in_path: str, out_path: str, mapping: Dict[str, int]) -> str:
        raise NotImplementedError

    def weighted_sum(self, raster_weights: Dict[str, float], out_path: str) -> str:
        raise NotImplementedError

    def classify(self, in_path: str, out_path: str, breaks: List[float]) -> str:
        raise NotImplementedError

    def raster_to_polygon(self, in_path: str, out_path: str) -> str:
        raise NotImplementedError

    def export_raster(self, in_path: str, out_path: str) -> str:
        raise NotImplementedError

    def stats_by_class(self, in_path: str, out_path: str, classes: List[int]) -> str:
        raise NotImplementedError

    def export_table_to_excel(self, in_path: str, out_path: str) -> str:
        raise NotImplementedError

    def sample_values(self, in_path: str, max_samples: int = 50000) -> List[float]:
        raise NotImplementedError
