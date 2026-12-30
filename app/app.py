from html import escape

import streamlit as st

from predict import comparables, estimate_price

NGN_TO_XOF = 0.44  # taux approximatif, mi-décembre 2026
TYPICAL_ERROR = 31.9  # erreur relative médiane sur le test (%)
NUMBERS = list(range(1, 10))

st.set_page_config(page_title="ImmoPrix Nigeria", page_icon="🏠", layout="wide")
page = st.query_params.get("page", "estimation")

st.markdown("""
<style>
.stApp {background: #ffffff; color: #0f172a; overflow-x: hidden;}
header[data-testid="stHeader"] {display: none;}
.block-container {padding-top: 10rem; padding-bottom: 0 !important; max-width: 1050px;}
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
         padding: 12px 24px; text-align: center; box-shadow: 0 4px 12px rgba(0,0,0,.12);}
.topbar .title {font-size: 1.8rem; font-weight: 800;}
.nav a {display: inline-block; margin: 8px 6px 0; padding: 4px 18px; border-radius: 20px;
        color: white !important; text-decoration: none; border: 1px solid rgba(255,255,255,.6);}
.nav a.active {background: white; color: #0f766e !important; font-weight: 700;}
.price {background: #ecfdf5; color: #064e3b; border: 2px solid #10b981;
        border-radius: 18px; padding: 24px; text-align: center; margin: 18px 0;}
.price .big {font-size: 3rem; font-weight: 800;}
.grid {display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px;}
.card {background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 14px; padding: 14px; color: #0f172a;}
.card small {color: #64748b; display: block;}
.card b {font-size: 1.15rem;}
.box {border-radius: 14px; padding: 14px 18px; margin: 14px 0;}
.blue {background: #eff6ff; border: 1px solid #60a5fa; color: #1e3a8a;}
.orange {background: #fffbeb; border: 1px solid #f59e0b; color: #78350f;}
.footer {width: 100vw; margin-left: calc(50% - 50vw); margin-top: 50px; padding: 26px 0;
         background: linear-gradient(120deg, #0f766e, #14b8a6); color: white; text-align: center;}
.footer a {color: white !important; margin: 0 10px; font-weight: 700;}
/* barre de défilement masquée : le défilement reste possible */
html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {scrollbar-width: none;}
html::-webkit-scrollbar, body::-webkit-scrollbar, [data-testid="stAppViewContainer"]::-webkit-scrollbar,
[data-testid="stMain"]::-webkit-scrollbar {display: none;}
.intro {background: #f0fdfa; border: 1px solid #99f6e4; border-radius: 16px; padding: 18px 22px;
        margin-bottom: 18px; color: #134e4a;}
.intro b {font-size: 1.15rem;}
</style>
""", unsafe_allow_html=True)


def link(name, label):
    active = "active" if page == name else ""
    return f'<a class="{active}" href="?page={name}" target="_self">{label}</a>'


st.markdown(f"""
<div class="topbar">
  <div class="title">🏠 ImmoPrix Nigeria</div>
  <div class="nav">{link("estimation", "💰 Estimation")}{link("apropos", "ℹ️ À propos")}</div>
</div>
""", unsafe_allow_html=True)


def millions(value):
    return f"{value / 1e6:,.1f}".replace(",", " ").replace(".", ",") + " millions"


def cards(items):
    html = "".join(f'<div class="card"><small>{label}</small><b>{escape(str(value))}</b></div>'
                   for label, value in items)
    st.markdown(f'<div class="grid">{html}</div>', unsafe_allow_html=True)


def box(html, color):
    st.markdown(f'<div class="box {color}">{html}</div>', unsafe_allow_html=True)


def recommend(state, town, title, budget):
    """Autres villes du même État où ce type de bien est affiché sous le budget."""
    found = comparables[(comparables["state"] == state) & (comparables["title"] == title)
                        & (comparables["town"] != town) & (comparables["count"] >= 10)
                        & (comparables["median"] <= budget)]
    return found.sort_values("median", ascending=False).head(3)


def show_estimation():
    st.markdown("""
    <div class="intro">
      <b>Bienvenue sur ImmoPrix Nigeria 👋</b><br>
      Ce site estime le prix de vente affiché d'un logement au Nigeria à partir de sa localisation,
      de son type et de ses pièces. Il aide un acheteur à vérifier un prix demandé et un vendeur à
      situer le sien. L'estimation est calculée par un modèle de machine learning (XGBoost) entraîné
      sur des annonces immobilières : elle reste indicative.
      <br><br>1️⃣ Choisissez le lieu et le type &nbsp; 2️⃣ Indiquez les pièces &nbsp; 3️⃣ Cliquez sur « Estimer le prix »
    </div>
    """, unsafe_allow_html=True)
    st.subheader("📍 Où se trouve le bien ?")
    col1, col2, col3 = st.columns(3)
    states = sorted(comparables["state"].unique())
    state = col1.selectbox("🗺️ État", states, index=states.index("Lagos"))
    towns = sorted(comparables[comparables["state"] == state]["town"].unique())
    town = col2.selectbox("🏙️ Ville ou quartier", towns,
                          index=towns.index("Lekki") if "Lekki" in towns else 0)
    title = col3.selectbox("🏡 Type de bien", sorted(comparables["title"].unique()))

    st.subheader("🔑 Que contient-il ?")
    col1, col2, col3, col4 = st.columns(4)
    bedrooms = col1.selectbox("🛏️ Chambres", NUMBERS, index=3)
    bathrooms = col2.selectbox("🛁 Salles de bain", NUMBERS, index=3)
    toilets = col3.selectbox("🚽 Toilettes", NUMBERS, index=4)
    parking_space = col4.selectbox("🚗 Places de parking", NUMBERS, index=3)

    asked = st.number_input("🏷️ Le vendeur demande combien ? (en millions NGN, facultatif)",
                            min_value=0.0, value=0.0, step=5.0)

    if not st.button("💰 Estimer le prix", type="primary", use_container_width=True):
        return

    house = {"bedrooms": bedrooms, "bathrooms": bathrooms, "toilets": toilets,
             "parking_space": parking_space, "title": title, "town": town, "state": state}
    result = estimate_price(house)
    price = result["price"]
    median = result["similar_median"]
    count = result["similar_count"]
    median_text = millions(median) + " NGN" if median else "pas d'annonce"

    st.markdown(f"""
    <div class="price">
      <div>Prix estimé pour votre bien</div>
      <div class="big">{millions(price)} NGN</div>
      <div>soit environ {millions(price * NGN_TO_XOF)} FCFA</div>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("⚖️ En résumé")
    lines = [f"Notre estimation pour <b>votre bien</b> : <b>{millions(price)} NGN</b>."]
    if median:
        lines.append(f"À {town}, un bien de type {title} est habituellement affiché à "
                     f"<b>{millions(median)} NGN</b> ({count} annonces, toutes tailles confondues).")
    if asked > 0:
        gap = (asked * 1e6 - price) / price * 100
        position = "plus cher" if gap > 0 else "moins cher"
        verdict = ("C'est un écart habituel pour ce modèle." if abs(gap) <= TYPICAL_ERROR
                   else "L'écart est grand : vérifiez avant d'accepter.")
        lines.append(f"Le vendeur demande <b>{millions(asked * 1e6)} NGN</b>, soit "
                     f"<b>{abs(gap):.0f} % {position}</b> que notre estimation. {verdict}")
    box("<br><br>".join(lines), "blue")

    budget = asked * 1e6 if asked > 0 else price
    st.subheader("💡 D'autres quartiers à regarder")
    st.write(f"Votre budget : **{millions(budget)} NGN**. Voici où, dans l'État de {state}, "
             f"un bien de type {title} coûte habituellement moins que ce montant.")
    found = recommend(state, town, title, budget)
    if found.empty:
        st.write("Aucun autre quartier avec assez d'annonces ne correspond à ce budget.")
    else:
        for _, row in found.iterrows():
            box(f"🏙️ <b>{row['town']}</b> : habituellement {millions(row['median'])} NGN, "
                f"soit {millions(budget - row['median'])} NGN de moins que votre budget "
                f"(d'après {row['count']} annonces).", "blue")
        st.caption("Ce sont des idées de quartiers, pas des maisons précises à vendre.")

    points = ["C'est une <b>estimation</b>, pas un prix garanti.",
              "Une fois sur deux, elle s'écarte de plus de 32 % du prix affiché."]
    points += result["warnings"]
    box("<b>⚠️ À savoir</b><br>" + "<br>".join(f"• {p}" for p in points), "orange")

    st.subheader("📝 Récapitulatif")
    cards([("💰 Prix estimé", millions(price) + " NGN"),
           ("💱 En FCFA", millions(price * NGN_TO_XOF)),
           ("🗺️ État", state), ("🏙️ Ville", town), ("🏡 Type", title),
           ("🛏️ Chambres", bedrooms), ("🛁 Salles de bain", bathrooms),
           ("🚽 Toilettes", toilets), ("🚗 Parking", parking_space)])

    summary = "\n".join([
        "ImmoPrix Nigeria : récapitulatif",
        f"Bien : {title} à {town} ({state})",
        f"Chambres : {bedrooms}, salles de bain : {bathrooms}, "
        f"toilettes : {toilets}, parking : {parking_space}",
        f"Prix estimé : {millions(price)} NGN ({millions(price * NGN_TO_XOF)} FCFA)",
        f"Prix habituel pour ce type dans la ville : {median_text}",
        "Estimation indicative, non garantie.",
    ])
    st.write("")
    st.download_button("⬇️ Télécharger le récapitulatif", summary,
                       file_name="estimation.txt", on_click="ignore")


def show_about():
    st.subheader("🔬 Méthode")
    st.markdown("Sept modèles comparés par validation croisée sur 10 920 annonces, "
                "puis le meilleur évalué sur 2 731 annonces jamais utilisées.")
    st.subheader("🏆 Comparaison (plus l'erreur est basse, mieux c'est)")
    st.markdown("""
| Modèle | Erreur moyenne (millions NGN) |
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
    st.markdown("**XGBoost sur le test :** erreur moyenne de 76,2 millions NGN et R² de 0,475.")
    st.subheader("⚠️ Limites")
    st.markdown("""
- Prix d'annonces, pas de ventes conclues.
- Ni surface, ni date, ni état du bien.
- Biens chers, Block of Flats et villes rares moins bien estimés.
""")


if page == "apropos":
    show_about()
else:
    show_estimation()

st.markdown("""
<div class="footer">
  <b>🏠 ImmoPrix Nigeria</b><br>
  <a href="?page=estimation" target="_self">Estimation</a>
  <a href="?page=apropos" target="_self">À propos</a>
  <a href="https://github.com/Ricardo1826/prix-immobilier-nigeria">GitHub</a><br>
  Projet de Richard GNALOU · L3 Big Data · UCAO-UUT · 2026
</div>
""", unsafe_allow_html=True)