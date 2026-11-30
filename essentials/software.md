# Software

Example code in this repository relies heavily on the following open source libraries. This page contains a few useful notes and links, but if you're new to these libraries, spend some time reviewing each project's documentation (links in table below).

| Software | Summary | Citation |
| - | - | - |
| [GDAL](https://gdal.org) | Foundational C++ library for geospatial operations and format conversions | [@cite_gdal] |
| [PROJ](https://proj.org) | Foundational C++ library for CRS handling and reprojection | [@cite_proj] |
| [GeoPandas](https://geopandas.org) | Python library to work with geospatial vector data | [@cite_geopandas] |
| [RioXarray](https://vylor.github.io/rioxarray/) | Python library for geospatial raster data | [@cite_rioxarray] |

In general it's easiest to install these libraries using [conda-forge](https://conda-forge.org) package distributions. You can recreate the software environment that we use to run all the examples in this online book with [Pixi](https://pixi.sh/latest/installation/):
```
git clone https://github.com/uw-cryo/3D_CRS_Transformation_Resources
cd 3D_CRS_Transformation_Resources
pixi shell
gdal --version
```
```
GDAL 3.13.3 "Iowa City", released 2026/08/13
```

The GDAL examples use the `gdal` command-line interface (e.g. `gdal raster info`, `gdal raster reproject`), which needs GDAL 3.11 or later; passing a PROJ pipeline to `gdal raster reproject` needs GDAL 3.13 or later. Some notes still use the older programs (`gdalinfo`, `gdalwarp`, `gdallocationinfo`). The GDAL [migration guide](https://gdal.org/en/stable/programs/migration_guide_to_gdal_cli.html) lists the equivalent `gdal` command for each one.

## PROJ

If you're working with vertical datum offset grids regularly or offline the [](xref:proj#apps/projsync) command is your friend (`projsync --all`).
