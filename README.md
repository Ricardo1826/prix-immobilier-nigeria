# 🏠 ImmoPrix Nigeria

Comparaison de sept modèles de régression pour estimer le **prix de vente affiché** d'un bien immobilier au Nigeria, et application web qui utilise le meilleur d'entre eux (XGBoost).

## Aperçu

![Page d'accueil](figures/app_home.png)

![Résultat d'une estimation](figures/app_result.png)

## Fonctionnalités

- Estimation en nairas, avec un équivalent approximatif en FCFA.
- Comparaison avec un prix demandé par un vendeur.
- Prix habituel des biens du même type dans la ville.
- Suggestions d'autres quartiers du même État selon le budget.
- Avertissements quand l'estimation est fragile.
- Récapitulatif téléchargeable.

## Lancer avec Docker

Il suffit d'avoir Docker démarré :

```bash
docker run --rm -p 8501:8501 richardgnalou23/immoprix:1.1
```

Ouvrir ensuite http://localhost:8501. Arrêt avec `Ctrl + C`.

Pour garder un conteneur permanent :

```bash
docker run -d --name immoprix --restart unless-stopped -p 8501:8501 richardgnalou23/immoprix:1.1
docker stop immoprix
docker start immoprix
```

Image : https://hub.docker.com/r/richardgnalou23/immoprix

## Lancer sans Docker

Avec Python 3.10 :

```bash
git clone https://github.com/Ricardo1826/prix-immobilier-nigeria.git
cd prix-immobilier-nigeria
pip install -r app/requirements.txt
streamlit run app/app.py
```

Tests :

```bash
pip install pytest
python -m pytest app
```

## Démarche

| Notebook | Contenu |
|---|---|
| `01_exploration_preparation` | Exploration, nettoyage et séparation des données |
| `02_modelisation` | Comparaison des modèles et sauvegarde du meilleur |
| `03_analyse_erreurs` | Erreurs et importance des variables |
| `04_etude_des_modeles` | Ce que chaque modèle a appris |

Nettoyage : de 24 326 annonces à 13 651, après suppression des doublons, correction des États et filtre des prix (5 millions à 5 milliards NGN). Séparation : 80 % pour l'apprentissage, 20 % pour le test.

## Résultats

| Modèle | MAE en validation croisée (millions NGN) |
|---|---|
| **XGBoost** | **76,4** |
| Gradient Boosting | 77,5 |
| Random Forest | 78,6 |
| Arbre de décision | 81,4 |
| Lasso | 82,3 |
| Ridge | 82,3 |
| Régression linéaire | 82,3 |
| Référence (médiane) | 129,2 |

**XGBoost sur le test :** MAE de 76,2 millions NGN, RMSE de 214,0 millions, R² de 0,475, erreur relative médiane de 31,9 %.

![Comparaison des modèles](figures/model_comparison.png)

![Prix prédits et prix affichés](figures/predicted_vs_actual.png)

![Importance des variables](figures/feature_importance.png)

## Structure

```
app/         application Streamlit, modèle, tests, Dockerfile
notebooks/   analyses
figures/     graphiques et captures
data/        données (non publiées sur GitHub)
```

## Données

[Nigeria Houses and Prices Dataset](https://www.kaggle.com/datasets/abdullahiyunus/nigeria-houses-and-prices-dataset) (Kaggle). Pour relancer les notebooks, placer `nigeria_houses_data.csv` dans `data/`, installer aussi `jupyter`, `matplotlib` et `seaborn`, puis exécuter les notebooks dans l'ordre.

## Limites

- Prix d'annonces, pas de ventes conclues.
- Ni surface, ni date, ni état du bien.
- Biens chers, `Block of Flats` et villes rares moins bien estimés.
- Estimation indicative uniquement.

## Auteur

Richard GNALOU, L3 Big Data, UCAO-UUT, 2026.