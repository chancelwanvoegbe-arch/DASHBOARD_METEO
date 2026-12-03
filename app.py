from time import time_ns
from flask import Flask, render_template, request
from model import (nettoyer, lire_donnees, generer_graphiques,
                   filtrer_par_ville, calculer_statistiques, interpreter_donnees)

app = Flask(__name__)


@app.route('/')
def accueil():
    return render_template('index.html')


@app.route('/data')
def data():
    df = lire_donnees()
    tableau = df.head(30).to_html(index=False)
    return render_template('data.html', tableau=tableau)


@app.route('/clean')
def clean():
    df = nettoyer()
    tableau = df.to_html(index=False)
    nb_l = len(df)
    debut = df['date'].min()
    fin = df['date'].max()
    villes = df['ville'].unique()

    return render_template("clean.html",
                           tableau=tableau,
                           nb_l=nb_l,
                           debut=debut,
                           fin=fin,
                           villes=villes)


@app.route('/dashboard')
def dashboard():
    df = nettoyer()
    villes = sorted(df['ville'].dropna().unique())
    ville = request.args.get('ville', '')
    erreur = None
    if ville and ville not in villes:
        erreur = "Cette ville n'existe pas dans les données. Choisis une ville de la liste."
    if df.empty or erreur:
        return render_template('dashboard.html', villes=villes, ville=ville,
                               erreur=erreur, statistiques=None), 400 if erreur else 200

    donnees = filtrer_par_ville(df, ville)
    statistiques = calculer_statistiques(donnees)
    interpretations = interpreter_donnees(donnees)
    # Un dossier par sélection évite qu'une ville remplace les images d'une autre.
    dossier = 'plots/toutes'
    if ville:
        dossier = f'plots/ville_{villes.index(ville)}'
    graphiques = generer_graphiques(donnees, dossier)
    return render_template('dashboard.html', villes=villes, ville=ville,
                           statistiques=statistiques, interpretations=interpretations,
                           graphiques=graphiques, version=time_ns(), erreur=None)


if __name__ == '__main__':
    app.run(debug=True)
