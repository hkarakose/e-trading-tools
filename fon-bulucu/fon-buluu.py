import requests
from bs4 import BeautifulSoup
import pandas as pd
import os
from datetime import datetime

url = "https://www.bloomberght.com/yatirim-fonlari/fon-karsilastirma"
headers = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/88.0.4324.96 Safari/537.36"
}

resp = requests.get(url, headers=headers)
resp.raise_for_status()

soup = BeautifulSoup(resp.text, "html.parser")
table = soup.find("table")  # İlk tabloyu seçiyoruz

# Başlıklar
columns = [th.get_text(strip=True) for th in table.find("thead").find_all("th")]

# Veriler
rows = []
for tr in table.find("tbody").find_all("tr"):
    cells = [td.get_text(strip=True) for td in tr.find_all(["td", "th"])]
    if cells:
        rows.append(cells)

df = pd.DataFrame(rows, columns=columns)
print(df.head())

# Kayıt için klasörler ve dosya adları
splits = [
    "daily",
    "weekly",
    "monthly",
    "3-monthly",
    "6-monthly",
    "yearly"
]
today = datetime.today().strftime("%Y-%m-%d")

split_columns = {
    "daily": ["Kod", "Fonlar", "Fiyat", "Günlük(%)", "Risk Değeri"],
    "weekly": ["Kod", "Fonlar", "Fiyat", "Haftalık(%)", "Risk Değeri"],
    "monthly": ["Kod", "Fonlar", "Fiyat", "Aylık(%)", "Risk Değeri"],
    "3-monthly": ["Kod", "Fonlar", "Fiyat", "3 Aylık(%)", "Risk Değeri"],
    "6-monthly": ["Kod", "Fonlar", "Fiyat", "6 Aylık(%)", "Risk Değeri"],
    "yearly": ["Kod", "Fonlar", "Fiyat", "1 Yıllık(%)", "Risk Değeri"],
}

for split in splits:
    folder = f"records/{split}"
    os.makedirs(folder, exist_ok=True)
    filename = f"{folder}/fonlar_{today}.csv"
    columns = split_columns.get(split)
    df_split = df[columns]
    sort_col = columns[3]
    df_split = df_split.sort_values(by=sort_col, ascending=False, na_position="last")
    df_split = df_split.reset_index(drop=True)
    df_split.index += 1  # Satır numarası 1’den başlasın
    df_split.insert(0, "Sıra", df_split.index)
    df_split.to_csv(filename, index=False)
