# ECO346 Assignment 3
## World Remittances Mapping and Visualization

### Student Information
- **Student:** Meerab Babar
- **Registration No.:** FA24-BED-108
- **Programme:** BS Economics with Data Science
- **Section:** B
- **Course:** ECO346 – Data Visualization Techniques for Economists
- **Semester:** Fall 2026
- **Focus Country:** Lao PDR (LAO)
- **Programming Language:** Python

## Project Overview

This project explores international personal remittances as a percentage of GDP using World Bank data. It combines country-level economic data with world geographical boundaries to create maps and compare global patterns.

All datasets are read directly from the instructor's GitHub repository. Every map uses the Equal Earth projection (EPSG:8857), except the Web Mercator panel in Question 2, and Antarctica is left out of all maps.

## Repository Structure

- `code/` – Python scripts for the questions and the bonus.
- `figures/` – Generated SVG visualizations.
- `README.md` – Project documentation and written answers.

## Question 1: Global Remittances in 2023

### 1.1 Preparing the World Bank file
- Codes in the World Bank file: **266**, of which **265** were found in the metadata file (the join matched rows).
- Economies after removing aggregates (rows with no Region): **217**
- Economies with a non-missing 2023 value: **174**

### 1.2 Join keys
| Join key | Map units with a 2023 value (of 177) |
|---|---:|
| ISO_A3 | 141 |
| ISO_A3_EH | 143 |
| ADM0_A3 | 142 |

- Best join key: **ISO_A3_EH**
- After recoding Kosovo from `-99` to `XKX`, the final number of map units with a value is **144**.

### 1.3 Anti-joins
- Map units without a matching World Bank code: **7** (Western Sahara, Falkland Islands, French Southern and Antarctic Lands, Taiwan, Antarctica, Northern Cyprus, Somaliland).
- World Bank economies without a map unit: **47** (mostly small islands and microstates, such as Singapore, Malta and the Maldives).
- Map units matched to a code but with no 2023 value: **26** (for example Cuba, Iran, Vietnam and Myanmar).

**Explanation:**

ISO_A3 misses France and Norway because the map stores -99 in that column, while ISO_A3_EH holds their real codes, FRA and NOR. Recoding Kosovo from -99 to XKX recovers one more unit. Many units still have no value: 26 have no 2023 observation, 7 map units have no World Bank counterpart, and 47 World Bank economies are too small to have a map unit. Missing values do not mean zero remittances.

### 1.4 Focus country
- Registration number FA24-BED-108 gives N = 108, so k = ((108 − 1) mod 217) + 1 = 108. Row 108 of `countries.csv` is **Lao PDR (LAO)**.
- Lao PDR remittances in 2023: **1.81% of GDP**
- Lao PDR has a map unit after the join: **Yes**

### 1.5 Map
![Question 1: Remittances in 2023](figures/q1_remittances_2023_equal_earth.svg)

*Personal remittances received (% of GDP), 2023. Source: World Bank. Projection: Equal Earth (EPSG:8857). Gray = no data.*

## Question 2: Map Projection Comparison

| Continent | Equal Earth (%) | Web Mercator (%) |
|---|---:|---:|
| Africa | 22.2 | 10.2 |
| Asia | 23.1 | 14.4 |
| Europe | 17.1 | 31.1 |
| North America | 18.1 | 34.6 |
| Oceania | 6.3 | 3.3 |
| South America | 13.2 | 6.4 |

Shares are each continent's part of total map area, excluding Antarctica. The "Seven seas (open ocean)" unit is 0.0% in both projections and is left out of the table.

**Explanation:**

Equal Earth is more suitable for a world choropleth because it preserves relative area more accurately. Africa represents 22.2% of mapped land area in Equal Earth, compared with 10.2% in Web Mercator. Europe appears much larger in Web Mercator (31.1%) than in Equal Earth (17.1%). This distortion can mislead viewers about regional size. Equal Earth provides a more balanced representation for comparing global remittance patterns.

![Question 2: Projection Comparison](figures/q2_projection_comparison.svg)

## Question 3: Change in Remittances, 2013–2023

- Countries with valid values in both years: **167**
- Map units with a valid change value: **141**
- Map countries with falling remittances (% of GDP): **57**
- Largest increase: **Nicaragua (+16.34 percentage points)**
- Largest decrease: **Armenia (−13.32 percentage points)**
- Lao PDR: 1.42% in 2013 and 1.81% in 2023, a change of **+0.39 percentage points**

**Explanation:**

Zero is the appropriate midpoint because it separates countries where remittances as a percentage of GDP increased from those where they decreased. Equal lengths on both sides of zero ensure that increases and decreases of the same magnitude receive equal visual emphasis. Unequal scales could exaggerate one direction of change and make comparisons misleading.

![Question 3: Remittances Change](figures/q3_remittances_change_2013_2023.svg)

*Diverging palette with the midpoint at zero and both sides of the scale equal. Gray = no data.*

## Bonus: Dorling Cartogram

- Map units excluding Antarctica: **176**
- Map units with 2023 population: **170**
- Map units with remittances data: **144**
- Circle area represents 2023 population, and circle colour represents remittances as a percentage of GDP.
- Missing remittance values are shown in gray.

**Explanation:**

The choropleth gives the most visual weight to land area, so Russia, Canada and Australia dominate while smaller countries are hard to compare. In the cartogram, India and China become the largest circles and both are pale, which means low remittances relative to GDP. Small countries such as Tajikistan and Nepal have high shares but tiny populations, so they appear only as small dark dots.

![Bonus: Dorling Cartogram](figures/bonus_dorling_cartogram.svg)

## Data Sources

- Instructor repository: https://github.com/rafi-amiruddin/DVTE
- World Bank personal remittances data (% of GDP), indicator BX.TRF.PWKR.DT.GD.ZS.
- Instructor-provided world geographical boundaries (`world_ne110.gpkg`).
- Instructor-provided population data in `wdi_multi.csv`.

## How to Run

Install the libraries once:

```bash
python -m pip install pandas geopandas pyogrio matplotlib numpy
```

Then run the scripts from the repository's root directory:

```bash
python code/01_question1.py
python code/02_question2.py
python code/03_question3.py
python code/04_bonus_cartogram.py
```

An internet connection is needed because all data are read from the instructor's GitHub repository.
