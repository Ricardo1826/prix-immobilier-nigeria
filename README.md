# ImmoPrix Nigeria

Comparaison de sept modèles de régression pour estimer le prix de vente affiché d'un bien immobilier au Nigeria, avec une application Streamlit.

## Lancer l'application avec Docker

Démarrer Docker, puis exécuter :

```bash
docker run --rm -p 8501:8501 richardgnalou23/immoprix:1.1
```

Ouvrir ensuite http://localhost:8501. Arrêt avec `Ctrl + C`.

Image : https://hub.docker.com/r/richardgnalou23/immoprix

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

XGBoost sur le test : MAE de 76,2 millions NGN, R² de 0,475, erreur relative médiane de 31,9 %.

![Comparaison des modèles](figures/model_comparison.png)

## Contenu du projet

- `notebooks/` : exploration, modélisation et analyse des erreurs.
- `app/` : application, modèle, tests et Dockerfile.
- `figures/` : graphiques.

## Données

[Nigeria Houses and Prices Dataset](https://www.kaggle.com/datasets/abdullahiyunus/nigeria-houses-and-prices-dataset) (Kaggle). Pour relancer les notebooks, placer `nigeria_houses_data.csv` dans `data/`.

## Limites

- Prix d'annonces, pas de ventes conclues.
- Ni surface, ni date, ni état du bien.
- Biens chers, `Block of Flats` et villes rares moins bien estimés.
- Estimation indicative uniquement.

## Auteur

Richard GNALOU, L3 Big Data, UCAO-UUT.