import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

from models.meteo_model import BASE_DIR

PLOTS_DIR = BASE_DIR / 'static' / 'plots'


def _sauvegarder(nom: str):
    """Sauvegarde le graphique courant."""
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    plt.savefig(PLOTS_DIR / nom)
    plt.close()


def temperature_par_date(df):
    """Graphique : température par date."""
    plt.figure(figsize=(12, 6))
    plt.plot(df['date'], df['temp_c'], linewidth=2)
    plt.title('Température par date', fontsize=14, fontweight='bold')
    plt.xlabel('Date')
    plt.ylabel('Température (°C)')
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()
    _sauvegarder('temperature.png')


def pluie_par_mois(df):
    """Graphique : précipitations par mois."""
    pluie = df.groupby('mois')['rain_mm'].sum()
    plt.figure(figsize=(10, 6))
    plt.bar(pluie.index, pluie.values, color='steelblue', alpha=0.7)
    plt.title('Pluie par mois', fontsize=14, fontweight='bold')
    plt.xlabel('Mois')
    plt.ylabel('Pluie (mm)')
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    _sauvegarder('pluie.png')


def histogramme_temperatures(df):
    """Graphique : distribution des températures."""
    plt.figure(figsize=(10, 6))
    plt.hist(df['temp_c'], bins=10, color='coral', alpha=0.7, edgecolor='black')
    plt.title('Histogramme des températures', fontsize=14, fontweight='bold')
    plt.xlabel('Température (°C)')
    plt.ylabel('Effectif')
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    _sauvegarder('histogramme.png')


def boxplot_temperatures_par_mois(df):
    """Graphique : box plot température par mois."""
    plt.figure(figsize=(10, 6))
    sns.boxplot(data=df, x='mois', y='temp_c')
    plt.title('Température par mois', fontsize=14, fontweight='bold')
    plt.xlabel('Mois')
    plt.ylabel('Température (°C)')
    plt.grid(True, alpha=0.3, axis='y')
    plt.tight_layout()
    _sauvegarder('boxplot.png')


def heatmap_correlation(df):
    """Graphique : heatmap des corrélations."""
    plt.figure(figsize=(8, 6))
    corr = df[['temp_c', 'humidity', 'wind_kmh', 'rain_mm']].corr()
    sns.heatmap(corr, annot=True, cmap='coolwarm', center=0, 
                square=True, linewidths=1, cbar_kws={"shrink": 0.8})
    plt.title('Corrélation des variables', fontsize=14, fontweight='bold')
    plt.tight_layout()
    _sauvegarder('heatmap.png')


def generer_graphiques(df):
    """Génère tous les graphiques météorologiques."""
    df['mois'] = df['date'].dt.month
    
    temperature_par_date(df)
    pluie_par_mois(df)
    histogramme_temperatures(df)
    boxplot_temperatures_par_mois(df)
    heatmap_correlation(df)
