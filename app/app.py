from html import escape

import altair as alt
import streamlit as st

from predict import comparables, estimate_price

NGN_TO_XOF = 0.44  # taux approximatif, mi-décembre 2026
TYPICAL_ERROR = 31.9  # erreur relative médiane sur le test (%)
NUMBERS = list(range(1, 10))

st.set_page_config(page_title="ImmoPrix Nigeria", page_icon="🏠", layout="wide")

st.markdown("""
<style>
.stApp {background: #ffffff; color: #0f172a;}
header[data-testid="stHeader"] {display: none;}
.block-container {padding-top: 8rem; max-width: 1100px;}
h3, p, li, th, td, [data-testid="stWidgetLabel"] p {color: #0f172a !important;}
[data-baseweb="select"] > div, [data-testid="stNumberInput"] input,
[data-testid="stNumberInput"] button {background: #ffffff !important; color: #0f172a !important;}
[data-baseweb="select"] * {color: #0f172a !important;}
[data-baseweb="popover"] ul, [data-baseweb="popover"] li {background: #ffffff !important;}
[data-baseweb="popover"] li:hover {background: #ccfbf1 !important;}
.stButton button, .stDownloadButton button {background: #0f766e; border: 0; font-weight: 700;}
.stButton button p, .stDownloadButton button p {color: white !important;}
.topbar {position: fixed; top: 0; left: 0; right: 0; z-index: 9999;
         background: linear-gradient(120deg, #0f766e, #14b8a6); color: white;
         padding: 14px 24px; text-align: center; box-shadow: 0 4px 12px rgba(0,0,0,.12);}
.topbar .title {font-size: 1.8rem; font-weight: 800;}
.price {background: #ecfdf5; color: #064e3b; border: 2px solid #10b981;
        border-radius: 18px; padding: 22px; text-align: center; margin: 14px 0;}
.price .big {font-size: 2.8rem; font-weight: 800;}
.grid {display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px;}
.card {background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 12px; padding: 12px; color: #0f172a;}
.card small {color: #64748b; display: block;}
.card b {font-size: 1.1rem;}
.note {border-radius: 12px; padding: 12px 16px; margin: 10px 0;}
.warn {background: #fffbeb; border: 1px solid #f59e0b; color: #78350f;}
.info {background: #eff6ff; border: 1px solid #60a5fa; color: #1e3a8a;}
</style>
<div class="topbar">
  <div class="title">🏠 ImmoPrix Nigeria</div>
  <div>Estimez le prix de vente affiché d'un bien immobilier</div>
</div>
""", unsafe_allow_html=True)


def millions(value):
    return f"{value / 1e6:,.1f}".replace(",", " ").replace(".", ",") + " millions"


def cards(items):
    html = "".join(f'<div class="card"><small>{label}</small><b>{escape(str(value))}</b></div>'
                   for label, value in items)
    st.markdown(f'<div class="grid">{html}</div>', unsafe_allow_html=True)


def note(text, kind):
    st.markdown(f'<div class="note {kind}">{text}</div>', unsafe_allow_html=True)


tab_estimate, tab_about = st.tabs(["💰 Estimation", "ℹ️ À propos"])

with tab_estimate:
    st.subheader("📍 Localisation et type")
    col1, col2, col3 = st.columns(3)
    states = sorted(comparables["state"].unique())
    state = col1.selectbox("🗺️ État", states, index=states.index("Lagos"))
    towns = sorted(comparables[comparables["state"] == state]["town"].unique())
    town = col2.selectbox("🏙️ Ville ou quartier", towns,
                          index=towns.index("Lekki") if "Lekki" in towns else 0)
    title = col3.selectbox("🏡 Type de bien", sorted(comparables["title"].unique()))

    st.subheader("🔑 Caractéristiques")
    col1, col2, col3, col4 = st.columns(4)
    bedrooms = col1.selectbox("🛏️ Chambres", NUMBERS, index=3)
    bathrooms = col2.selectbox("🛁 Salles de bain", NUMBERS, index=3)
    toilets = col3.selectbox("🚽 Toilettes", NUMBERS, index=4)
    parking_space = col4.selectbox("🚗 Places de parking", NUMBERS, index=3)

    asked = st.number_input("🏷️ Prix demandé, en millions NGN (facultatif)",
                            min_value=0.0, value=0.0, step=5.0)

    if st.button("💰 Estimer le prix", type="primary", use_container_width=True):
        house = {"bedrooms": bedrooms, "bathrooms": bathrooms, "toilets": toilets,
                 "parking_space": parking_space, "title": title, "town": town, "state": state}
        result = estimate_price(house)
        price = result["price"]
        median = result["similar_median"]
        median_text = millions(median) + " NGN" if median else "aucune"

        st.markdown(f"""
        <div class="price">
          <div>Prix estimé</div>
          <div class="big">{millions(price)} NGN</div>
          <div>environ {millions(price * NGN_TO_XOF)} FCFA</div>
        </div>
        """, unsafe_allow_html=True)

        if asked > 0:
            gap = (asked * 1e6 - price) / price * 100
            position = "au-dessus" if gap > 0 else "en dessous"
            meaning = ("écart dans la marge d'erreur habituelle du modèle"
                       if abs(gap) <= TYPICAL_ERROR
                       else "écart important, à vérifier avec d'autres annonces")
            note(f"🏷️ Le prix demandé est <b>{abs(gap):.0f} % {position}</b> de l'estimation : {meaning}.",
                 "info" if abs(gap) <= TYPICAL_ERROR else "warn")

        st.subheader("📝 Récapitulatif de votre bien")
        cards([("🗺️ État", state), ("🏙️ Ville", town), ("🏡 Type", title),
               ("🛏️ Chambres", bedrooms), ("🛁 Salles de bain", bathrooms),
               ("🚽 Toilettes", toilets), ("🚗 Parking", parking_space),
               ("📊 Annonces comparables", result["similar_count"]),
               ("⚖️ Médiane comparable", median_text)])

        for warning in result["warnings"]:
            note(f"⚠️ {warning}", "warn")

        summary = "\n".join([
            "ImmoPrix Nigeria : récapitulatif",
            f"Bien : {title} à {town} ({state})",
            f"Chambres : {bedrooms}, salles de bain : {bathrooms}, "
            f"toilettes : {toilets}, parking : {parking_space}",
            f"Prix estimé : {millions(price)} NGN",
            f"Médiane comparable : {median_text}",
            "Estimation indicative, non garantie.",
        ])
        st.download_button("⬇️ Télécharger le récapitulatif", summary,
                           file_name="estimation.txt", on_click="ignore")

        town_data = comparables[(comparables["state"] == state)
                                & (comparables["town"] == town)].copy()
        town_data["millions"] = town_data["median"] / 1e6
        st.subheader(f"📈 Prix médian par type à {town} (millions NGN)")
        chart = (alt.Chart(town_data)
                 .mark_bar(color="#0f766e")
                 .encode(x=alt.X("millions:Q", title="millions NGN"),
                         y=alt.Y("title:N", sort="-x", title=None),
                         tooltip=["title", "count", "millions"])
                 .properties(background="#ffffff")
                 .configure_axis(labelColor="#0f172a", titleColor="#0f172a", labelLimit=250))
        st.altair_chart(chart, use_container_width=True, theme=None)

        note(f"ℹ️ Sur le test, une estimation sur deux s'écarte de plus de "
             f"{str(TYPICAL_ERROR).replace('.', ',')} % du prix affiché.", "info")

with tab_about:
    st.subheader("🔬 Méthode")
    st.markdown("Sept modèles comparés par validation croisée sur 10 920 annonces, "
                "puis le meilleur évalué sur 2 731 annonces jamais utilisées.")
    st.subheader("🏆 Comparaison (validation croisée)")
    st.markdown("""
| Modèle | MAE (millions NGN) |
|---|---|
| **XGBoost** | **76,4** |
| Gradient Boosting | 77,5 |
| Random Forest | 78,6 |
| Arbre de décision | 81,4 |
| Lasso | 82,3 |
| Ridge | 82,3 |
| Régression linéaire | 82,3 |
| Référence (médiane) | 129,2 |
""")
    st.markdown("**XGBoost sur le test :** MAE de 76,2 millions NGN et R² de 0,475.")
    st.subheader("⚠️ Limites")
    st.markdown("""
- Prix d'annonces, pas de ventes conclues.
- Ni surface, ni date, ni état du bien.
- Biens chers, Block of Flats et villes rares moins bien estimés.
""")
    st.caption("Projet L3 Big Data, UCAO-UUT.")