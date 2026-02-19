import requests
import pandas as pd
from bs4 import BeautifulSoup
import re


BASE_URL = "https://en.wikipedia.org/wiki/{}"


def get_ceremony_url(year):
    """
    Maps ceremony year to Wikipedia page.
    Example: 2000 ceremony = 72nd Academy Awards
    """
    ceremony_number = year - 1928
    return BASE_URL.format(f"{ceremony_number}th_Academy_Awards")


def scrape_best_picture(year):
    url = get_ceremony_url(year)
    response = requests.get(url)
    
    if response.status_code != 200:
        print(f"Failed for {year}")
        return None
    
    soup = BeautifulSoup(response.text, "html.parser")

    tables = soup.find_all("table", {"class": "wikitable"})

    nominees = []
    winner = None

    for table in tables:
        if "Best Picture" in table.text:
            rows = table.find_all("tr")
            for row in rows:
                cells = row.find_all("td")
                if cells:
                    film = cells[0].get_text(strip=True)
                    
                    # Winner usually bolded
                    if row.find("b"):
                        winner = film
                    
                    nominees.append(film)
            break

    data = []
    for film in nominees:
        data.append({
            "year": year,
            "film": film,
            "won_best_picture": 1 if film == winner else 0
        })

    return pd.DataFrame(data)


def scrape_range(start_year, end_year):
    all_data = []
    
    for year in range(start_year, end_year + 1):
        print(f"Scraping {year}...")
        df = scrape_best_picture(year)
        if df is not None:
            all_data.append(df)

    return pd.concat(all_data, ignore_index=True)
