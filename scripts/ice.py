"""Turn the never-sunlit cells of the 2 m grid into polygons (web/data/ice.geojson).

Run after compute.py, which saves work/sun_grid.npy.
"""
import geopandas as gpd
import numpy as np
import shapely
from rasterio import features
from rasterio.transform import from_origin

from compute import study_box, write_geojson
from config import CRS_METRIC, GRID_M, OUT, WORK


def main():
    grid = np.load(WORK / "sun_grid.npy")
    minx, _, _, maxy = study_box().bounds
    transform = from_origin(minx, maxy, GRID_M, GRID_M)
    ice = (grid == 0).astype("uint8")
    geoms = [shapely.geometry.shape(g) for g, v in
             features.shapes(ice, mask=ice.astype(bool), transform=transform, connectivity=4) if v == 1]
    gdf = gpd.GeoDataFrame(geometry=geoms, crs=CRS_METRIC)
    gdf = gdf[gdf.geometry.area >= 8.0]  # drop specks smaller than two cells
    # round off the 2 m staircase for display (straighten, then soften corners)
    gdf["geometry"] = gdf.geometry.simplify(1.5).buffer(0.8).buffer(-0.8).simplify(0.3)
    gdf = gdf[~gdf.geometry.is_empty]
    write_geojson(gdf, OUT / "ice.geojson", [], precision=6)
    print(len(gdf), "ice polygons,", round(gdf.geometry.area.sum()), "m2")


if __name__ == "__main__":
    main()
