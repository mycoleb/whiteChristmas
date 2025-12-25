import pandas as pd

import cdsapi
import xarray as xr

ds = xr.open_dataset("era5_land_snow_depth_dec25_1991_2020.nc")
print(ds)
print(ds.data_vars)


c = cdsapi.Client()

years = [str(y) for y in range(1991, 2021)]  # 1991–2020

c.retrieve(
    "derived-era5-land-daily-statistics",
    {
        "variable": "snow_depth",
        "product_type": "reanalysis",
        "year": years,
        "month": "12",
        "day": "25",
        "daily_statistic": "daily_mean",   # OK for a daily snapshot-style use
        "time_zone": "utc+00:00",
        "format": "netcdf",
    },
    "era5_land_snow_depth_dec25_1991_2020.nc"
)
print(us.crs)
print(ca.crs)
print(us.total_bounds)
print(ca.total_bounds)

import xarray as xr
import numpy as np

ds = xr.open_dataset("era5_land_snow_depth_dec25_1991_2020.nc")

# Inspect variable name (often 'sd' or 'snow_depth')
print(ds.data_vars)

var = list(ds.data_vars)[0]
sd = ds[var]


# Boolean per year, then mean over time => probability
p = (sd >= threshold_m).mean(dim="time")  # result 0..1
print(p.min().item(), p.max().item())

import geopandas as gpd

us = gpd.read_file("tl_2025_us_county.shp")      # example TIGER/Line county file
ca = gpd.read_file("lcsd000b25a_e.shp")          # example StatsCan CSD file name varies

# Normalize CRS (WGS84)
us = us.to_crs(4326)
ca = ca.to_crs(4326)

regions = gpd.GeoDataFrame(
    pd.concat([us.assign(country="US"), ca.assign(country="CA")], ignore_index=True),
    crs=4326
)

# Keep as DataArray with lat/lon
p.name = "p_white_xmas"
p.to_netcdf("p_white_xmas_1991_2020.nc")
import rioxarray  # ensures .rio accessor
from rasterstats import zonal_stats
import pandas as pd
import rasterio
import numpy as np

p = xr.open_dataset("p_white_xmas_1991_2020.nc")["p_white_xmas"]

# Write temporary GeoTIFF so rasterstats can read it easily
p.rio.write_crs("EPSG:4326", inplace=True)
p.rio.to_raster("p_white_xmas_1991_2020.tif")

zs = zonal_stats(
    regions,
    "p_white_xmas_1991_2020.tif",
    stats=["mean"],
    nodata=None,
    all_touched=False
)

regions["p"] = [d["mean"] for d in zs]  # 0..1
regions["pct"] = regions["p"] * 100

print(regions["p"].describe())
print(regions["p"].isna().mean())

import matplotlib.pyplot as plt

fig = plt.figure(figsize=(16, 10))
ax = plt.axes(projection=None)  # keep simple; add cartopy later if you want

regions.plot(
    column="p",
    ax=ax,
    cmap="gray",      # black=0, white=1
    vmin=0, vmax=1,
    linewidth=0,
    legend=True,
    legend_kwds={"label": "White Christmas likelihood", "shrink": 0.6}
)

ax.set_axis_off()
ax.set_title("Likelihood of a White Christmas (Dec 25)\nERA5-Land 1991–2020 | Snow depth ≥ 1 inch", fontsize=14)
plt.tight_layout()
plt.savefig("white_christmas_probability.png", dpi=300)
plt.show()

regions.to_file("white_christmas_probability.geojson", driver="GeoJSON")
