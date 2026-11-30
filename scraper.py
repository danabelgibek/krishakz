"""Collect apartment-for-sale listings in Almaty from Krisha.kz.

Usage:
    python scraper.py

The result is saved to krisha_almaty_flats.csv. The analysis notebook reads this
file, so you only need to run the scraper if you want fresh data.
"""
import random
import re
import time

import numpy as np
import pandas as pd
import requests
from bs4 import BeautifulSoup

# Apartments for sale in Almaty, buildings up to 2024 (search filters are in the URL)
BASE_URL = "https://krisha.kz/prodazha/kvartiry/almaty/?das[house.year][to]=2024&das[who]=1"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def parse_title(title):
    """Extract rooms, floor area, floor and number of floors from a listing title.

    Example title: "2-комнатная квартира · 60 м² · 1/4 этаж".
    """
    rooms = re.search(r"(\d+)-комн", title)
    area = re.search(r"([\d.]+)\s*м²", title)
    floor = re.search(r"(\d+)/(\d+)\s*этаж", title)
    return {
        "rooms": int(rooms.group(1)) if rooms else np.nan,
        "area_m2": float(area.group(1)) if area else np.nan,
        "floor": int(floor.group(1)) if floor else np.nan,
        "total_floors": int(floor.group(2)) if floor else np.nan,
    }


def parse_page(html):
    """Return a list of listings (dicts) found on one search results page."""
    page = BeautifulSoup(html, "html.parser")
    listings = []
    for card in page.find_all("div", class_="a-card"):
        title_el = card.find("a", class_="a-card__title")
        price_el = card.find("div", class_="a-card__price")
        place_el = card.find("div", class_="a-card__subtitle")
        preview_el = card.find("div", class_="a-card__text-preview")
        if not (title_el and price_el and place_el):
            continue

        title = title_el.get_text(strip=True)
        price = re.sub(r"\s+", " ", price_el.get_text(strip=True).replace("\xa0", " "))
        place = place_el.get_text(strip=True)
        preview = preview_el.get_text(" ", strip=True) if preview_el else ""
        year = re.search(r"(19\d{2}|20\d{2})\s*г\.п\.", preview)   # "г.п." = year built
        district = re.search(r"([А-Яа-яЁё]+ р-н)", place)

        listings.append({
            "title": title,
            "price": price,
            "place": place,
            "main_place": district.group(1) if district else "",
            "year": int(year.group(1)) if year else np.nan,
            **parse_title(title),
        })
    return listings


def scrape(target_rows=10_000, max_pages=600):
    """Go through search result pages until target_rows listings are collected."""
    listings = []
    for page_number in range(1, max_pages + 1):
        url = BASE_URL if page_number == 1 else f"{BASE_URL}&page={page_number}"
        response = requests.get(url, headers=HEADERS, timeout=15)
        if response.status_code != 200:
            print(f"Page {page_number}: status {response.status_code}, stopping.")
            break

        page_listings = parse_page(response.text)
        if not page_listings:
            break
        listings.extend(page_listings)
        if page_number % 25 == 0:
            print(f"Collected {len(listings)} listings (page {page_number})")
        if len(listings) >= target_rows:
            break
        time.sleep(random.uniform(1.0, 2.5))   # be polite to the website

    data = pd.DataFrame(listings[:target_rows])
    data.to_csv("krisha_almaty_flats.csv", index=False, encoding="utf-8-sig")
    print(f"Saved {len(data)} listings to krisha_almaty_flats.csv")
    return data


if __name__ == "__main__":
    scrape()
