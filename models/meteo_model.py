from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / 'data' / 'meteo.csv'


def fichier_csv_nettoyage():
    df = pd.read_csv(CSV_PATH)
    df['date'] = pd.to_datetime(df['date'])
    df['humidity'] = pd.to_numeric(df['humidity'])
    df['wind_kmh'] = pd.to_numeric(df['wind_kmh'])
    df['rain_mm'] = pd.to_numeric(df['rain_mm'])
    df['temp_c'] = pd.to_numeric(df['temp_c'], errors='coerce')

    df = df.dropna(subset=['date'])
    df = df.drop_duplicates()
    df['temp_c'] = df['temp_c'].interpolate()
    df['humidity'] = df['humidity'].fillna(df['humidity'].median())
    df['wind_kmh'] = df['wind_kmh'].fillna(df['wind_kmh'].median())
    df['rain_mm'] = df['rain_mm'].fillna(df['rain_mm'].median())

    return df
