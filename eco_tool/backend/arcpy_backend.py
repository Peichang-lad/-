from __future__ import annotations

from typing import Dict, List

from .base import GISBackend


class ArcPyBackend(GISBackend):
    def __init__(self, workspace: str, target_sr: str, study_area: str):
        super().__init__(workspace, target_sr, study_area)
        import arcpy

        self.arcpy = arcpy
        self.sa = arcpy.sa
        self.target_sr = self._resolve_spatial_reference(target_sr)

    def _resolve_spatial_reference(self, sr: str):
        arcpy = self.arcpy
        if isinstance(sr, str):
            if sr.isdigit():
                return arcpy.SpatialReference(int(sr))
            if arcpy.Exists(sr):
                return arcpy.SpatialReference(sr)
            return arcpy.SpatialReference(sr)
        return sr

    def setup(self) -> None:
        arcpy = self.arcpy
        arcpy.env.workspace = self.workspace
        arcpy.env.overwriteOutput = True
        if arcpy.CheckExtension("Spatial") == "Available":
            arcpy.CheckOutExtension("Spatial")
        else:
            raise RuntimeError("ArcGIS Spatial Analyst extension is required.")

    def _is_raster(self, path: str) -> bool:
        desc = self.arcpy.Describe(path)
        return desc.dataType in {"RasterDataset", "RasterLayer"}

    def reproject(self, in_path: str, out_path: str) -> str:
        arcpy = self.arcpy
        if self._is_raster(in_path):
            arcpy.management.ProjectRaster(in_path, out_path, self.target_sr)
        else:
            arcpy.management.Project(in_path, out_path, self.target_sr)
        return out_path

    def clip(self, in_path: str, out_path: str) -> str:
        arcpy = self.arcpy
        if self._is_raster(in_path):
            out = self.sa.ExtractByMask(in_path, self.study_area)
            out.save(out_path)
        else:
            arcpy.analysis.Clip(in_path, self.study_area, out_path)
        return out_path

    def slope(self, dem_path: str, out_path: str) -> str:
        out = self.sa.Slope(dem_path, "DEGREE")
        out.save(out_path)
        return out_path

    def aspect(self, dem_path: str, out_path: str) -> str:
        out = self.sa.Aspect(dem_path)
        out.save(out_path)
        return out_path

    def elevation_classes(self, dem_path: str, out_path: str, ranges: List[List[float]]) -> str:
        return self.reclassify_ranges(dem_path, out_path, ranges)

    def euclidean_distance(self, in_path: str, out_path: str) -> str:
        out = self.sa.EucDistance(in_path)
        out.save(out_path)
        return out_path

    def line_density(self, in_path: str, out_path: str) -> str:
        out = self.sa.LineDensity(in_path)
        out.save(out_path)
        return out_path

    def vector_to_raster(self, in_path: str, out_path: str, field: str) -> str:
        self.arcpy.conversion.FeatureToRaster(in_path, field, out_path)
        return out_path

    def reclassify_ranges(self, in_path: str, out_path: str, ranges: List[List[float]]) -> str:
        remap = self.sa.RemapRange(ranges)
        out = self.sa.Reclassify(in_path, "Value", remap)
        out.save(out_path)
        return out_path

    def reclassify_categories(self, in_path: str, out_path: str, mapping: Dict[str, int]) -> str:
        remap_values = []
        for k, v in mapping.items():
            try:
                key_val = float(k)
                if key_val.is_integer():
                    key_val = int(key_val)
            except Exception:
                key_val = k
            remap_values.append([key_val, v])
        remap = self.sa.RemapValue(remap_values)
        out = self.sa.Reclassify(in_path, "Value", remap)
        out.save(out_path)
        return out_path

    def weighted_sum(self, raster_weights: Dict[str, float], out_path: str) -> str:
        weighted = None
        for raster_path, weight in raster_weights.items():
            r = self.sa.Raster(raster_path)
            weighted = r * weight if weighted is None else weighted + (r * weight)
        if weighted is None:
            raise RuntimeError("No rasters provided for weighted sum.")
        weighted.save(out_path)
        return out_path

    def classify(self, in_path: str, out_path: str, breaks: List[float]) -> str:
        arcpy = self.arcpy
        min_val = float(arcpy.management.GetRasterProperties(in_path, "MINIMUM").getOutput(0))
        ranges = []
        lower = min_val
        for i, b in enumerate(breaks, start=1):
            ranges.append([lower, b, i])
            lower = b
        remap = self.sa.RemapRange(ranges)
        out = self.sa.Reclassify(in_path, "Value", remap)
        out.save(out_path)
        return out_path

    def raster_to_polygon(self, in_path: str, out_path: str) -> str:
        self.arcpy.conversion.RasterToPolygon(in_path, out_path, "NO_SIMPLIFY")
        return out_path

    def export_raster(self, in_path: str, out_path: str) -> str:
        self.arcpy.management.CopyRaster(in_path, out_path)
        return out_path

    def stats_by_class(self, in_path: str, out_path: str, classes: List[int]) -> str:
        arcpy = self.arcpy
        import numpy as np

        raster = arcpy.Raster(in_path)
        arr = arcpy.RasterToNumPyArray(raster, nodata_to_value=-9999)
        cell_area = float(raster.meanCellWidth) * float(raster.meanCellHeight)

        rows = []
        total_count = 0
        for cls in classes:
            count = int((arr == cls).sum())
            area = count * cell_area
            rows.append((cls, count, area))
            total_count += count

        with open(out_path, "w", encoding="utf-8") as f:
            f.write("class,count,area,percent\n")
            for cls, count, area in rows:
                percent = (count / total_count * 100.0) if total_count else 0.0
                f.write(f"{cls},{count},{area},{percent:.2f}\n")
        return out_path

    def export_table_to_excel(self, in_path: str, out_path: str) -> str:
        try:
            import pandas as pd
        except Exception as exc:  # pragma: no cover
            raise RuntimeError("pandas is required to export Excel.") from exc

        df = pd.read_csv(in_path)
        df.to_excel(out_path, index=False)
        return out_path

    def sample_values(self, in_path: str, max_samples: int = 50000) -> List[float]:
        arcpy = self.arcpy
        import numpy as np

        raster = arcpy.Raster(in_path)
        arr = arcpy.RasterToNumPyArray(raster, nodata_to_value=-9999).astype(float)
        arr = arr[arr != -9999]
        if arr.size == 0:
            return []
        if arr.size > max_samples:
            idx = np.random.choice(arr.size, size=max_samples, replace=False)
            return arr.ravel()[idx].tolist()
        return arr.ravel().tolist()
