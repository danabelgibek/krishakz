# Almaty Apartment Prices: Analysis of 10,000 Krisha.kz Listings

How much does an apartment cost in Almaty, and what drives the price? In this team project we collected 10,000 apartment-for-sale listings from Krisha.kz, the largest real estate website in Kazakhstan, cleaned them, described the market by district and size, and trained two models to predict the price.

**Main result:** Location matters a lot: a square metre in Medeu and Bostandyk costs about **1.5 times more** than in Turksib, Alatau and Zhetysu. Floor area is the strongest single driver of price (correlation 0.81). A random forest predicts the price with **R² = 0.88** (on log price) and a typical error of about **13%** of the price.

---

## Question
How much do apartments cost on the secondary housing market in Almaty, and which characteristics (district, floor area, number of rooms, building year, floor) drive the price? How well can the price be predicted from these characteristics?

---

## Data
- **Source:** [Krisha.kz](https://krisha.kz/), apartments for sale in Almaty, buildings up to 2024. Collected with [`scraper.py`](scraper.py).
- **One row** is one listing.
- **Size:** 10,000 listings and 9 columns in the raw file; **9,129 listings** after cleaning.
- **Columns:** listing title, price (₸), full address, district, building year, number of rooms, floor area (m²), floor, number of floors in the building.
- **Dataset:** [`krisha_almaty_flats.csv`](krisha_almaty_flats.csv) in this repository (titles and addresses are in Russian, as on the website).
- Prices are in Kazakhstani tenge (₸); "mln ₸" means million tenge.

---

## Method
1. **Cleaning:** converted prices from text to numbers, removed 189 duplicate listings, removed impossible values (for example floor 5 in a 4-floor building) and kept realistic listings (price 3 mln – 1 bln ₸, area 15–300 m², 1–7 rooms). Only the 8 official districts of Almaty were kept.
2. **Descriptive analysis:** median price by number of rooms and by district. I compared districts by **price per m²**, because flats in different districts have different sizes.
3. **Prediction:** I predicted log10(price), because prices are strongly right-skewed, from floor area, rooms, building year, floor information and district. I compared two models on a 20% test set:
   - **Linear regression:** simple and easy to interpret, used as a baseline;
   - **Random forest:** can capture non-linear effects and interactions (for example, a large flat in an expensive district).

---

## Results

| District | Listings | Median price (mln ₸) | Median price per m² (thousand ₸) |
| :--- | ---: | ---: | ---: |
| Medeu | 797 | 66.0 | 938 |
| Bostandyk | 1,932 | 65.0 | 918 |
| Almaly | 1,205 | 50.0 | 840 |
| Auezov | 1,553 | 42.5 | 733 |
| Nauryzbay | 1,021 | 37.0 | 633 |
| Zhetysu | 658 | 33.0 | 615 |
| Alatau | 1,163 | 33.0 | 603 |
| Turksib | 800 | 31.0 | 600 |

| Model | R² (log price) | Mean absolute error (mln ₸) | Mean percentage error |
| :--- | ---: | ---: | ---: |
| Linear regression | 0.820 | 9.4 | 16.9% |
| **Random forest** | **0.883** | **7.7** | **13.3%** |

### Key plot

![Median price per m² by district](fig1_price_per_m2_by_district.png)

*Median price per m² by district. Medeu and Bostandyk are clearly above the city median (738 thousand ₸/m²), while Turksib, Alatau and Zhetysu are the most affordable.*

### Key findings
- The median apartment costs **43 mln ₸**; the mean (54 mln ₸) is higher because of a small number of very expensive flats.
- **Location** creates a gap of about 1.5 times in price per m² between the most and least expensive districts.
- **Floor area** is the strongest single driver of price (correlation 0.81), followed by the number of rooms (0.59).
- The random forest is better than linear regression, so part of the effects are non-linear.

### Limitations
- These are **asking prices**, not final sale prices.
- The data is a snapshot of one period.
- Some flats may be listed several times by different agents with slightly different texts, so not all duplicates can be found.

---

## What I Learned
How much data cleaning decisions affect the result: before cleaning, prices were text, some floors were impossible and almost 200 listings were duplicates. I also learned that comparing districts by price per m² gives a fairer picture than comparing total prices.

---

## Repository Structure

```
krishakz/
├── README.md
├── almaty_real_estate_eda.ipynb     # analysis: cleaning, statistics, plots, models
├── scraper.py                       # collects listings from Krisha.kz
├── krisha_almaty_flats.csv          # collected data (10,000 listings)
└── fig1_price_per_m2_by_district.png
```

## How to Run

```bash
pip install pandas numpy matplotlib seaborn scikit-learn jupyter
jupyter notebook almaty_real_estate_eda.ipynb
```

The data is already in the repository, so you do not need to run the scraper. To collect fresh data, install `requests` and `beautifulsoup4` and run `python scraper.py`.

---

## Team

This was a team project. **My role (Dana Belgibek): data cleaning and preprocessing.**

The data was collected from a public website for a study project only.
