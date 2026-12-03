from flask import Flask , render_template
import pandas as pd 
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns 

app = Flask(__name__)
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


@app.route('/')
def accueil():
    return render_template('index.html')

@app.route('/data')
def data():
    df = pd.read_csv('data/meteo.csv')
    tableau = df.head(30).to_html(index=False)
    return render_template('data.html', tableau=tableau)
@app.route("/clean")
def clean():
    df = nettoyer()
    tableau = df.to_html(index = False)
    nb_l = len(df)
    debut = df['date'].min()
    fin = df['date'].max() 
    villes = df['ville'].unique()
    return render_template("clean.html",tableau=tableau,nb_l=nb_l,debut=debut,fin=fin,villes=villes)

@app.route('/dashboard')
def dashboard():
    df = nettoyer()
    df['mois'] = df['date'].dt.month

    plt.figure()
    plt.plot(df['date'], df['temp_c'])
    plt.title('temperature par date')
    plt.xlabel('date')
    plt.ylabel('temperature')
    plt.savefig('static/plots/temperature.png')
    plt.close()

    pluie = df.groupby('mois')['rain_mm'].sum()
    plt.figure()
    plt.bar(pluie.index, pluie.values)
    plt.title('Pluie par mois')
    plt.savefig('static/plots/pluie.png')
    plt.close()

    plt.figure()
    plt.hist(df['temp_c'], bins=10)
    plt.title('histogramme des temperatures')
    plt.xlabel('temperature (C)')
    plt.ylabel('effectif')
    plt.savefig('static/plots/histogramme.png')
    plt.close()

    plt.figure()
    sns.boxplot(data=df, x='mois', y='temp_c')
    plt.title('temperature par mois')
    plt.savefig('static/plots/boxplot.png')
    plt.close()

    plt.figure()
    corr = df[['temp_c', 'humidity', 'wind_kmh', 'rain_mm']].corr()
    sns.heatmap(corr, annot=True)
    plt.title('correlation')
    plt.savefig('static/plots/heatmap.png')
    plt.close()
    return render_template('dashboard.html')

if __name__ == '__main__':
 app.run(debug=True)
