"""Plotting helpers for gnss_plate_motion.ipynb.

The notebook does the coordinate transformations; these functions only draw.
"""

import urllib.request

import contextily as cx
import geopandas as gpd
import matplotlib.patheffects as pe
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import numpy as np
import pandas as pd
from shapely.geometry import LineString, Point, Polygon

STATES_URL = 'https://naciscdn.org/naturalearth/50m/cultural/ne_50m_admin_1_states_provinces_lakes.zip'
# Plate boundaries of the PB2002 model (Bird, 2003, https://doi.org/10.1029/2001GC000252),
# from the author's site (served over http only)
PB2002_URL = 'http://peterbird.name/oldFTP/PB2002/PB2002_boundaries.dig.txt'
PB2002_PLATES_URL = 'http://peterbird.name/oldFTP/PB2002/PB2002_plates.dig.txt'
# Known position steps of each station: equipment changes and nearby earthquakes
# (Nevada Geodetic Laboratory, https://geodesy.unr.edu/NGLStationPages/steps_readme.txt)
STEPS_URL = 'https://geodesy.unr.edu/NGLStationPages/steps.txt'

GRAY = '0.6'
BLUE = '#2a78d6'
ORANGE = '#eb6834'
RED = '#e41a1c'


def read_pb2002(url=PB2002_URL):
    """Read PB2002 plate boundaries as line segments.

    Each segment in the file is a header line naming the two plates, then 'lon,lat'
    lines, then '*** end of line segment ***'. Subduction zones are named 'X/Y' when
    plate X overrides, which puts the overriding plate on the left of the digitized
    line, and 'X\\Y' when plate Y overrides, on the right.
    """
    text = urllib.request.urlopen(url).read().decode()
    names, segments = [], []
    for block in text.split('*** end of line segment ***'):
        rows = block.strip().splitlines()
        if len(rows) < 2:
            continue
        lonlat = np.array([[float(v) for v in row.split(',')] for row in rows[1:]])
        # Split the segment where it crosses the antimeridian
        breaks = np.where(np.abs(np.diff(lonlat[:, 0])) > 180)[0] + 1
        for part in np.split(lonlat, breaks):
            if len(part) > 1:
                names.append(rows[0].split()[0])
                segments.append(LineString(part))
    boundaries = gpd.GeoDataFrame({'name': names}, geometry=segments, crs='EPSG:4326')
    boundaries['overriding_side'] = np.select(
        [boundaries.name.str[2] == '/', boundaries.name.str[2] == '\\'], ['left', 'right'], None
    )
    return boundaries


def read_pb2002_plate(code, url=PB2002_PLATES_URL):
    """Read the outline of one PB2002 plate, such as 'NA', as a polygon.

    Longitudes are unwrapped so the outline is continuous. An outline that goes all the
    way around the globe, like North America's, encloses the North Pole and is closed
    along latitude 90.
    """
    text = urllib.request.urlopen(url).read().decode()
    for block in text.split('*** end of line segment ***'):
        rows = block.strip().splitlines()
        if len(rows) > 1 and rows[0].strip() == code:
            lonlat = np.array([[float(v) for v in row.split(',')] for row in rows[1:]])
            lon = np.degrees(np.unwrap(np.radians(lonlat[:, 0])))
            ring = np.column_stack([lon, lonlat[:, 1]])
            if abs(lon[-1] - lon[0]) > 180:
                ring = np.vstack([ring, [[lon[-1], 90], [lon[0], 90]]])
            return Polygon(ring)
    raise ValueError(f'plate {code} not found')


def on_plate(lon, lat, plate):
    """True if the point (degrees) is inside the plate polygon from read_pb2002_plate."""
    west = plate.bounds[0]
    return plate.contains(Point((lon - west) % 360 + west, lat))


def draw_teeth(ax, line, side, spacing=1.2, size=0.5, color='#b2182b'):
    """Draw subduction teeth along a lon/lat line, pointing toward the overriding plate.

    spacing and size are in degrees of latitude; longitude is scaled by cos(latitude)
    so the teeth keep their shape on a longitude-latitude map.
    """
    lon, lat = np.asarray(line.xy)
    coslat = np.cos(np.radians(lat.mean()))
    xy = np.column_stack([lon * coslat, lat])
    steps = np.hypot(*np.diff(xy, axis=0).T)
    distance = np.concatenate([[0], np.cumsum(steps)])
    sign = 1 if side == 'left' else -1
    for d in np.arange(spacing / 2, distance[-1], spacing):
        i = min(np.searchsorted(distance, d) - 1, len(steps) - 1)
        tangent = (xy[i + 1] - xy[i]) / steps[i]
        point = xy[i] + tangent * (d - distance[i])
        normal = sign * np.array([-tangent[1], tangent[0]])
        triangle = [point - tangent * size / 2, point + tangent * size / 2, point + normal * size]
        triangle = np.array(triangle) / [coslat, 1]
        ax.fill(triangle[:, 0], triangle[:, 1], color=color, lw=0)


def plot_pmm_sites(sites_csv, stations, velocities, plate='N. America', plate_label='NOAM',
                   label_xy=(-100, 49), extent=(-128, -56, 17, 52)):
    """Map the plate motion model sites of one plate, with plate boundaries.

    stations: {name: (lon, lat, v_east, v_north)}, test sites marked with stars, with their
        observed velocities drawn as red arrows.
    velocities: [(lon, lat, v_east, v_north), ...], model velocities drawn as black arrows.
    Positions are in degrees, velocities in mm per year.
    """
    sites = pd.read_csv(sites_csv)
    sites = sites[sites.plate == plate]
    sites = gpd.GeoDataFrame(sites, geometry=gpd.points_from_xy(sites.lon, sites.lat), crs='EPSG:4326')
    stars = gpd.GeoDataFrame(
        {'station': list(stations)},
        geometry=gpd.points_from_xy(*list(zip(*stations.values()))[:2]),
        crs='EPSG:4326',
    )

    fig, ax = plt.subplots(figsize=(9, 6))
    gpd.read_file(STATES_URL).boundary.plot(ax=ax, color='0.3', linewidth=0.4)
    boundaries = read_pb2002()
    boundaries.plot(ax=ax, color='#b2182b', linewidth=1.5, label='Plate boundaries (PB2002)')
    subduction = boundaries[boundaries.overriding_side.notna()]
    for line, side in zip(subduction.geometry, subduction.overriding_side):
        draw_teeth(ax, line, side)
    sites.plot(ax=ax, color='black', markersize=14, edgecolor='white', linewidth=0.5,
               label=f'ITRF2020-PMM sites ({plate})')
    stars.plot(ax=ax, marker='*', color=ORANGE, markersize=250, edgecolor='black', linewidth=0.5,
               label='Test sites (not used in the model)')
    for station, point in zip(stars.station, stars.geometry):
        ax.annotate(station, (point.x, point.y), xytext=(8, 4), textcoords='offset points',
                    fontweight='bold')

    # Plate label and velocity arrows, 0.3 degrees of latitude per mm per year
    outline = [pe.withStroke(linewidth=3, foreground='white')]
    ax.text(*label_xy, plate_label, fontsize=16, fontweight='bold', ha='center', path_effects=outline)
    k = 0.3

    def arrow(lon, lat, v_east, v_north, color='black'):
        tip = (lon + k * v_east / np.cos(np.radians(lat)), lat + k * v_north)
        ax.annotate('', xy=tip, xytext=(lon, lat),
                    arrowprops=dict(arrowstyle='-|>', color=color, lw=2, mutation_scale=15))

    for velocity in velocities:
        arrow(*velocity)
    for velocity in stations.values():
        arrow(*velocity, color=RED)
    # Scale arrow
    key_lon, key_lat, key_speed = extent[1] - 4, extent[2] + 4, 10
    arrow(key_lon, key_lat, -key_speed, 0)
    ax.text(key_lon - 0.5 * k * key_speed / np.cos(np.radians(key_lat)), key_lat + 0.8,
            f'{key_speed} mm/yr', ha='center', fontweight='bold', path_effects=outline)

    ax.set_xlim(*extent[:2])
    ax.set_ylim(*extent[2:])
    cx.add_basemap(ax, crs='EPSG:4326', source=cx.providers.Esri.WorldShadedRelief, zoom=5,
                   attribution_size=6)
    ax.set_xlabel('Longitude (°)')
    ax.set_ylabel('Latitude (°)')
    handles, labels = ax.get_legend_handles_labels()
    for color, label in [('black', 'ITRF2020:NOAM_T velocity'), (RED, 'Observed velocity')]:
        handles.append(Line2D([], [], color=color, marker=r'$\rightarrow$', markersize=18,
                              linestyle='none'))
        labels.append(label)
    ax.legend(handles, labels, loc='upper center', bbox_to_anchor=(0.5, -0.1), ncols=3, fontsize=9,
              frameon=False)
    ax.set_title(f'{len(sites)} {plate_label} sites used to fit the ITRF2020 plate motion model')
    return fig


def read_steps(station, url=STEPS_URL):
    """Known position steps of a station from the NGL steps file, as (decimal year, label).

    Type 1 lines are equipment changes ('SEAT  21MAY13  1  Antenna_and_Radome_Type_Changed');
    type 2 lines are earthquakes ('SEAT  12OCT28  2  1288.250  899.310  7.8  usp000juhz':
    threshold distance, distance from the epicenter in km, magnitude, event id).
    """
    steps = []
    for line in urllib.request.urlopen(url).read().decode().splitlines():
        fields = line.split()
        if not fields or fields[0] != station:
            continue
        date = pd.to_datetime(fields[1], format='%y%b%d')
        year = date.year + (date.dayofyear - 0.5) / (366 if date.is_leap_year else 365)
        if fields[2] == '1':
            # 'Antenna_and_Radome_Type_Changed' -> 'antenna', 'Elevation_Cutoff_Changed' -> 'cutoff'
            label = 'cutoff' if 'Cutoff' in fields[3] else fields[3].split('_')[0].lower()
        else:
            label = f'M{fields[5]} earthquake, {float(fields[4]):.0f} km'
        steps.append((year, label))
    # One entry per date: equipment changes on the same day are joined
    merged = {}
    for year, label in sorted(steps):
        merged.setdefault(year, []).append(label)
    return [(year, ', '.join(labels) + ('' if 'earthquake' in labels[0] else ' change'))
            for year, labels in merged.items()]


def misfit(t, observed, t0, t1, predicted_end):
    """RMSE (mm) and rate (mm per year) of observed offsets minus a straight-line prediction.

    The prediction goes from 0 at t0 to predicted_end at t1; offsets are in meters.
    """
    t = np.asarray(t)
    residual = 1000 * (np.asarray(observed) - predicted_end * (t - t0) / (t1 - t0))
    return np.sqrt(np.mean(residual**2)), np.polyfit(t, residual, 1)[0]


def plot_prediction(df, t0, t1, predicted, station, steps=()):
    """Daily east, north, up offsets with the predicted motion from t0 to t1 (meters).

    Each panel is labeled with the RMSE and rate of the residuals (observed minus predicted).
    steps: [(decimal year, label), ...] drawn as dashed vertical lines, such as from read_steps.
    """
    fig, axes = plt.subplots(3, 1, figsize=(9, 7), sharex=True)
    for ax, component, end in zip(axes, ['east', 'north', 'up'], predicted):
        ax.plot(df.decimal_year, 100 * df[component], '.', ms=2, color=GRAY, label='Observed (daily)')
        ax.plot([t0, t1], [0, 100 * end], color=BLUE, lw=2, label='ITRF2020:NOAM_T prediction')
        ax.set_ylabel(f'{component.capitalize()} (cm)')
        ax.grid(color='0.9')
        rmse, rate = misfit(df.decimal_year, df[component], t0, t1, end)
        rate = round(rate, 1) + 0.0  # no '-0.0'
        ax.text(0.01, 0.04, f'RMSE {rmse:.1f} mm, residual rate {rate:+.1f} mm/yr',
                transform=ax.transAxes, fontsize=9,
                bbox=dict(facecolor='white', edgecolor='0.7', alpha=0.85, boxstyle='round,pad=0.3'))
    steps = [(year, label) for year, label in steps
             if df.decimal_year.min() <= year <= df.decimal_year.max()]
    for i, (year, label) in enumerate(steps):
        for ax in axes:
            ax.axvline(year, color='0.2', ls='--', lw=1)
        # Label to the left of the line if the next step is close, otherwise to the right
        left = i + 1 < len(steps) and steps[i + 1][0] - year < 1
        text = axes[0].annotate(label, (year, 1), xycoords=('data', 'axes fraction'),
                                xytext=(-3 if left else 3, -4), textcoords='offset points',
                                rotation=90, ha='right' if left else 'left', va='top', fontsize=8,
                                path_effects=[pe.withStroke(linewidth=3, foreground='white')])
        text.set_in_layout(False)
    axes[0].legend(loc='lower center', bbox_to_anchor=(0.5, 1), ncols=2, frameon=False)
    fig.suptitle(f'{station}: position relative to the first observation')
    axes[-1].set_xlabel('Year')
    fig.tight_layout()
    return fig
