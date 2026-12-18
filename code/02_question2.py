
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt

# ECO346 Assignment 3 - Question 2
# Projection comparison and continent area shares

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

# 1. Read and prepare World Bank data directly from GitHub.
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

data_2023 = data[data["Year"] == 2023].copy()

wb_2023 = data_2023[
    ["Country Code", "Country Name", "Remittances_GDP"]
].drop_duplicates(subset="Country Code")

# 2. Read map and apply verified Kosovo recoding.
world = gpd.read_file(MAP_URL)

join_key = "ISO_A3_EH"
world.loc[world["ADMIN"] == "Kosovo", join_key] = "XKX"

map_data = world.merge(
    wb_2023,
    left_on=join_key,
    right_on="Country Code",
    how="left"
)

map_data = map_data[
    ~map_data["ADMIN"].str.contains(
        "Antarctica", case=False, na=False
    )
].copy()

# 3. Calculate continent area shares under both projections.
print("\nQUESTION 2.1: CONTINENT AREA SHARES")

projections = {
    "Web Mercator (EPSG:3857)": 3857,
    "Equal Earth (EPSG:8857)": 8857
}

area_tables = []

for projection_name, epsg in projections.items():
    projected = map_data.to_crs(epsg=epsg).copy()

    projected["Area_km2"] = projected.geometry.area / 1_000_000

    continent_area = projected.groupby(
        "CONTINENT"
    )["Area_km2"].sum()

    shares = continent_area / continent_area.sum() * 100

    for continent, share in shares.items():
        area_tables.append({
            "Continent": continent,
            "Projection": projection_name,
            "Area share (%)": share
        })

area_table = pd.DataFrame(area_tables)

comparison = area_table.pivot(
    index="Continent",
    columns="Projection",
    values="Area share (%)"
)

print(comparison.round(1).to_string())

# 4. Create side-by-side maps.
print("\nQUESTION 2.2: CREATING PROJECTION COMPARISON MAP")

fig, axes = plt.subplots(1, 2, figsize=(18, 9))

vmin = map_data["Remittances_GDP"].min()
vmax = map_data["Remittances_GDP"].max()

map_settings = {
    "column": "Remittances_GDP",
    "cmap": "YlOrRd",
    "linewidth": 0.3,
    "edgecolor": "white",
    "vmin": vmin,
    "vmax": vmax,
    "missing_kwds": {
        "color": "lightgrey",
        "edgecolor": "white",
        "label": "No data"
    }
}

# Web Mercator
web_map = map_data.to_crs(epsg=3857)
web_map.plot(
    ax=axes[0],
    legend=True,
    legend_kwds={
        "label": "Remittances received (% of GDP)",
        "shrink": 0.65
    },
    **map_settings
)

axes[0].set_title("Web Mercator (EPSG:3857)", fontsize=13)
axes[0].set_axis_off()

# Equal Earth
equal_map = map_data.to_crs(epsg=8857)
equal_map.plot(
    ax=axes[1],
    legend=True,
    legend_kwds={
        "label": "Remittances received (% of GDP)",
        "shrink": 0.65
    },
    **map_settings
)

axes[1].set_title("Equal Earth (EPSG:8857)", fontsize=13)
axes[1].set_axis_off()

fig.suptitle(
    "Personal Remittances Received (% of GDP), 2023\n"
    "Source: World Bank | Missing values shown in grey",
    fontsize=15
)

plt.tight_layout()

plt.savefig(
    "figures/q2_projection_comparison.svg",
    format="svg",
    bbox_inches="tight"
)

plt.close()

print("\nMap saved: figures/q2_projection_comparison.svg")
print("\nQuestion 2 processing complete.")
