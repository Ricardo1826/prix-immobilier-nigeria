from pathlib import Path

import joblib
import pandas as pd

artifact = joblib.load(Path(__file__).parent / "model.joblib")
comparables = artifact["comparables"]

count_cols = ["bedrooms", "bathrooms", "toilets", "parking_space"]


def estimate_price(house):
    for col in count_cols:
        value = house.get(col)
        if not isinstance(value, int) or not 1 <= value <= 9:
            raise ValueError(f"{col} doit être un entier entre 1 et 9.")

    same_town = comparables[(comparables["state"] == house.get("state"))
                            & (comparables["town"] == house.get("town"))]
    if same_town.empty:
        raise ValueError("Cette ville n'est pas connue pour cet État.")
    if house.get("title") not in set(comparables["title"]):
        raise ValueError("Type de bien inconnu.")

    price = float(10 ** artifact["pipeline"].predict(pd.DataFrame([house]))[0])

    similar = same_town[same_town["title"] == house["title"]]
    similar_count = int(similar["count"].sum())

    warnings = []
    if similar_count < 10:
        warnings.append(f"Peu d'annonces comparables ({similar_count}) : estimation fragile.")
    if price > 200_000_000:
        warnings.append("Bien cher : le modèle se trompe davantage dans cette zone de prix.")
    if house["title"] == "Block of Flats":
        warnings.append("Les Block of Flats sont les biens les moins bien estimés.")

    return {
        "price": price,
        "similar_count": similar_count,
        "similar_median": float(similar["median"].iloc[0]) if similar_count else None,
        "warnings": warnings,
    }


if __name__ == "__main__":
    example = {"bedrooms": 4, "bathrooms": 4, "toilets": 5, "parking_space": 4,
               "title": "Detached Duplex", "town": "Lekki", "state": "Lagos"}
    print(estimate_price(example))