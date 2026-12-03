from pathlib import Path
from typing import Optional

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / 'data' / 'meteo.csv'


class MeteoData:
  
    
    def __init__(self, csv_path: Path = CSV_PATH):
        self.csv_path = csv_path
        self.df: Optional[pd.DataFrame] = None
    
    def charger(self) -> pd.DataFrame:
        
        return pd.read_csv(self.csv_path)
    
    def convertir_types(self, df: pd.DataFrame) -> pd.DataFrame:
     
        df['date'] = pd.to_datetime(df['date'])
        df['humidity'] = pd.to_numeric(df['humidity'])
        df['wind_kmh'] = pd.to_numeric(df['wind_kmh'])
        df['rain_mm'] = pd.to_numeric(df['rain_mm'])
        df['temp_c'] = pd.to_numeric(df['temp_c'], errors='coerce')
        return df
    
    def nettoyer_valeurs_manquantes(self, df: pd.DataFrame) -> pd.DataFrame:
        
        df = df.dropna(subset=['date'])
        df['temp_c'] = df['temp_c'].interpolate()
        df['humidity'] = df['humidity'].fillna(df['humidity'].median())
        df['wind_kmh'] = df['wind_kmh'].fillna(df['wind_kmh'].median())
        df['rain_mm'] = df['rain_mm'].fillna(df['rain_mm'].median())
        return df
    
    def nettoyer(self) -> pd.DataFrame:
        df = self.charger()
        df = self.convertir_types(df)
        df = df.drop_duplicates()
        df = self.nettoyer_valeurs_manquantes(df)
        self.df = df
        return df
    
    def get_statistiques(self) -> dict:
       
        if self.df is None:
            self.nettoyer()
        
        return {
            'nb_lignes': len(self.df),
            'nb_colonnes': len(self.df.columns),
            'date_debut': self.df['date'].min(),
            'date_fin': self.df['date'].max(),
            'villes': self.df['ville'].unique().tolist(),
            'temp_min': self.df['temp_c'].min(),
            'temp_max': self.df['temp_c'].max(),
            'temp_moyenne': self.df['temp_c'].mean(),
            'pluie_total': self.df['rain_mm'].sum(),
        }
    
    def filtrer_par_ville(self, ville: str) -> pd.DataFrame:
        
        if self.df is None:
            self.nettoyer()
        return self.df[self.df['ville'] == ville]
    
    def filtrer_par_periode(self, date_debut: str, date_fin: str) -> pd.DataFrame:
       
        if self.df is None:
            self.nettoyer()
        
        date_debut = pd.to_datetime(date_debut)
        date_fin = pd.to_datetime(date_fin)
        return self.df[(self.df['date'] >= date_debut) & (self.df['date'] <= date_fin)]


def nettoyer():
    meteo = MeteoData()
    return meteo.nettoyer()
