
import pandas as pd
import geopandas as gpd
import numpy as np
import matplotlib.pyplot as plt

from matplotlib.patches import Circle, Patch
from matplotlib.colors import Normalize
from matplotlib.cm import ScalarMappable
from matplotlib.lines import Line2D

# ECO346 Assignment 3 - Bonus Dorling Cartogram
# Circle area represents population.
# Circle colour represents remittances (% of GDP), 2023.

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"

WB_URL = (
    BASE + "external/wb_remittances_raw/"
    "API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
)

POP_URL = BASE + "wdi_multi.csv"
MAP_URL = BASE + "geo/world_ne110.gpkg"

# 1. Read World Bank remittances data.
wb = pd.read_csv(WB_URL, skiprows=3, encoding="utf-8-sig")

wb_2023 = wb[["Country Name", "Country Code", "2023"]].copy()
wb_2023["2023"] = pd.to_numeric(wb_2023["2023"], errors="coerce")
wb_2023 = wb_2023.rename(
    columns={"2023": "Remittances_GDP"}
)

# 2. Read 2023 population data directly from GitHub.
population = pd.read_csv(POP_URL)

population_2023 = population[
    population["year"] == 2023
][["iso3", "pop"]].copy()

population_2023["pop"] = pd.to_numeric(
    population_2023["pop"], errors="coerce"
)

# 3. Read world map and apply verified Kosovo recoding.
world = gpd.read_file(MAP_URL)

join_key = "ISO_A3_EH"
world.loc[world["ADMIN"] == "Kosovo", join_key] = "XKX"

# Exclude Antarctica.
world = world[
    ~world["ADMIN"].str.contains(
        "Antarctica", case=False, na=False
    )
].copy()

# 4. Join remittances and population.
cartogram = world.merge(
    wb_2023[["Country Code", "Remittances_GDP"]],
    left_on=join_key,
    right_on="Country Code",
    how="left"
)

cartogram = cartogram.merge(
    population_2023,
    left_on=join_key,
    right_on="iso3",
    how="left"
)

print("\nBONUS: DORLING CARTOGRAM")
print("Map units excluding Antarctica:", len(cartogram))
print("Map units with population:", cartogram["pop"].notna().sum())
print("Map units with remittances:", cartogram["Remittances_GDP"].notna().sum())

# Circles require population observations.
cartogram = cartogram.dropna(subset=["pop"]).copy()
cartogram = cartogram[cartogram["pop"] > 0].copy()

# 5. Project country centroids to Equal Earth.
projected = cartogram.to_crs(epsg=8857)

centroids = projected.geometry.centroid

original_positions = np.column_stack([
    centroids.x.to_numpy(),
    centroids.y.to_numpy()
])

pop = projected["pop"].to_numpy(dtype=float)

# Circle radius is proportional to the square root of population.
# Therefore, circle area is proportional to population.
map_width = (
    projected.total_bounds[2] - projected.total_bounds[0]
)

max_radius = map_width * 0.012

radii = max_radius * np.sqrt(pop / pop.max())

# 6. Dorling-style circle placement:
# Iteratively reduce circle overlap while keeping circles near
# their original geographic centroid positions.

positions = original_positions.copy()

gap = map_width * 0.0005

for iteration in range(1200):

    delta = positions[:, None, :] - positions[None, :, :]
    distances = np.linalg.norm(delta, axis=2)

    # Avoid division by zero for coincident starting positions.
    zero_mask = distances < 1e-9

    if np.any(zero_mask):
        for i, j in zip(*np.where(zero_mask)):
            if i != j:
                angle = (i * 37 + j * 17) * np.pi / 180
                delta[i, j] = [
                    np.cos(angle) * 1e-6,
                    np.sin(angle) * 1e-6
                ]

        distances = np.linalg.norm(delta, axis=2)

    required_distance = (
        radii[:, None] + radii[None, :] + gap
    )

    overlap = np.maximum(required_distance - distances, 0)

    np.fill_diagonal(overlap, 0)

    directions = delta / np.maximum(
        distances[:, :, None], 1e-9
    )

    pushes = directions * (overlap / 2)[:, :, None]

    collision_count = (overlap > 0).sum(axis=1)

    movement = pushes.sum(axis=1) / np.maximum(
        collision_count, 1
    )[:, None]

    # Keep the circles reasonably close to their real locations.
    anchor_force = 0.015 * (
        original_positions - positions
    )

    positions += movement + anchor_force

# 7. Draw the Dorling cartogram.
values = projected["Remittances_GDP"].to_numpy(dtype=float)

valid_values = values[np.isfinite(values)]

if len(valid_values) == 0:
    raise ValueError("No valid remittance values available.")

vmin = valid_values.min()
vmax = valid_values.max()

norm = Normalize(vmin=vmin, vmax=vmax)
cmap = plt.get_cmap("YlOrRd")

fig, ax = plt.subplots(figsize=(17, 10))

for i in range(len(projected)):

    value = values[i]

    if np.isfinite(value):
        facecolor = cmap(norm(value))
    else:
        facecolor = "lightgrey"

    circle = Circle(
        positions[i],
        radius=radii[i],
        facecolor=facecolor,
        edgecolor="white",
        linewidth=0.35
    )

    ax.add_patch(circle)

# 8. Remittances colour legend.
sm = ScalarMappable(norm=norm, cmap=cmap)
sm.set_array([])

colorbar = fig.colorbar(
    sm,
    ax=ax,
    orientation="horizontal",
    fraction=0.035,
    pad=0.06
)

colorbar.set_label(
    "Personal remittances received (% of GDP), 2023"
)

# Set viewing limits using the final circle positions.
padding = max_radius * 2

ax.set_xlim(
    positions[:, 0].min() - padding,
    positions[:, 0].max() + padding
)

ax.set_ylim(
    positions[:, 1].min() - padding,
    positions[:, 1].max() + padding
)

# 9. Population legend: reference circles drawn at the same scale as the map.
x_low, x_high = ax.get_xlim()
y_low, y_high = ax.get_ylim()
ax.set_ylim(y_low - max_radius * 5, y_high)
y_ref = y_low - max_radius * 1.5
x_cursor = x_low + max_radius

ax.text(x_cursor - max_radius, y_ref + max_radius * 1.6,
        "Population (circle area)", fontsize=9, ha="left")

for value, label in [(10e6, "10 million"), (100e6, "100 million"), (1e9, "1 billion")]:
    r = max_radius * np.sqrt(value / pop.max())
    ax.add_patch(Circle((x_cursor + r, y_ref), radius=r,
                        facecolor="lightgrey", edgecolor="grey", linewidth=0.8))
    ax.text(x_cursor + r, y_ref - max_radius * 1.4, label, fontsize=8, ha="center")
    x_cursor += 2 * r + max_radius * 6

ax.legend(
    handles=[Patch(facecolor="lightgrey", edgecolor="white",
                   label="No remittances data (circle sized by population)")],
    loc="lower right",
    frameon=False
)

ax.set_aspect("equal")
ax.axis("off")

ax.set_title(
    "World Remittances: Dorling Cartogram, 2023\n"
    "Circle area represents population | "
    "Colour represents remittances (% of GDP)\n"
    "Source: World Bank | Projection: Equal Earth (EPSG:8857)",
    fontsize=14,
    pad=18
)

plt.tight_layout()

plt.savefig(
    "figures/bonus_dorling_cartogram.svg",
    format="svg",
    bbox_inches="tight"
)

plt.close()

print("\nMap saved: figures/bonus_dorling_cartogram.svg")
print("Dorling cartogram generation complete.")
