# ECO346 Assignment 3
## World Remittances Mapping and Visualization

### Student Information
- **Student:** Meerab Babar
- **Registration No.:** FA24-BED-108
- **Programme:** BS Economics with Data Science
- **Section:** B
- **Course:** ECO346 – Data Visualization
- **Semester:** Fall 2026
- **Focus Country:** Lao PDR (LAO)
- **Programming Language:** Python

## Project Overview

This project explores international personal remittances as a percentage of GDP using World Bank data. It combines country-level economic data with world geographical boundaries to create maps and compare global patterns.

All datasets are read directly from the instructor's GitHub repository.

## Repository Structure

- `code/` – Python scripts for the questions and bonus.
- `figures/` – Generated SVG visualizations.
- `README.md` – Project documentation.

## Question 1: Global Remittances in 2023

- Economies after removing aggregates: **217**
- Economies with non-missing 2023 values: **174**
- Best geographical join key: **ISO_A3_EH**
- Final matched map units after Kosovo recoding: **144**
- Focus country: **Lao PDR**
- Lao PDR remittances in 2023: **1.81% of GDP**

**Explanation:**

The `ISO_A3` key produces fewer matches because some map features use different or unavailable ISO codes. `ISO_A3_EH` improves matching, while recoding Kosovo from `-99` to `XKX` recovers one additional map unit. Other unmatched features include territories and disputed areas absent from the corresponding dataset, while some World Bank economies have no separate map unit. Missing values do not mean zero remittances.

![Question 1: Remittances in 2023](figures/q1_remittances_2023_equal_earth.svg)

## Question 2: Map Projection Comparison

| Continent | Equal Earth (%) | Web Mercator (%) |
|---|---:|---:|
| Africa | 22.2 | 10.2 |
| Asia | 23.1 | 14.4 |
| Europe | 17.1 | 31.1 |
| North America | 18.1 | 34.6 |
| Oceania | 6.3 | 3.3 |
| South America | 13.2 | 6.4 |

**Explanation:**

Equal Earth is more suitable for a world choropleth because it preserves relative area more accurately. Africa represents 22.2% of mapped land area in Equal Earth, compared with 10.2% in Web Mercator. Europe appears much larger in Web Mercator (31.1%) than in Equal Earth (17.1%). This distortion can mislead viewers about regional size. Equal Earth provides a more balanced representation for comparing global remittance patterns.

![Question 2: Projection Comparison](figures/q2_projection_comparison.svg)

## Question 3: Change in Remittances, 2013–2023

- Countries with valid paired observations: **167**
- Map units with valid change values: **141**
- Countries with falling remittances as a percentage of GDP: **57**
- Largest increase: **Nicaragua (+16.34 percentage points)**
- Largest decrease: **Armenia (−13.32 percentage points)**
- Lao PDR change: **+0.39 percentage points**

**Explanation:**

Zero is the appropriate midpoint because it separates countries where remittances as a percentage of GDP increased from those where they decreased. Equal lengths on both sides of zero ensure that increases and decreases of the same magnitude receive equal visual emphasis. Unequal scales could exaggerate one direction of change and make comparisons misleading.

![Question 3: Remittances Change](figures/q3_remittances_change_2013_2023.svg)

## Bonus: Dorling Cartogram

- Map units excluding Antarctica: **176**
- Map units with 2023 population: **170**
- Map units with remittances data: **144**
- Circle size represents 2023 population.
- Circle colour represents remittances as a percentage of GDP.
- Missing remittance values are shown in grey.

**Explanation:**

The choropleth gives countries visual prominence according to their land area, which can make smaller countries difficult to compare. The Dorling cartogram instead sizes each circle according to 2023 population, while its colour represents remittances as a percentage of GDP. This provides another perspective by highlighting population alongside remittance intensity, rather than allowing geographic land area to dominate the visual comparison.

![Bonus: Dorling Cartogram](figures/bonus_dorling_cartogram.svg)

## Data Sources

- Instructor repository: https://github.com/rafi-amiruddin/DVTE
- World Bank personal remittances data.
- Instructor-provided world geographical boundaries.
- Instructor-provided population data in `wdi_multi.csv`.

## How to Run

Run the Python scripts from the repository's root directory:

```bash
py code/01_question1.py
py code/02_question2.py
py code/03_question3.py
py code/04_bonus_cartogram.py
