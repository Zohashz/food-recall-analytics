# 🛡️ RecallWatch — Food Safety Recall Analytics (Power BI + Python)

An analysis of **29,517 US food recall records (7,943 events), 2012 to 2026**, built from the public **openFDA Food Enforcement** reports. A Python script cleans the data and classifies the free-text recall reason into hazard categories; a four-page Power BI dashboard shows what the recalls are, how severe they are, how fast the FDA classifies them, and a closer look at **undeclared colour and additive recalls**.

![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=flat&logo=powerbi&logoColor=black)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat&logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?style=flat&logo=pandas&logoColor=white)
![Data](https://img.shields.io/badge/data-real%20public%20data-1F7A8C?style=flat)

## 💡 In plain words

Every food recall comes with a short written reason ("Undeclared milk", "Potential contamination with Listeria"...). This project turns those sentences into categories and answers: **what causes recalls, which are the most dangerous, how long classification takes, and how colour additives fit in.**

## 📊 Dashboard pages

| Page | What it shows |
|---|---|
| **Overview** | Records, events, Class I share, median days to classification, recalls per year, hazard share of events |
| **Hazards** | The same recalls counted by records, by events and by Class I share |
| **Speed & Severity** | Median days to FDA classification by hazard, distribution of days, events per year for the four biggest hazards |
| **Colour & Additives** | Undeclared or unapproved colour additive recalls: counts, yearly events, which colours are named, recent records |

## 🖼️ Screenshots

![Overview](screenshots/overview.png)
![Hazards](screenshots/hazards.png)
![Speed & Severity](screenshots/speed-severity.png)
![Colour & Additives](screenshots/colour-additives.png)

*(Rename the files above to match your screenshots.)*

## 📈 Key findings

| Finding | Result |
|---|---|
| Scope | 29,517 product records = **7,943 events** (about 3.7 product rows per event) |
| Records vs events | By **records** pathogens lead (43.2%); by **events** undeclared allergens lead (39.0%) |
| Severity | 44.0% of records are Class I; **76.2%** for pathogens, 33.4% for allergens, **0.3%** for foreign material |
| Speed | Median **38 days** from recall start to FDA classification (90% within 130 days); **GMP / sanitation** cases take a median of **178 days** |
| Colour & additives | 343 records, 168 events (about 2% of events); 12.0% Class I; mostly FD&C Yellow |

**Main insight:** the same recalls give different rankings depending on what you count. One large event can contribute dozens of product rows, so the unit of analysis must always be stated.

## 🧪 Method

1. **Data:** openFDA Food Enforcement bulk file (JSON), converted to CSV (`recalls_raw.csv`).
2. **Cleaning** (`clean_classify.py`): parse dates, remove duplicate recall numbers, derive `days_to_classification`. A filter `year >= 2012` is applied in Power BI because earlier years are sparse.
3. **Reason classification:** keyword rules on `reason_for_recall` into 10 categories (pathogen, undeclared allergen, undeclared colour/additive, foreign material, chemical, process/temperature, GMP/sanitation, unapproved ingredient/drug, labeling/packaging, other). Rules were checked by reading random samples of each category and refined in three rounds; about 4% of records stay "Other / unclear".
4. **Power BI:** DAX measures `Recall Records`, `Recall Events` (`DISTINCTCOUNT(event_id)`), `Class I Share %`, `Median Days to Classification`, plus a days-band column and a colour-term column.

## ⚠️ Limitations

- **Real data, approximate categories.** Hazard categories come from keyword rules, not from a validated model; a recall mentioning several hazards gets one primary category by priority order.
- **US data only**, and enforcement reports are not a complete list of every recall or illness.
- 2026 is a partial year; the 2008-2011 records are too sparse and were excluded.
- "Days to classification" is the FDA's processing time between two dates, not a measure of how fast the firm acted.
- This is descriptive analysis; it does not show causes. Do not use it for medical or regulatory decisions (see the openFDA disclaimer).

## 📁 Repository contents

- `FoodRecalls.pbix` — the Power BI report
- `recalls_clean.csv` — cleaned and classified data (Power BI source)
- `clean_classify.py` — cleaning and classification script
- `recallwatch-dashboard-reference.html` — interactive design reference
- `screenshots/` — page previews

## 🔁 Rebuild it

1. Download the Food Enforcement JSON from `open.fda.gov/data/downloads` and convert it to `recalls_raw.csv` with pandas (`pd.json_normalize(data["results"])`).
2. Run `python clean_classify.py` to create `recalls_clean.csv`.
3. Open `FoodRecalls.pbix` and refresh.

## 👤 Author

**Zoha Shirazi** — Food Tech | QC (dairy production and food colorant manufacturing)

*Data: openFDA (public). This project is not affiliated with or endorsed by the FDA.*
