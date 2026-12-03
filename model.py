from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns


def nettoyer():
    df = pd.read_csv('data/meteo.csv')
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



def lire_donnees():
    return pd.read_csv('data/meteo.csv')


def filtrer_par_ville(df, ville):
    if ville:
        return df[df['ville'] == ville].copy()
    return df.copy()


def calculer_statistiques(df):
    return {
        'nb_lignes': len(df),
        'debut': df['date'].min().strftime('%d/%m/%Y'),
        'fin': df['date'].max().strftime('%d/%m/%Y'),
        'temperature_moyenne': round(df['temp_c'].mean(), 1),
        'temperature_min': round(df['temp_c'].min(), 1),
        'temperature_max': round(df['temp_c'].max(), 1),
        'humidite_moyenne': round(df['humidity'].mean(), 1),
        'vent_moyen': round(df['wind_kmh'].mean(), 1),
        'pluie_totale': round(df['rain_mm'].sum(), 1)
    }


def interpreter_donnees(df):
    # Ces calculs utilisent uniquement la sélection affichée.
    moyennes = df.groupby(df['date'].dt.to_period('M'))['temp_c'].mean()
    pluie = df.groupby(df['date'].dt.to_period('M'))['rain_mm'].sum()
    ecart_type = df.groupby(df['date'].dt.to_period('M'))['temp_c'].std()
    temperature = df['temp_c'].dropna()
    interpretations = {}

    if not moyennes.dropna().empty:
        mois_chaud = moyennes.idxmax().strftime('%m/%Y')
        interpretations['temperature'] = (
            f"Le mois dont la température moyenne est la plus élevée est {mois_chaud}, "
            f"avec {moyennes.max():.1f} °C."
        )
    else:
        interpretations['temperature'] = "Aucune température exploitable."

    if pluie.max() > 0:
        mois_pluvieux = pluie.idxmax().strftime('%m/%Y')
        interpretations['pluie'] = (
            f"Le cumul de pluie le plus élevé est observé en {mois_pluvieux} : "
            f"{pluie.max():.1f} mm pour la sélection."
        )
    else:
        interpretations['pluie'] = "Aucune pluie positive enregistrée dans la sélection."

    if not temperature.empty:
        interpretations['histogramme'] = (
            f"La moitié des températures se situe en dessous ou au niveau de "
            f"{temperature.median():.1f} °C : c'est la médiane. "
            "Les barres comptent les observations dans chaque intervalle."
        )
    else:
        interpretations['histogramme'] = "Aucune température exploitable."

    if not ecart_type.dropna().empty:
        mois_variable = ecart_type.idxmax().strftime('%m/%Y')
        interpretations['boxplot'] = (
            f"En {mois_variable}, les températures présentent le plus grand écart-type "
            f"({ecart_type.max():.1f} °C). La boîte montre les 50 % centraux des valeurs ; "
            "le trait représente la médiane."
        )
    else:
        interpretations['boxplot'] = "Il faut plusieurs températures par mois pour comparer leur dispersion."

    correlation = df['temp_c'].corr(df['humidity'])
    if pd.isna(correlation):
        interpretations['heatmap'] = "La corrélation température-humidité ne peut pas être calculée avec ces valeurs."
    else:
        if abs(correlation) < 0.3:
            force = 'faible'
        elif abs(correlation) < 0.7:
            force = 'modérée'
        else:
            force = 'forte'
        interpretations['heatmap'] = (
            f"La corrélation entre température et humidité est {force} "
            f"({correlation:.2f}). Une valeur positive indique une variation dans le même sens, "
            "une valeur négative dans des sens opposés. Cela ne prouve pas une cause."
        )
    return interpretations


def generer_graphiques(df, dossier='plots'):
    # La copie évite d'ajouter une colonne au DataFrame reçu.
    df = df.copy()
    df['mois'] = df['date'].dt.strftime('%Y-%m')
    destination = Path('static') / dossier
    destination.mkdir(parents=True, exist_ok=True)
    graphiques = {}
    sns.set_theme(style='whitegrid', palette='colorblind')

    plt.figure(figsize=(10, 4.5))
    for ville in sorted(df['ville'].unique()):
        donnees_ville = df[df['ville'] == ville].sort_values('date')
        plt.plot(donnees_ville['date'], donnees_ville['temp_c'], label=ville, linewidth=1.4)
    plt.title('Évolution des températures')
    plt.xlabel('Date')
    plt.ylabel('Température (°C)')
    plt.legend()
    plt.tight_layout()
    plt.savefig(destination / 'temperature.png', dpi=120)
    plt.close()
    graphiques['temperature'] = f'{dossier}/temperature.png'

    pluie = df.groupby('mois')['rain_mm'].sum()
    plt.figure(figsize=(10, 4.5))
    plt.bar(pluie.index, pluie.values, color='#168b93')
    plt.title('Pluie cumulée par mois')
    plt.xlabel('Mois')
    plt.ylabel('Pluie cumulée (mm)')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(destination / 'pluie.png', dpi=120)
    plt.close()
    graphiques['pluie'] = f'{dossier}/pluie.png'

    plt.figure(figsize=(10, 4.5))
    plt.hist(df['temp_c'].dropna(), bins=10, color='#db9846', edgecolor='white')
    plt.title('Répartition des températures')
    plt.xlabel('Température (°C)')
    plt.ylabel("Nombre d'observations")
    plt.tight_layout()
    plt.savefig(destination / 'histogramme.png', dpi=120)
    plt.close()
    graphiques['histogramme'] = f'{dossier}/histogramme.png'

    plt.figure(figsize=(10, 4.5))
    sns.boxplot(data=df, x='mois', y='temp_c', color='#9bcac8', order=sorted(df['mois'].unique()))
    plt.title('Dispersion des températures par mois')
    plt.xlabel('Mois')
    plt.ylabel('Température (°C)')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(destination / 'boxplot.png', dpi=120)
    plt.close()
    graphiques['boxplot'] = f'{dossier}/boxplot.png'

    plt.figure(figsize=(10, 5))
    corr = df[['temp_c', 'humidity', 'wind_kmh', 'rain_mm']].corr()
    corr = corr.rename(index={'temp_c': 'Température', 'humidity': 'Humidité', 'wind_kmh': 'Vent', 'rain_mm': 'Pluie'},
                       columns={'temp_c': 'Température', 'humidity': 'Humidité', 'wind_kmh': 'Vent', 'rain_mm': 'Pluie'})
    sns.heatmap(corr, annot=True, fmt='.2f', cmap='BrBG', vmin=-1, vmax=1, center=0)
    plt.title('Corrélations entre les mesures')
    plt.tight_layout()
    plt.savefig(destination / 'heatmap.png', dpi=120)
    plt.close()
    graphiques['heatmap'] = f'{dossier}/heatmap.png'
    return graphiques
