from __future__ import annotations

from typing import Optional


def export_thematic_map(
    aprx_path: str,
    map_name: str,
    layer_path: str,
    out_jpg: Optional[str] = None,
    out_pdf: Optional[str] = None,
) -> None:
    import arcpy

    aprx = arcpy.mp.ArcGISProject(aprx_path)
    maps = aprx.listMaps(map_name)
    if not maps:
        raise ValueError(f"Map not found in APRX: {map_name}")
    m = maps[0]
    m.addDataFromPath(layer_path)

    layouts = aprx.listLayouts()
    if not layouts:
        raise ValueError("No layouts found in the APRX template.")
    layout = layouts[0]

    if out_jpg:
        layout.exportToJPEG(out_jpg, resolution=300)
    if out_pdf:
        layout.exportToPDF(out_pdf, resolution=300)
