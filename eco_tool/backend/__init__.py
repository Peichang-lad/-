from __future__ import annotations

from typing import Type

from .base import GISBackend


def get_backend() -> Type[GISBackend]:
    try:
        import arcpy  # noqa: F401
    except Exception as exc:  # pragma: no cover
        raise RuntimeError(
            "ArcPy is required for geoprocessing. Run this tool inside ArcGIS Pro Python."
        ) from exc
    from .arcpy_backend import ArcPyBackend

    return ArcPyBackend
