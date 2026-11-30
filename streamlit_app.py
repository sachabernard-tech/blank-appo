import html

import folium
import pandas as pd
import requests
import streamlit as st
from folium.plugins import AntPath, Fullscreen
from streamlit_folium import st_folium

st.set_page_config(page_title="ROUTE·OPT — Tournées logistiques", page_icon="🚚", layout="wide")

COULEURS = ["#b6ff3a", "#38bdf8", "#ff4d4d", "#f59e0b", "#a78bfa",
            "#f472b6", "#2dd4bf", "#fb923c", "#e2e8f0", "#84cc16"]

ESRI = "https://server.arcgisonline.com/ArcGIS/rest/services"
TUILES_DARK = f"{ESRI}/Canvas/World_Dark_Gray_Base/MapServer/tile/{{z}}/{{y}}/{{x}}"
TUILES_PLAN = f"{ESRI}/World_Street_Map/MapServer/tile/{{z}}/{{y}}/{{x}}"
TUILES_SAT = f"{ESRI}/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}"

MODE_TEST = "Données de test (annexe)"
MODE_OSRM = "OSRM (API routière)"

# ------------------------------------------------------------------
# Style NOX
# ------------------------------------------------------------------
CSS = """
<style>
@import url('https://api.fontshare.com/v2/css?f[]=clash-display@300,400,500,600&f[]=satoshi@300,400,500,700&display=swap');
:root{--bg:#070809;--bg2:#0c0e11;--ink:#eef1f3;--ink72:rgba(238,241,243,.72);--ink52:rgba(238,241,243,.52);--ink34:rgba(238,241,243,.34);--line:rgba(238,241,243,.12);--lsoft:rgba(238,241,243,.07);--accent:#b6ff3a;--ember:#ff4d4d;--nox-display:"Clash Display","Satoshi","Helvetica Neue",sans-serif;--sans:"Satoshi","Helvetica Neue",Arial,sans-serif;}
html, body, .stApp, [data-testid="stAppViewContainer"]{background:radial-gradient(130% 92% at 50% 0%,#0b0f13 0%,#070809 55%,#050609 100%) fixed;color:var(--ink);font-family:var(--sans);font-weight:400;}
[data-testid="stHeader"]{background:transparent;}
#MainMenu, footer{visibility:hidden;}
.block-container{max-width:1500px;padding-top:1.4rem;padding-bottom:3rem;}
::selection{background:var(--accent);color:#0f1a04;}
.brk{color:var(--accent);font-weight:400;}
[data-testid="stSidebar"]{background:var(--bg2);border-right:1px solid var(--line);}
[data-testid="stSidebar"] label, [data-testid="stSidebar"] p{font-family:var(--sans);}
.side-h{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--ink52);margin:26px 0 8px 0;font-weight:500;}
.masthead{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:14px 0 18px 0;border-bottom:1px solid var(--lsoft);}
.mast-logo{display:inline-flex;align-items:center;gap:9px;font-weight:700;font-size:15px;letter-spacing:.34em;}
.mast-logo .dot{width:7px;height:7px;border-radius:50%;background:var(--ember);box-shadow:0 0 10px 1px rgba(255,77,77,.7);animation:pulse 2.6s ease-in-out infinite;}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.35}}
.mast-nav{display:flex;gap:28px;font-size:13px;font-weight:500;color:var(--ink72);}
.mast-r{font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--ink52);}
.hero{position:relative;padding:clamp(48px,9vh,110px) 0 clamp(36px,6vh,70px) 0;overflow:hidden;}
.hero-glow{position:absolute;inset:0;pointer-events:none;background:radial-gradient(56% 60% at 78% 40%,rgba(182,255,58,.12),transparent 64%);}
.eyebrow{font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--ink52);margin:0 0 24px 0;}
.hero-h{position:relative;font-family:var(--nox-display);font-weight:400;font-size:clamp(40px,6.4vw,96px);line-height:.98;letter-spacing:-0.04em;margin:0;color:var(--ink);}
.hero-sub{position:relative;max-width:52ch;margin:26px 0 0 0;font-size:clamp(15px,1.2vw,18px);line-height:1.6;color:var(--ink52);}
.sec-head{display:flex;align-items:baseline;justify-content:space-between;gap:20px;margin:6px 0 22px 0;}
.sec-head h2{margin:0;font-family:var(--nox-display);font-weight:300;font-size:clamp(28px,3.4vw,52px);letter-spacing:-0.03em;color:var(--ink);}
.sec-num{font-size:14px;color:var(--ink52);}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:1px;background:var(--line);border:1px solid var(--line);margin:8px 0 34px 0;}
.kpi{background:var(--bg2);padding:clamp(20px,2.2vw,34px);display:flex;flex-direction:column;gap:12px;min-height:170px;}
.kpi-v{font-family:var(--nox-display);font-weight:300;font-size:clamp(34px,4vw,60px);line-height:1;letter-spacing:-0.03em;color:var(--ink);}
.kpi-v em{font-style:normal;font-size:.38em;color:var(--ink52);margin-left:.2em;}
.kpi p{margin:0;font-size:13px;line-height:1.5;color:var(--ink72);}
.kpi-k{margin-top:auto;font-size:11px;letter-spacing:.12em;text-transform:uppercase;color:var(--accent);}
.route{border:1px solid var(--line);border-left:3px solid var(--c);background:var(--bg2);border-radius:2px;padding:16px 18px;margin-bottom:12px;}
.route-top{display:flex;justify-content:space-between;align-items:baseline;gap:10px;}
.route-i{font-size:12px;letter-spacing:.12em;color:var(--c);font-weight:700;}
.route-m{font-size:12px;letter-spacing:.06em;color:var(--ink72);}
.route-tags{display:flex;flex-wrap:wrap;align-items:center;gap:6px;margin:12px 0 14px 0;}
.route-tags span{font-size:10px;letter-spacing:.1em;text-transform:uppercase;color:var(--ink72);border:1px solid var(--line);border-radius:2px;padding:6px 9px;}
.route-tags i{font-style:normal;color:var(--ink34);font-size:11px;}
.bar{height:3px;background:var(--lsoft);border-radius:2px;overflow:hidden;}
.bar span{display:block;height:100%;background:linear-gradient(90deg,#4c7a12,var(--c));}
.route-f{margin-top:8px;font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--ink52);}
.stTabs [data-baseweb="tab-list"]{gap:30px;border-bottom:1px solid var(--line);}
.stTabs [data-baseweb="tab"]{background:transparent;padding:14px 0;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:var(--ink52);}
.stTabs [aria-selected="true"]{color:var(--ink);}
.stTabs [data-baseweb="tab-highlight"]{background:var(--accent);height:2px;}
.stButton>button{border-radius:4px;border:1px solid var(--line);background:transparent;color:var(--ink);font-weight:500;transition:all .3s;}
.stButton>button:hover{border-color:var(--accent);color:var(--accent);background:rgba(182,255,58,.05);}
.stDownloadButton>button{border-radius:4px;border:none;background:var(--accent);color:#0f1a04;font-weight:700;}
.stDownloadButton>button:hover{filter:brightness(1.08);color:#0f1a04;}
[data-baseweb="input"], [data-baseweb="select"]>div, [data-baseweb="base-input"]{background:var(--bg)!important;border-radius:4px!important;}
iframe[title="streamlit_folium.st_folium"]{border:1px solid var(--line);border-radius:4px;}
.foot{margin-top:60px;padding-top:22px;border-top:1px solid var(--line);display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;font-size:11px;letter-spacing:.05em;color:var(--ink34);}
.foot span.chip{border:1px solid var(--line);border-radius:2px;padding:5px 9px;margin-left:8px;color:var(--ink52);}
@media (max-width:900px){.kpis{grid-template-columns:repeat(2,1fr);}.mast-nav{display:none;}}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


def eyebrow(txt):
    return f'<p class="eyebrow"><span class="brk">[</span> {txt} <span class="brk">]</span></p>'


def section_head(num, title):
    return (f'<div class="sec-head"><h2>{title}</h2>'
            f'<span class="sec-num"><span class="brk">[</span> {num} <span class="brk">]</span></span></div>')


def side_head(num, txt):
    st.markdown(f'<p class="side-h"><span class="brk">[</span> {num} <span class="brk">]</span> {txt}</p>',
                unsafe_allow_html=True)


def fmt(x):
    return f"{x:,.0f}".replace(",", " ")


# ------------------------------------------------------------------
# En-tête
# ------------------------------------------------------------------
st.markdown(
    '<div class="masthead"><div class="mast-logo"><span class="dot"></span>ROUTE·OPT</div>'
    '<div class="mast-nav"><span>Clarke &amp; Wright</span><span>OSRM</span><span>Folium</span></div>'
    '<div class="mast-r">A4.7 — RO / Supply Chain</div></div>'
    '<div class="hero"><div class="hero-glow"></div>'
    + eyebrow("01 — Tournées logistiques")
    + '<h1 class="hero-h">Chaque palette,<br>au bon camion.</h1>'
    '<p class="hero-sub">Un outil d\'aide à la décision qui organise les tournées de livraison '
    'par la méthode des économies de Clarke &amp; Wright : distances routières, capacités '
    'des camions et besoins des clients.</p></div>',
    unsafe_allow_html=True,
)

# ------------------------------------------------------------------
# Données de test (annexe) : distances routières en km
# ------------------------------------------------------------------
DIST_TEST = {
    ("Lyon", "Marseille"): 306, ("Lyon", "Toulouse"): 527, ("Lyon", "Bordeaux"): 461,
    ("Lyon", "Nantes"): 666, ("Lyon", "Strasbourg"): 497, ("Lyon", "Lille"): 683,
    ("Marseille", "Toulouse"): 395, ("Marseille", "Bordeaux"): 594,
    ("Marseille", "Nantes"): 752, ("Marseille", "Strasbourg"): 840,
    ("Marseille", "Lille"): 1040,
    ("Toulouse", "Bordeaux"): 244, ("Toulouse", "Nantes"): 584,
    ("Toulouse", "Strasbourg"): 821, ("Toulouse", "Lille"): 833,
    ("Bordeaux", "Nantes"): 336, ("Bordeaux", "Strasbourg"): 900,
    ("Bordeaux", "Lille"): 780,
    ("Nantes", "Strasbourg"): 820, ("Nantes", "Lille"): 590,
    ("Strasbourg", "Lille"): 500,
}

VILLES_TEST = pd.DataFrame({
    "Ville": ["Lyon", "Marseille", "Toulouse", "Bordeaux", "Nantes", "Strasbourg", "Lille"],
    "Latitude": [45.7640, 43.2965, 43.6047, 44.8378, 47.2184, 48.5734, 50.6292],
    "Longitude": [4.8357, 5.3698, 1.4442, -0.5792, -1.5536, 7.7521, 3.0573],
    "Palettes/jour": [0, 2500, 5000, 1250, 10000, 1250, 5000],
})


# ------------------------------------------------------------------
# Distances
# ------------------------------------------------------------------
@st.cache_data(show_spinner="Calcul des distances (OSRM)...")
def osrm_table(coords):
    """coords : tuple de (lat, lon). Retourne une matrice en km."""
    pts = ";".join(f"{lon},{lat}" for lat, lon in coords)
    url = f"https://router.project-osrm.org/table/v1/driving/{pts}?annotations=distance"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    return [[d / 1000 for d in row] for row in r.json()["distances"]]


@st.cache_data(show_spinner=False)
def osrm_route(coords):
    """Tracé routier réel pour une suite de points (lat, lon)."""
    pts = ";".join(f"{lon},{lat}" for lat, lon in coords)
    url = (f"https://router.project-osrm.org/route/v1/driving/{pts}"
           "?overview=full&geometries=geojson")
    try:
        r = requests.get(url, timeout=30)
        r.raise_for_status()
        return [(lat, lon) for lon, lat in r.json()["routes"][0]["geometry"]["coordinates"]]
    except Exception:
        return list(coords)  # repli : lignes droites


def matrice_distances(noms, coords, mode):
    n = len(noms)
    if mode == MODE_TEST:
        D = [[0.0] * n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if i != j:
                    d = DIST_TEST.get((noms[i], noms[j])) or DIST_TEST.get((noms[j], noms[i]))
                    if d is None:
                        raise ValueError(f"Distance inconnue entre {noms[i]} et {noms[j]} "
                                         "dans l'annexe : passe en mode OSRM.")
                    D[i][j] = d
        return D
    return osrm_table(tuple(coords))


def geocoder(ville):
    r = requests.get("https://nominatim.openstreetmap.org/search",
                     params={"q": ville, "format": "json", "limit": 1},
                     headers={"User-Agent": "projet-ro-streamlit"}, timeout=15)
    res = r.json()
    if not res:
        return None
    return float(res[0]["lat"]), float(res[0]["lon"])


# ------------------------------------------------------------------
# Algorithme de Clarke & Wright (indice 0 = entrepôt)
# ------------------------------------------------------------------
def clarke_wright(D, q, Q):
    n = len(q)
    routes = {i: [i] for i in range(1, n)}
    route_of = {i: i for i in range(1, n)}
    charge = {i: q[i] for i in range(1, n)}

    ecarts = sorted(
        ((D[0][i] + D[0][j] - D[i][j], i, j)
         for i in range(1, n) for j in range(i + 1, n)),
        reverse=True,
    )

    for e, i, j in ecarts:
        if e <= 0:
            break
        ri, rj = route_of[i], route_of[j]
        if ri == rj or charge[ri] + charge[rj] > Q:
            continue
        A, B = routes[ri], routes[rj]
        if A[-1] == i and B[0] == j:
            new = A + B
        elif A[0] == i and B[-1] == j:
            new = B + A
        elif A[-1] == i and B[-1] == j:
            new = A + B[::-1]
        elif A[0] == i and B[0] == j:
            new = A[::-1] + B
        else:
            continue  # i ou j est au milieu d'une tournée
        routes[ri] = new
        charge[ri] += charge[rj]
        for k in B:
            route_of[k] = ri
        del routes[rj], charge[rj]

    return [(r, charge[k]) for k, r in routes.items()]


def distance_tournee(D, r):
    chemin = [0] + r + [0]
    return sum(D[a][b] for a, b in zip(chemin, chemin[1:]))


# ------------------------------------------------------------------
# Sidebar
# ------------------------------------------------------------------
if "villes" not in st.session_state:
    st.session_state.villes = VILLES_TEST.copy()

villes_dispo = st.session_state.villes.dropna()["Ville"].tolist()

if "depot" in st.session_state and st.session_state.depot not in villes_dispo:
    del st.session_state["depot"]

with st.sidebar:
    side_head("01", "Entrepôt central")
    depot_nom = st.selectbox("Ville de l'entrepôt", villes_dispo, key="depot")

    side_head("02", "Camions")
    capacite = st.number_input("Capacité d'un camion (palettes)", min_value=1,
                               value=12000, step=500)

    side_head("03", "Distances")
    mode = st.radio("Source des distances", [MODE_TEST, MODE_OSRM])
    trace_reel = st.checkbox("Tracer les routes réelles (OSRM)", value=False)

    side_head("04", "Ajouter une ville")
    nouvelle_ville = st.text_input("Nom de la ville")
    nouvelles_palettes = st.number_input("Palettes/jour (0 si entrepôt)", min_value=0,
                                         value=1000, step=250)
    if st.button("Ajouter", use_container_width=True):
        pos = geocoder(nouvelle_ville) if nouvelle_ville else None
        if pos is None:
            st.error("Ville introuvable.")
        else:
            st.session_state.villes = pd.concat([
                st.session_state.villes,
                pd.DataFrame([{"Ville": nouvelle_ville, "Latitude": pos[0],
                               "Longitude": pos[1], "Palettes/jour": nouvelles_palettes}]),
            ], ignore_index=True)
            st.rerun()

    side_head("05", "Supprimer des villes")
    a_supprimer = st.multiselect(
        "Villes à supprimer",
        [v for v in villes_dispo if v != depot_nom],
    )
    if st.button("Supprimer", use_container_width=True) and a_supprimer:
        st.session_state.villes = st.session_state.villes[
            ~st.session_state.villes["Ville"].isin(a_supprimer)
        ].reset_index(drop=True)
        st.rerun()

# ------------------------------------------------------------------
# Onglets
# ------------------------------------------------------------------
tab_carte, tab_donnees, tab_ecarts = st.tabs(["Tournées", "Villes & données", "Écartements"])

with tab_donnees:
    st.markdown(section_head("03", "Villes & données"), unsafe_allow_html=True)
    st.caption("L'entrepôt est choisi dans la barre latérale. "
               "Les villes avec 0 palette sont ignorées.")
    st.session_state.villes = st.data_editor(
        st.session_state.villes, num_rows="dynamic", use_container_width=True
    )

villes = st.session_state.villes.dropna().reset_index(drop=True)

# ------------------------------------------------------------------
# Calcul + affichage
# ------------------------------------------------------------------
with tab_carte:
    if depot_nom not in villes["Ville"].values:
        st.info("Choisis un entrepôt dans la barre latérale.")
        st.stop()

    depot = villes[villes["Ville"] == depot_nom].iloc[0]
    clients = villes[(villes["Ville"] != depot_nom)
                     & (villes["Palettes/jour"] > 0)].reset_index(drop=True)

    if clients.empty:
        st.warning("Aucun client à livrer : mets des palettes > 0 à au moins une autre ville.")
        st.stop()

    if (clients["Palettes/jour"] > capacite).any():
        st.error("Un client demande plus que la capacité d'un camion.")
        st.stop()

    noms = [depot_nom] + clients["Ville"].tolist()
    coords = [(depot["Latitude"], depot["Longitude"])] + list(
        zip(clients["Latitude"], clients["Longitude"]))
    demandes = [0] + clients["Palettes/jour"].astype(int).tolist()

    try:
        D = matrice_distances(noms, coords, mode)
    except Exception as e:
        st.error(str(e))
        st.stop()

    tournees = clarke_wright(D, demandes, capacite)

    dist_par_tournee = [distance_tournee(D, r) for r, _ in tournees]
    dist_totale = sum(dist_par_tournee)
    dist_sans_opti = sum(2 * D[0][i] for i in range(1, len(noms)))
    gain = dist_sans_opti - dist_totale
    palettes_total = sum(ch for _, ch in tournees)
    remplissage_moyen = palettes_total / (len(tournees) * capacite)

    # ---- KPI ----
    st.markdown(section_head("02", "Résultats"), unsafe_allow_html=True)
    st.markdown(
        '<div class="kpis">'
        f'<div class="kpi"><div class="kpi-v">{len(tournees)}</div>'
        '<p>Camions nécessaires pour livrer tous les clients.</p><div class="kpi-k">Flotte</div></div>'
        f'<div class="kpi"><div class="kpi-v">{fmt(dist_totale)}<em>km</em></div>'
        f'<p>Soit {fmt(gain)} km de moins qu\'un camion par client.</p>'
        '<div class="kpi-k">Distance totale</div></div>'
        f'<div class="kpi"><div class="kpi-v">{fmt(palettes_total)}</div>'
        '<p>Palettes à livrer chaque jour.</p><div class="kpi-k">Volume</div></div>'
        f'<div class="kpi"><div class="kpi-v">{remplissage_moyen:.0%}</div>'
        '<p>Taux de remplissage moyen des camions.</p><div class="kpi-k">Remplissage</div></div>'
        '</div>',
        unsafe_allow_html=True,
    )

    col_carte, col_res = st.columns([3, 2], gap="large")

    # ---- Détail des tournées ----
    with col_res:
        lignes = []
        for k, (r, ch) in enumerate(tournees):
            couleur = COULEURS[k % len(COULEURS)]
            etapes = [noms[0]] + [noms[i] for i in r] + [noms[0]]
            chips = "<i>→</i>".join(f"<span>{html.escape(n)}</span>" for n in etapes)
            pct = min(100, round(100 * ch / capacite))
            st.markdown(
                f'<div class="route" style="--c:{couleur}">'
                f'<div class="route-top"><span class="route-i">T{k + 1:02d}</span>'
                f'<span class="route-m">{fmt(ch)} palettes · {fmt(dist_par_tournee[k])} km</span></div>'
                f'<div class="route-tags">{chips}</div>'
                f'<div class="bar"><span style="width:{pct}%"></span></div>'
                f'<div class="route-f">Remplissage {pct}%</div></div>',
                unsafe_allow_html=True,
            )
            lignes.append({
                "Tournée": k + 1,
                "Itinéraire": " → ".join(etapes),
                "Charge (palettes)": ch,
                "Remplissage (%)": pct,
                "Distance (km)": round(dist_par_tournee[k]),
            })
        df = pd.DataFrame(lignes)
        st.download_button("Exporter en CSV", df.to_csv(index=False).encode("utf-8"),
                           file_name="tournees.csv", mime="text/csv",
                           use_container_width=True)

    # ---- Carte ----
    with col_carte:
        m = folium.Map(location=[46.6, 2.5], zoom_start=6, tiles=None)
        folium.TileLayer(TUILES_DARK, name="Sombre", attr="Esri").add_to(m)
        folium.TileLayer(TUILES_PLAN, name="Plan", attr="Esri").add_to(m)
        folium.TileLayer(TUILES_SAT, name="Satellite", attr="Esri").add_to(m)
        Fullscreen().add_to(m)

        # Entrepôt
        folium.Marker(
            coords[0],
            tooltip=f"Entrepôt : {noms[0]}",
            icon=folium.DivIcon(
                html=('<div style="width:34px;height:34px;border-radius:50%;background:#070809;'
                      'border:2px solid #b6ff3a;display:flex;align-items:center;justify-content:center;'
                      'box-shadow:0 0 14px rgba(182,255,58,.55);">'
                      '<span style="width:9px;height:9px;border-radius:50%;background:#ff4d4d;'
                      'box-shadow:0 0 10px 2px rgba(255,77,77,.8);"></span></div>'),
                icon_size=(34, 34), icon_anchor=(17, 17),
            ),
        ).add_to(m)

        for k, (r, ch) in enumerate(tournees):
            couleur = COULEURS[k % len(COULEURS)]
            chemin = [coords[0]] + [coords[i] for i in r] + [coords[0]]

            trace = osrm_route(tuple(chemin)) if trace_reel else chemin
            AntPath(trace, color=couleur, weight=5, opacity=0.9, delay=1200,
                    dash_array=[10, 20], pulse_color="#ffffff",
                    tooltip=f"Tournée {k + 1} · {ch} palettes").add_to(m)

            for ordre, i in enumerate(r, 1):
                folium.Marker(
                    coords[i],
                    tooltip=f"{ordre}. {noms[i]} · {demandes[i]} palettes",
                    popup=folium.Popup(
                        f"<b>{html.escape(noms[i])}</b><br>Tournée {k + 1} · arrêt n°{ordre}"
                        f"<br>{demandes[i]} palettes/jour", max_width=220),
                    icon=folium.DivIcon(
                        html=(f'<div style="background:{couleur};color:#0f1a04;border-radius:50%;'
                              'width:28px;height:28px;line-height:28px;text-align:center;'
                              'font-weight:700;border:2px solid #070809;'
                              f'box-shadow:0 0 10px {couleur};">{ordre}</div>'),
                        icon_size=(28, 28), icon_anchor=(14, 14),
                    ),
                ).add_to(m)

        # Légende
        legende = ('<div style="position:fixed;bottom:25px;left:25px;z-index:9999;'
                   'background:rgba(7,8,9,0.88);padding:12px 16px;border-radius:4px;'
                   'border:1px solid rgba(238,241,243,.15);font-size:12px;color:#eef1f3;'
                   'letter-spacing:.04em;">'
                   '<div style="font-size:10px;letter-spacing:.14em;text-transform:uppercase;'
                   'color:rgba(238,241,243,.5);margin-bottom:6px;">Tournées</div>')
        for k, (r, ch) in enumerate(tournees):
            legende += (f'<span style="display:inline-block;width:12px;height:12px;'
                        f'background:{COULEURS[k % len(COULEURS)]};border-radius:2px;'
                        f'margin-right:8px;vertical-align:middle"></span>'
                        f'T{k + 1:02d} · {ch} pal.<br>')
        legende += "</div>"
        m.get_root().html.add_child(folium.Element(legende))

        folium.LayerControl(position="topright").add_to(m)
        m.fit_bounds(coords, padding=(30, 30))
        st_folium(m, use_container_width=True, height=640, returned_objects=[])

# ------------------------------------------------------------------
# Onglet écartements
# ------------------------------------------------------------------
with tab_ecarts:
    st.markdown(section_head("04", "Écartements"), unsafe_allow_html=True)
    st.caption("E(A, B) = d(O, A) + d(O, B) − d(A, B), triés par ordre décroissant. "
               "✅ = les deux villes se suivent dans une tournée finale.")
    retenues = set()
    for r, _ in tournees:
        for a, b in zip(r, r[1:]):
            retenues.add(frozenset((a, b)))
    ec = [{
        "Paire": f"{noms[i]} - {noms[j]}",
        "Écartement": round(D[0][i] + D[0][j] - D[i][j]),
        "Fusion retenue": "✅" if frozenset((i, j)) in retenues else "",
    } for i in range(1, len(noms)) for j in range(i + 1, len(noms))]
    st.dataframe(pd.DataFrame(ec).sort_values("Écartement", ascending=False),
                 hide_index=True, use_container_width=True)

# ------------------------------------------------------------------
# Pied de page
# ------------------------------------------------------------------
st.markdown(
    '<div class="foot"><span>ROUTE·OPT — Projet A4.7 RO / Supply Chain · ICAM</span>'
    '<span>Python<span class="chip">Streamlit</span><span class="chip">Folium</span>'
    '<span class="chip">OSRM</span></span></div>',
    unsafe_allow_html=True,
)