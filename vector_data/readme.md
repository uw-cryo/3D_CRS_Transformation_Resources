# Quickstart

:::{attention}
GeoPandas is a great tool for reprojecting geospatial vector data, but historically it was developed to work with 2D data in a projected Cartesian CRS. Be sure to set 3D geometries and 3D CRS when reprojecting:
:::

```python
import geopandas as gpd

# Fake some 3D data but with epsg:4326
gf_orig = gpd.GeoDataFrame(geometry=gpd.points_from_xy([-120.4], [48.6], [1400]), crs='EPSG:4326')

# override 4326 with 3D CRS and do a 3D transform (uses pyproj under the hood):
gf_new = gf_orig.set_crs(epsg=7912, allow_override=True)

gf_new.to_crs(epsg="2927+5703")
```

`to_crs` has no argument for a coordinate epoch. The transformation from ITRF2014 to NAD83(HARN) in this example is time-dependent, so without an epoch PROJ evaluates it at its reference epoch, 2010.0. For points collected at another time, transform the coordinates with pyproj and give the epoch as the fourth coordinate:

```python
from pyproj import Transformer

t = Transformer.from_crs("EPSG:7912", "EPSG:2927+5703", always_xy=True)
c = gf_new.get_coordinates(include_z=True)
x, y, z, _ = t.transform(c.x, c.y, c.z, [2020.0] * len(c))
gf_2020 = gpd.GeoDataFrame(geometry=gpd.points_from_xy(x, y, z), crs="EPSG:2927+5703")
```

For this point, the result at epoch 2020.0 differs from the `to_crs` result by 0.54 ftUS in easting, 0.41 ftUS in northing and 1.4 cm in height.
