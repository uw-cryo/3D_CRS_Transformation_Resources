:::{glossary}
coordinate epoch
: the date at which a set of coordinates in a dynamic {term}`realization` is valid, as a decimal year. In a dynamic frame such as ITRF2014, the coordinates of a point on the ground change over time with plate motion, so they are incomplete without their coordinate epoch. It is often, but not always, the date the data were collected

datum
: the geometric relationship between a coordinate system grid and coordinates on the Earth's surface

ellipsoid
: idealized ellipsoidal geometry representing a best-fit approximation of the geoid (roughly mean sea level) (e.g. GRS80)

ensemble
: for datums like WGS that have many realizations, the 'ensemble' is the collection of all realizations. Data collected without specifying a realization consequently is *labeled as referenced to the ensemble* and has higher intrinsic uncertainty

epoch
: a date given as a decimal year, such as 2020.0. On its own the word can mean the date the data were collected, a {term}`coordinate epoch`, a {term}`frame epoch` or a transformation's {term}`reference epoch`

frame epoch
: the epoch to which the definition of a {term}`realization` refers, written `FRAMEEPOCH[...]` in WKT for a dynamic realization (2016.0 for WGS 84 (G2139)). It is the "Epoch" column in this guide's tables of realizations. It belongs to the realization, not to the data

geoid
: best-fit irregular equipotential surface that closely approximates global mean sea level

orthometric height
: Local elevation measured normal to *geoid* surface (rather than ellipsoid surface)

realization
: a specific datum definition consisting of origin, orientation, and scale of the coordinate system, usually determined empirically at a specific point in time

reference epoch
: the epoch at which the parameters of a time-dependent transformation are given (`t_epoch` in a PROJ pipeline): 2010.0 for NAD83(2011) to ITRF2014. Without a {term}`coordinate epoch`, PROJ evaluates the transformation at this epoch
:::
