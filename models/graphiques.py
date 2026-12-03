import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

from models.meteo_model import BASE_DIR

PLOTS_DIR = BASE_DIR / 'static' / 'plots'


def generer_graphiques(df):
    PLOTS_DIR.mkdir(parents=True, exist_ok=True)
    df['mois'] = df['date'].dt.month

    plt.figure()
    plt.plot(df['date'], df['temp_c'])
    plt.title('temperature par date')
    plt.xlabel('date')
    plt.ylabel('temperature')
    plt.savefig(PLOTS_DIR / 'temperature.png')
    plt.close()

    pluie = df.groupby('mois')['rain_mm'].sum()
    plt.figure()
    plt.bar(pluie.index, pluie.values)
    plt.title('Pluie par mois')
    plt.savefig(PLOTS_DIR / 'pluie.png')
    plt.close()

    plt.figure()
    plt.hist(df['temp_c'], bins=10)
    plt.title('histogramme des temperatures')
    plt.xlabel('temperature (C)')
    plt.ylabel('effectif')
    plt.savefig(PLOTS_DIR / 'histogramme.png')
    plt.close()

    plt.figure()
    sns.boxplot(data=df, x='mois', y='temp_c')
    plt.title('temperature par mois')
    plt.savefig(PLOTS_DIR / 'boxplot.png')
    plt.close()

    plt.figure()
    corr = df[['temp_c', 'humidity', 'wind_kmh', 'rain_mm']].corr()
    sns.heatmap(corr, annot=True)
    plt.title('correlation')
    plt.savefig(PLOTS_DIR / 'heatmap.png')
    plt.close()
