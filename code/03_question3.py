
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.colors import TwoSlopeNorm

# ECO346 Assignment 3 - Question 3
# Change in personal remittances received (% of GDP), 2013-2023

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"

WB_URL = (
    BASE + "external/wb_remittances_raw/"
    "API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
)

META_URL = (
    BASE + "external/wb_remittances_raw/"
    "Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
)

MAP_URL = BASE + "geo/world_ne110.gpkg"

# 1. Read World Bank data directly from GitHub.
wb = pd.read_csv(WB_URL, skiprows=3, encoding="utf-8-sig")

id_columns = [
    "Country Name", "Country Code",
    "Indicator Name", "Indicator Code"
]

long_data = wb.melt(
    id_vars=id_columns,
    var_name="Year",
    value_name="Remittances_GDP"
)

long_data["Year"] = pd.to_numeric(long_data["Year"], errors="coerce")
long_data["Remittances_GDP"] = pd.to_numeric(
    long_data["Remittances_GDP"], errors="coerce"
)

# 2. Remove aggregates using country metadata.
metadata = pd.read_csv(META_URL, encoding="utf-8-sig")
metadata["Region"] = metadata["Region"].fillna("").str.strip()

data = long_data.merge(
    metadata[["Country Code", "Region"]],
    on="Country Code",
    how="left",
    validate="many_to_one"
)

data = data[
    data["Region"].notna() & data["Region"].ne("")
].copy()

# 3. Select 2013 and 2023 and reshape.
selected = data[data["Year"].isin([2013, 2023])]

wide = selected.pivot(
    index=["Country Code", "Country Name"],
    columns="Year",
    values="Remittances_GDP"
).reset_index()

# Keep countries with valid observations in both years.
wide = wide.dropna(subset=[2013, 2023]).copy()

wide["Change_pp"] = wide[2023] - wide[2013]

print("\nQUESTION 3.1: REMITTANCES CHANGE")

print("Countries with valid values in both years:",
      len(wide))

# 4. Read map and join using the verified key.
world = gpd.read_file(MAP_URL)

join_key = "ISO_A3_EH"

# Verified Kosovo recoding from Question 1.
world.loc[world["ADMIN"] == "Kosovo", join_key] = "XKX"

map_change = world.merge(
    wide[["Country Code", "Country Name", "Change_pp"]],
    left_on=join_key,
    right_on="Country Code",
    how="left"
)

# Exclude Antarctica.
map_change = map_change[
    ~map_change["ADMIN"].str.contains(
        "Antarctica", case=False, na=False
    )
].copy()

# 5. Calculate map-country statistics.
valid_map = map_change[map_change["Change_pp"].notna()].copy()

falling = valid_map[valid_map["Change_pp"] < 0]

print("Map countries with valid change:", len(valid_map))
print("Map countries showing a fall:", len(falling))

largest_rise = valid_map.loc[valid_map["Change_pp"].idxmax()]
largest_fall = valid_map.loc[valid_map["Change_pp"].idxmin()]

print("\nLargest increase:")
print(largest_rise["Country Name"])
print("Change (percentage points):",
      largest_rise["Change_pp"])

print("\nLargest decrease:")
print(largest_fall["Country Name"])
print("Change (percentage points):",
      largest_fall["Change_pp"])

# 6. Focus country: Lao PDR.
focus = wide[wide["Country Code"] == "LAO"]

print("\nFOCUS COUNTRY: LAO PDR")

if focus.empty:
    print("No valid observations in both 2013 and 2023.")
else:
    focus_row = focus.iloc[0]
    print("2013 value:", focus_row[2013])
    print("2023 value:", focus_row[2023])
    print("Change (percentage points):", focus_row["Change_pp"])

# 7. Create a diverging map with equal scale around zero.
print("\nQUESTION 3.2: CREATING CHANGE MAP")

map_change = map_change.to_crs(epsg=8857)

max_abs = map_change["Change_pp"].abs().max()

if pd.isna(max_abs) or max_abs == 0:
    raise ValueError("Cannot create diverging map: no variation in change.")

norm = TwoSlopeNorm(
    vmin=-max_abs,
    vcenter=0,
    vmax=max_abs
)

fig, ax = plt.subplots(figsize=(16, 9))

map_change.plot(
    column="Change_pp",
    cmap="RdBu",
    norm=norm,
    linewidth=0.35,
    edgecolor="white",
    legend=True,
    missing_kwds={
        "color": "lightgrey",
        "edgecolor": "white",
        "label": "No data"
    },
    legend_kwds={
        "label": "Change in remittances (% of GDP), 2013–2023 (percentage points)",
        "orientation": "horizontal",
        "shrink": 0.7
    },
    ax=ax
)

ax.legend(
    handles=[Patch(facecolor="lightgrey", edgecolor="white", label="No data")],
    loc="lower left",
    frameon=False
)

ax.set_title(
    "Change in Personal Remittances Received (% of GDP), 2013–2023\n"
    "Source: World Bank | Projection: Equal Earth (EPSG:8857)",
    fontsize=14,
    pad=15
)

ax.set_axis_off()
plt.tight_layout()

plt.savefig(
    "figures/q3_remittances_change_2013_2023.svg",
    format="svg",
    bbox_inches="tight"
)

plt.close()

print("Map saved: figures/q3_remittances_change_2013_2023.svg")
print("\nQuestion 3 processing complete.")
