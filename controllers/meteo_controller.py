import pandas as pd
from flask import Blueprint, render_template

from models.graphiques import generer_graphiques
from models.meteo_model import CSV_PATH, fichier_csv_nettoyage

meteo_bp = Blueprint('meteo', __name__)


@meteo_bp.route('/')
def accueil():
    return render_template('index.html')


@meteo_bp.route('/data')
def data():
    df = pd.read_csv(CSV_PATH)
    tableau = df.head(30).to_html(index=False)
    return render_template('data.html', tableau=tableau)


@meteo_bp.route('/clean')
def clean():
    df = fichier_csv_nettoyage()
    tableau = df.to_html(index=False)
    nb_l = len(df)
    debut = df['date'].min()
    fin = df['date'].max()
    villes = df['ville'].unique()
    return render_template('clean.html', tableau=tableau, nb_l=nb_l, debut=debut, fin=fin, villes=villes)


@meteo_bp.route('/dashboard')
def dashboard():
    df = fichier_csv_nettoyage()
    generer_graphiques(df)
    return render_template('dashboard.html')
