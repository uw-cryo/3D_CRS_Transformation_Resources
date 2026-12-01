
# WKT representations of CRS

You'll find Well Known Text (WKT) representations of a CRS in a lot of software (GDAL, QGIS, PROJ) because it is a standard format, human readable. Let's look at a few common CRSs to understand them, below we highlight several lines of the WKT representation.

## WGS84 ensemble

```{tip}
If you know the name of a CRS, but not the EPSG code, you can search for it on several websites like https://spatialreference.org
```

```bash
projinfo EPSG:4326 -o WKT2:2019
```

```{code} python
:linenos: true
:emphasize-lines: 2,16,27

GEOGCRS["WGS 84",
    ENSEMBLE["World Geodetic System 1984 ensemble",
        MEMBER["World Geodetic System 1984 (Transit)"],
        MEMBER["World Geodetic System 1984 (G730)"],
        MEMBER["World Geodetic System 1984 (G873)"],
        MEMBER["World Geodetic System 1984 (G1150)"],
        MEMBER["World Geodetic System 1984 (G1674)"],
        MEMBER["World Geodetic System 1984 (G1762)"],
        MEMBER["World Geodetic System 1984 (G2139)"],
        MEMBER["World Geodetic System 1984 (G2296)"],
        ELLIPSOID["WGS 84",6378137,298.257223563,
            LENGTHUNIT["metre",1]],
        ENSEMBLEACCURACY[2.0]],
    PRIMEM["Greenwich",0,
        ANGLEUNIT["degree",0.0174532925199433]],
    CS[ellipsoidal,2],
        AXIS["geodetic latitude (Lat)",north,
            ORDER[1],
            ANGLEUNIT["degree",0.0174532925199433]],
        AXIS["geodetic longitude (Lon)",east,
            ORDER[2],
            ANGLEUNIT["degree",0.0174532925199433]],
    USAGE[
        SCOPE["Horizontal component of 3D system."],
        AREA["World."],
        BBOX[-90,-180,90,180]],
    ID["EPSG",4326]]
```

Line 2 identifies that this CRS uses the WGS84 {term}`ensemble`, line 16 identifies this is a 2D ellipsoidal CRS, and the final line always reports an EPSG code if present.

Because the ensemble is only defined to about 2 m, don't use it as the target CRS when comparing data. See [Choosing and checking a transformation](transformations.md) for why, and for what to use instead.

:::{note} Axis order
Lines 17–22 say that EPSG:4326 lists latitude first and longitude second. Most GIS software and file formats (GeoJSON, shapefiles, GeoTIFF) instead store longitude first, as x/y. Since PROJ 6 and GDAL 3, libraries follow the order the CRS definition gives unless told otherwise, so the same coordinates can come back swapped. In pyproj, pass `always_xy=True` to `Transformer.from_crs()` to get longitude/latitude order; in the GDAL API, set `OAMS_TRADITIONAL_GIS_ORDER` on the spatial reference. The GDAL command-line tools already use the traditional GIS order.
:::

:::{seealso}
[WGS 84: I don't know, I don't care](https://www.youtube.com/watch?v=M2ck3cAGvhg): Javier Jiménez Shaw's short FOSS4G Europe 2024 talk on the WGS84 ensemble, its realizations, and why mixing them can introduce apparent offsets.
:::

## Specific WGS84 realization

```bash
projinfo EPSG:9055 -o WKT2:2019
```

```{code} python
:linenos: true
:emphasize-lines: 2-4,9,20

GEOGCRS["WGS 84 (G1150)",
    DYNAMIC[
        FRAMEEPOCH[2001]],
    DATUM["World Geodetic System 1984 (G1150)",
        ELLIPSOID["WGS 84",6378137,298.257223563,
            LENGTHUNIT["metre",1]]],
    PRIMEM["Greenwich",0,
        ANGLEUNIT["degree",0.0174532925199433]],
    CS[ellipsoidal,2],
        AXIS["geodetic latitude (Lat)",north,
            ORDER[1],
            ANGLEUNIT["degree",0.0174532925199433]],
        AXIS["geodetic longitude (Lon)",east,
            ORDER[2],
            ANGLEUNIT["degree",0.0174532925199433]],
    USAGE[
        SCOPE["Geodesy. Navigation and positioning using GPS satellite system."],
        AREA["World."],
        BBOX[-90,-180,90,180]],
    ID["EPSG",9055]]
```

Lines 2-4 identify that this CRS uses a specific WGS84 {term}`realization`, line 9 again identifies this is still a 2D ellipsoidal CRS, and the final line always reports the EPSG code.

## Compound 3D CRS

Here we combine a horizontal and vertical reference to create an effective 3D CRS

```bash
projinfo EPSG:9055+3855 -o WKT2:2019
```

```{code} python
:linenos: true
:emphasize-lines: 1-2,22-23

COMPOUNDCRS["WGS 84 (G1150) + EGM2008 height",
    GEOGCRS["WGS 84 (G1150)",
        DYNAMIC[
            FRAMEEPOCH[2001]],
        DATUM["World Geodetic System 1984 (G1150)",
            ELLIPSOID["WGS 84",6378137,298.257223563,
                LENGTHUNIT["metre",1]]],
        PRIMEM["Greenwich",0,
            ANGLEUNIT["degree",0.0174532925199433]],
        CS[ellipsoidal,2],
            AXIS["geodetic latitude (Lat)",north,
                ORDER[1],
                ANGLEUNIT["degree",0.0174532925199433]],
            AXIS["geodetic longitude (Lon)",east,
                ORDER[2],
                ANGLEUNIT["degree",0.0174532925199433]],
        USAGE[
            SCOPE["Geodesy. Navigation and positioning using GPS satellite system."],
            AREA["World."],
            BBOX[-90,-180,90,180]],
        ID["EPSG",9055]],
    VERTCRS["EGM2008 height",
        VDATUM["EGM2008 geoid"],
        CS[vertical,1],
            AXIS["gravity-related height (H)",up,
                LENGTHUNIT["metre",1]],
        USAGE[
            SCOPE["Geodesy."],
            AREA["World."],
            BBOX[-90,-180,90,180]],
        ID["EPSG",3855]]]
```

Line 1 identifies this as a `COMPOUNDCRS` consisting of a 2D horizontal and 1D vertical datum definition. Line 2 identifies the 2D datum and lines 22-23 identify the vertical datum.

## 3D Geodetic CRS

The EPSG database also contains 3D definitions, eliminating the need for compound specifications:

```bash
projinfo EPSG:9754 -o WKT2:2019
```

```{code} python
:linenos: true
:emphasize-lines: 2-4,9

GEOGCRS["WGS 84 (G2139)",
    DYNAMIC[
        FRAMEEPOCH[2016]],
    DATUM["World Geodetic System 1984 (G2139)",
        ELLIPSOID["WGS 84",6378137,298.257223563,
            LENGTHUNIT["metre",1]]],
    PRIMEM["Greenwich",0,
        ANGLEUNIT["degree",0.0174532925199433]],
    CS[ellipsoidal,3],
        AXIS["geodetic latitude (Lat)",north,
            ORDER[1],
            ANGLEUNIT["degree",0.0174532925199433]],
        AXIS["geodetic longitude (Lon)",east,
            ORDER[2],
            ANGLEUNIT["degree",0.0174532925199433]],
        AXIS["ellipsoidal height (h)",up,
            ORDER[3],
            LENGTHUNIT["metre",1]],
    USAGE[
        SCOPE["Geodesy. Navigation and positioning using GPS satellite system."],
        AREA["World."],
        BBOX[-90,-180,90,180]],
    ID["EPSG",9754]]
```

Lines 2-4 identify that this CRS uses a specific WGS84 {term}`realization`. Note that the {term}`frame epoch` is 2016.0 (see also @wgs_epsg). Line 9 identifies that this is a 3D CRS.


## Projected CRS (UTM)

Projected CRSs are built on a base geographic CRS. Familiar codes like EPSG:32610 (WGS 84 / UTM zone 10N) use the WGS84 *ensemble* as their base, so they carry the same ~2 m uncertainty as EPSG:4326:

```bash
projinfo EPSG:32610 -o WKT2:2019
```

```{code} python
:linenos: true
:emphasize-lines: 3

PROJCRS["WGS 84 / UTM zone 10N",
    BASEGEOGCRS["WGS 84",
        ENSEMBLE["World Geodetic System 1984 ensemble",
            MEMBER["World Geodetic System 1984 (Transit)"],
            MEMBER["World Geodetic System 1984 (G730)"],
            MEMBER["World Geodetic System 1984 (G873)"],
            MEMBER["World Geodetic System 1984 (G1150)"],
            MEMBER["World Geodetic System 1984 (G1674)"],
            MEMBER["World Geodetic System 1984 (G1762)"],
            MEMBER["World Geodetic System 1984 (G2139)"],
            MEMBER["World Geodetic System 1984 (G2296)"],
            ELLIPSOID["WGS 84",6378137,298.257223563,
                LENGTHUNIT["metre",1]],
            ENSEMBLEACCURACY[2.0]],
        PRIMEM["Greenwich",0,
            ANGLEUNIT["degree",0.0174532925199433]],
        ID["EPSG",4326]],
    CONVERSION["UTM zone 10N",
        METHOD["Transverse Mercator",
            ID["EPSG",9807]],
        PARAMETER["Latitude of natural origin",0,
            ANGLEUNIT["degree",0.0174532925199433],
            ID["EPSG",8801]],
        PARAMETER["Longitude of natural origin",-123,
            ANGLEUNIT["degree",0.0174532925199433],
            ID["EPSG",8802]],
        PARAMETER["Scale factor at natural origin",0.9996,
            SCALEUNIT["unity",1],
            ID["EPSG",8805]],
        PARAMETER["False easting",500000,
            LENGTHUNIT["metre",1],
            ID["EPSG",8806]],
        PARAMETER["False northing",0,
            LENGTHUNIT["metre",1],
            ID["EPSG",8807]]],
    CS[Cartesian,2],
        AXIS["(E)",east,
            ORDER[1],
            LENGTHUNIT["metre",1]],
        AXIS["(N)",north,
            ORDER[2],
            LENGTHUNIT["metre",1]],
    USAGE[
        SCOPE["Navigation and medium accuracy spatial referencing."],
        AREA["Between 126°W and 120°W, northern hemisphere between equator and 84°N, onshore and offshore. Canada - British Columbia (BC); Northwest Territories (NWT); Nunavut; Yukon. United States (USA) - Alaska (AK)."],
        BBOX[0,-126,84,-120]],
    ID["EPSG",32610]]
```

(custom-crs)=
## Custom CRS

EPSG codes are hugely convenient, but sometimes you'd like to represent a CRS that is not in the EPSG database. For example: UTM coordinates on a specific WGS84 {term}`realization` instead of the ensemble, with ellipsoidal heights. EPSG:32610 (above) sits on the ensemble, and compound codes such as `EPSG:32610+7912` are rejected because the 3D geographic part (ITRF2014) is not the base CRS of the projection.

You can write such a CRS yourself by editing the WKT2 of the closest EPSG definitions:

1. Start from the projected CRS, e.g. `projinfo EPSG:32610 -o WKT2:2019`.
2. Replace its `BASEGEOGCRS` with the realization you want, e.g. WGS 84 (G2139) from `projinfo EPSG:9754 -o WKT2:2019` (3D) or `EPSG:9755` (2D).
3. For a 3D CRS, change `CS[Cartesian,2]` to `CS[Cartesian,3]` and add an ellipsoidal height axis:

```{code} python
:linenos: true

    CS[Cartesian,3],
        AXIS["(E)",east,
            ORDER[1],
            LENGTHUNIT["metre",1]],
        AXIS["(N)",north,
            ORDER[2],
            LENGTHUNIT["metre",1]],
        AXIS["ellipsoidal height (h)",up,
            ORDER[3],
            LENGTHUNIT["metre",1]]]
```

Complete examples are in the [3dep](https://github.com/uw-cryo/3D_CRS_Transformation_Resources/tree/main/3dep) folder, for instance [UTM_10N_WGS84_G2139_3D.wkt](../3dep/UTM_10N_WGS84_G2139_3D.wkt) and its 2D counterpart [UTM_10N_WGS84_G2139_2D.wkt](../3dep/UTM_10N_WGS84_G2139_2D.wkt).

GDAL accepts the file name directly. `projinfo` takes the file name with an `@` in front, and other PROJ tools take the text:

```bash
projinfo @UTM_10N_WGS84_G2139_3D.wkt
projinfo -s EPSG:7912 -t "$(cat UTM_10N_WGS84_G2139_3D.wkt)" -o PROJ --hide-ballpark
gdal raster reproject -d UTM_10N_WGS84_G2139_3D.wkt input.tif output.tif
```

In Python, pyproj can build the same CRS without editing WKT. [groundcontrol](https://github.com/uw-cryo/groundcontrol) does this in `geodesy.build_utm_realization_3d`: `geodesy.build_utm_g2139_3d(32610)` returns UTM zone 10N on WGS 84 (G2139) with ellipsoidal heights, and gives the same coordinates as `UTM_10N_WGS84_G2139_3D.wkt`. `build_utm_itrf2014_3d`, `build_utm_itrf2020_3d` and the other `build_utm_*` functions do the same for other realizations. On the command line, `groundcontrol-assess` takes `--vdatum ellipsoid:<realization>` (for example `ellipsoid:g2139`) for a DEM whose heights are above that realization's ellipsoid.

(custom-crs-geotiff)=
### Saving a custom CRS in a GeoTIFF

GeoTIFF stores a CRS as a set of keys (GeoKeys), and those keys cannot describe a projected CRS with a third (height) axis. With GDAL 3.13.3:

* **3D projected CRS** (a custom 3D WKT, or even `EPSG:32610+4979`): GDAL writes the whole CRS to a sidecar file, `output.tif.aux.xml`, and **nothing** to the TIFF itself. This is the same for the GTiff and COG drivers, and with `--co GEOTIFF_VERSION=1.1`. If the TIFF is copied or shared without the `.aux.xml`, or opened by software that does not read it, it has no CRS at all.
* **2D projected CRS** (e.g. [UTM_10N_WGS84_G2139_2D.wkt](../3dep/UTM_10N_WGS84_G2139_2D.wkt)): the CRS is stored in the GeoKeys, including the WGS 84 (G2139) realization (`GeographicTypeGeoKey` 9755), and no sidecar is written.

You can check which case you have by turning off GDAL's sidecar reading:

```bash
gdal raster reproject -d UTM_10N_WGS84_G2139_3D.wkt input.tif output.tif
gdal raster info output.tif                       # Files: output.tif output.tif.aux.xml
GDAL_PAM_ENABLED=NO gdal raster info output.tif   # no "Coordinate Reference System" section
```

```{warning}
If a GeoTIFF will be shared, write it with a 2D CRS so the horizontal CRS travels inside the file, and record the vertical reference (e.g. "heights above the WGS 84 (G2139) ellipsoid") separately, in the file name, band description or accompanying metadata. If you use a 3D CRS, always keep the `.aux.xml` with the TIFF.
```
