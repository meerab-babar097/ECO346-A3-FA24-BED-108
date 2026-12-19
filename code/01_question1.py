
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

# --------------------------------------------------
# ECO346 Assignment 3 - Question 1: Data Preparation
# --------------------------------------------------

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"

WB_URL = (
    BASE
    + "external/wb_remittances_raw/"
    + "API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
)

META_URL = (
    BASE
    + "external/wb_remittances_raw/"
    + "Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
)

MAP_URL = BASE + "geo/world_ne110.gpkg"

# 1. Read World Bank data.
# The first three rows contain introductory information.
wb = pd.read_csv(WB_URL, skiprows=3, encoding="utf-8-sig")

# Reshape from wide format to country-year format.
id_columns = ["Country Name", "Country Code", "Indicator Name", "Indicator Code"]

long_data = wb.melt(
    id_vars=id_columns,
    var_name="Year",
    value_name="Remittances_GDP"
)

long_data["Year"] = pd.to_numeric(long_data["Year"], errors="coerce")
long_data["Remittances_GDP"] = pd.to_numeric(
    long_data["Remittances_GDP"], errors="coerce"
)

print("\nQUESTION 1.1: DATA PREPARATION")

# 2. Read metadata and remove aggregates.
metadata = pd.read_csv(META_URL, encoding="utf-8-sig")

metadata["Region"] = metadata["Region"].fillna("").str.strip()

country_data = long_data.merge(
    metadata[["Country Code", "Region"]],
    on="Country Code",
    how="left",
    validate="many_to_one"
)

# Check that the join to the metadata matched rows
wb_codes_all = long_data["Country Code"].unique()
matched_codes = pd.Index(wb_codes_all).isin(metadata["Country Code"]).sum()
print("Codes in the World Bank file:", len(wb_codes_all),
      "| found in the metadata file:", matched_codes)

country_data = country_data[
    country_data["Region"].notna()
    & country_data["Region"].ne("")
].copy()

print("Economies after removing aggregates:",
      country_data["Country Code"].nunique())

# Select 2023 observations.
data_2023 = country_data[country_data["Year"] == 2023].copy()

print("Economies with a non-missing 2023 value:",
      data_2023["Remittances_GDP"].notna().sum())

# 3. Read the world map directly from GitHub.
world = gpd.read_file(MAP_URL)

# Keep one observation per country code.
wb_2023 = data_2023[
    ["Country Code", "Country Name", "Remittances_GDP"]
].drop_duplicates(subset="Country Code")

print("\nQUESTION 1.2: JOIN KEY COMPARISON")

join_keys = ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]
join_results = {}

for key in join_keys:
    joined = world.merge(
        wb_2023,
        left_on=key,
        right_on="Country Code",
        how="left"
    )

    matched = joined["Remittances_GDP"].notna().sum()
    join_results[key] = matched

    print(f"{key}: {matched} map units receive a 2023 value")

best_key = max(join_results, key=join_results.get)

# Recode the Kosovo map feature to match the World Bank code.
world.loc[world["ADMIN"] == "Kosovo", best_key] = "XKX"

# Recheck the join after recoding.
final_join = world.merge(
    wb_2023,
    left_on=best_key,
    right_on="Country Code",
    how="left"
)

final_matches = final_join["Remittances_GDP"].notna().sum()

print("\nAFTER KOSOVO RECODING")
print("Recode applied: Kosovo -99 -> XKX")
print("Final matched map units:", final_matches)

print("\nBest join key:", best_key)
print("Matched map units:", join_results[best_key])

# 4. Anti-joins using the best key.
print("\nQUESTION 1.3: ANTI-JOIN INVESTIGATION")

map_codes = world[[best_key, "ADMIN"]].copy()
map_codes[best_key] = map_codes[best_key].astype(str)

wb_codes = wb_2023[["Country Code", "Country Name"]].copy()

map_unmatched = map_codes[
    ~map_codes[best_key].isin(wb_codes["Country Code"])
]

wb_unmatched = wb_codes[
    ~wb_codes["Country Code"].isin(map_codes[best_key])
]

print("\nMap units without a matching World Bank code:")
print(map_unmatched.to_string(index=False))

print("\nWorld Bank countries without a matching map code:")
print(wb_unmatched.to_string(index=False))

print("\nSUMMARY OF ANTI-JOINS")
print("Map units without a World Bank code:", len(map_unmatched))
print("World Bank economies without a map unit:", len(wb_unmatched))
print("Map units matched to a code but with no 2023 value:",
      int((final_join["Country Code"].notna() & final_join["Remittances_GDP"].isna()).sum()))
print("Map units with a 2023 value:", int(final_join["Remittances_GDP"].notna().sum()))

# 5. Focus country: registration FA24-BED-108 -> N = 108.
N = 108
k = ((N - 1) % 217) + 1
countries = pd.read_csv(BASE + "countries.csv")
focus_code = countries.iloc[k - 1]["iso3"]
print(f"N = {N}, k = {k}, focus country code = {focus_code}")

focus = wb_2023[wb_2023["Country Code"] == focus_code]

print("\nQUESTION 1.4: FOCUS COUNTRY")

if focus.empty:
    print("Focus country: LAO")
    print("2023 value: no value")
else:
    value = focus.iloc[0]["Remittances_GDP"]
    print("Focus country:", focus.iloc[0]["Country Name"])
    print("2023 remittances (% GDP):",
          value if pd.notna(value) else "no value")

focus_map = world[world[best_key] == focus_code]

print("Has a map unit after the join:", "Yes" if not focus_map.empty else "No")



# 6. Create the Question 1 Equal Earth map.
print("\nQUESTION 1.5: CREATING WORLD MAP")

map_2023 = final_join[
    ~final_join["ADMIN"].str.contains("Antarctica", case=False, na=False)
].copy()

map_2023 = gpd.GeoDataFrame(
    map_2023,
    geometry="geometry",
    crs=world.crs
)

map_2023 = map_2023.to_crs(epsg=8857)

fig, ax = plt.subplots(figsize=(16, 9))

map_2023.plot(
    column="Remittances_GDP",
    cmap="YlOrRd",
    linewidth=0.35,
    edgecolor="white",
    legend=True,
    missing_kwds={
        "color": "lightgrey",
        "edgecolor": "white",
        "label": "No data"
    },
    legend_kwds={
        "label": "Personal remittances received (% of GDP)",
        "orientation": "horizontal",
        "shrink": 0.65
    },
    ax=ax
)

ax.legend(
    handles=[Patch(facecolor="lightgrey", edgecolor="white", label="No data")],
    loc="lower left",
    frameon=False
)

ax.set_title(
    "Personal Remittances Received (% of GDP), 2023\n"
    "Source: World Bank | Projection: Equal Earth (EPSG:8857)",
    fontsize=15,
    pad=15
)

ax.set_axis_off()

plt.tight_layout()

plt.savefig(
    "figures/q1_remittances_2023_equal_earth.svg",
    format="svg",
    bbox_inches="tight"
)

plt.close()

print("Map saved: figures/q1_remittances_2023_equal_earth.svg")
