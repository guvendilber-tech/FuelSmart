import streamlit as st
from streamlit_autorefresh import st_autorefresh
import pandas as pd
import database
import tankerkonig

from datetime import datetime
from pathlib import Path
from html import escape
from urllib.parse import quote
from PIL import Image
from streamlit_js_eval import get_geolocation



# ==========================================
# SEITENEINSTELLUNGEN
# ==========================================

ICON_PATH = Path(__file__).with_name("fuelsmart_icon.png")

if ICON_PATH.is_file():
    try:
        app_icon = Image.open(ICON_PATH).convert("RGBA")
    except Exception:
        app_icon = "⛽"
else:
    app_icon = "⛽"

st.set_page_config(
    page_title="FuelSmart",
    page_icon="static/apple-touch-icon.png",
    layout="wide"
)


refresh_count = st_autorefresh(
    interval=5 * 60 * 1000,
    key="fuelsmart_auto_refresh"
)

database.init_db()


# ==========================================
# DESIGN
# ==========================================

st.markdown("""
<style>

:root {
    --navy: #102B46;
    --navy-dark: #0B2137;
    --turquoise: #16B8B3;
    --background: #F4F7FA;
    --border: #E2EAF0;
    --muted: #718497;
}

.stApp {
    background: var(--background);
}

.block-container {
    max-width: 1280px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

section[data-testid="stSidebar"] {
    background: var(--navy-dark) !important;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label {
    color: #FFFFFF !important;
}

section[data-testid="stSidebar"] [role="radiogroup"] label {
    padding: 9px 10px;
    border-radius: 9px;
}

section[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: #193D59;
}

section[data-testid="stSidebar"] .stButton button {
    background: var(--turquoise) !important;
    color: white !important;
    border: none !important;
    border-radius: 9px !important;
    width: 100%;
    font-weight: 600;
}

section[data-testid="stSidebar"] .stButton button p {
    color: white !important;
}

section[data-testid="stMain"] h1,
section[data-testid="stMain"] h2,
section[data-testid="stMain"] h3 {
    color: var(--navy);
    letter-spacing: -0.025em;
}

section[data-testid="stMain"] h1 {
    font-size: 2rem;
    font-weight: 750;
}

section[data-testid="stMain"] h2 {
    font-size: 1.45rem;
}

section[data-testid="stMain"] h3 {
    font-size: 1.12rem;
}

.fs-hero {
    background: var(--navy);
    padding: 32px 35px;
    border-radius: 17px;
    margin-bottom: 22px;
}

.fs-hero h1 {
    color: white !important;
    font-size: clamp(2rem, 4vw, 2.7rem) !important;
    line-height: 1.2;
    margin: 12px 0;
}

.fs-hero p {
    color: #C6D7E4 !important;
    font-size: 1rem;
    line-height: 1.65;
    max-width: 650px;
}

.fs-eyebrow {
    color: #55DCD4;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: 0.12em;
}

.fs-tag {
    display: inline-block;
    margin-top: 13px;
    padding: 8px 13px;
    border-radius: 8px;
    background: #21435A;
    color: #D4F9F6;
    font-size: 0.84rem;
}

.fs-info {
    background: white;
    border: 1px solid var(--border);
    border-radius: 13px;
    padding: 19px 22px;
    margin-bottom: 18px;
}

.fs-info-title {
    color: var(--navy);
    font-size: 0.92rem;
    font-weight: 700;
    margin-bottom: 5px;
}

.fs-info-text {
    color: #657C90;
    font-size: 0.87rem;
    line-height: 1.6;
}

div[data-testid="stMetric"] {
    background: white;
    border: 1px solid var(--border);
    border-radius: 13px;
    padding: 20px;
    box-shadow: 0 2px 8px rgba(16, 43, 70, 0.035);
}

div[data-testid="stMetricValue"] {
    color: var(--navy) !important;
    font-weight: 750;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 13px;
}

section[data-testid="stMain"] .stButton button {
    border-radius: 9px;
    font-weight: 600;
}

section[data-testid="stMain"] .stButton button[kind="primary"] {
    background: var(--turquoise);
    border-color: var(--turquoise);
    color: white;
}

div[data-testid="stLinkButton"] a {
    background: #E5F6F5 !important;
    color: #087F7A !important;
    border: 1px solid #BCE9E5 !important;
    border-radius: 9px !important;
    font-weight: 650 !important;
}

div[data-testid="stLinkButton"] a:hover {
    background: #D1F1EE !important;
}

input {
    border-radius: 8px !important;
}

hr {
    border-color: var(--border);
}

.fs-station {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 18px;
    background: white;
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 17px 20px;
    margin-bottom: 10px;
}

.fs-station-left {
    min-width: 0;
}

.fs-station-name {
    font-size: 0.96rem;
    font-weight: 700;
    color: var(--navy);
    overflow-wrap: anywhere;
}

.fs-station-detail {
    font-size: 0.82rem;
    color: var(--muted);
    margin-top: 5px;
}

.fs-station-price {
    font-size: 1.23rem;
    font-weight: 750;
    color: var(--navy);
    white-space: nowrap;
    text-align: right;
}

.fs-station-unit {
    font-size: 0.73rem;
    color: var(--muted);
    text-align: right;
}

@media (max-width: 768px) {
    .block-container {
        padding-top: 1rem;
    }

    .fs-hero {
        padding: 23px 20px;
        border-radius: 14px;
    }

    .fs-hero h1 {
        font-size: 2rem !important;
    }

    div[data-testid="stMetric"] {
        padding: 14px;
    }

    .fs-station {
        padding: 14px;
        gap: 10px;
    }

    .fs-station-price {
        font-size: 1.05rem;
    }
}


/* Streamlit-Footer ausblenden */
footer {
    visibility: hidden !important;
}

[data-testid="stDecoration"] {
    display: none !important;
}

#MainMenu {
    visibility: hidden !important;
}

/* Streamlit-Footer ausblenden */
footer {
    visibility: hidden !important;
}

.stApp footer {
    display: none !important;
}

[data-testid="stFooter"] {
    display: none !important;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# HILFSFUNKTIONEN
# ==========================================

def gueltiger_preis(preis):
    return (
        isinstance(preis, (int, float))
        and not isinstance(preis, bool)
        and pd.notna(preis)
        and preis > 0
    )


def preis_text(preis):
    if gueltiger_preis(preis):
        return f"{preis:.3f} €"
    return "Nicht verfügbar"


def adresse_api(t):
    strasse = " ".join(
        str(x).strip()
        for x in [
            t.get("street") or "",
            t.get("houseNumber") or ""
        ]
        if str(x).strip()
    )

    ort = str(t.get("place") or "").strip()

    return ", ".join(
        x for x in [strasse, ort] if x
    )


def abschnitt(titel, beschreibung=None):
    st.subheader(titel)

    if beschreibung:
        st.caption(beschreibung)


# ==========================================
# GOOGLE-MAPS-NAVIGATION
# ==========================================

def google_maps_route(t):
    lat = t.get("lat")
    lng = t.get("lng")

    if (
        isinstance(lat, (int, float))
        and isinstance(lng, (int, float))
        and pd.notna(lat)
        and pd.notna(lng)
        and -90 <= lat <= 90
        and -180 <= lng <= 180
    ):
        ziel = f"{lat},{lng}"
    else:
        ziel = adresse_api(t)

        if not ziel:
            return None

    return (
        "https://www.google.com/maps/dir/?api=1"
        f"&destination={quote(ziel, safe=',')}"
        "&travelmode=driving"
    )


def google_maps_route_eigen(t):
    name = str(t.get("name") or "").strip()
    ort = str(t.get("ort") or "").strip()

    ziel = ", ".join(
        x for x in [name, ort] if x
    )

    if not ziel:
        return None

    return (
        "https://www.google.com/maps/dir/?api=1"
        f"&destination={quote(ziel, safe=',')}"
        "&travelmode=driving"
    )


def route_button(t, text="🧭 Route starten"):
    url = google_maps_route(t)

    if url:
        st.link_button(
            text,
            url,
            use_container_width=True
        )
    else:
        st.caption("Keine Navigationsdaten verfügbar")


def route_button_eigen(t):
    url = google_maps_route_eigen(t)

    if url:
        st.link_button(
            "🧭 Route starten",
            url,
            use_container_width=True
        )


def station_karte(t, nummer=None):
    name = escape(str(t.get("name") or "Tankstelle"))
    ort = escape(str(t.get("place") or "Ort unbekannt"))
    preis = escape(preis_text(t.get("price")))

    entfernung = t.get("dist")

    if isinstance(entfernung, (int, float)):
        detail = f"{ort} · {entfernung:.1f} km"
    else:
        detail = ort

    if nummer is not None:
        name = f"{nummer}. {name}"

    st.markdown(
        '<div class="fs-station">'
        '<div class="fs-station-left">'
        f'<div class="fs-station-name">{name}</div>'
        f'<div class="fs-station-detail">{escape(detail)}</div>'
        '</div>'
        '<div>'
        f'<div class="fs-station-price">{preis}</div>'
        '<div class="fs-station-unit">pro Liter</div>'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )


# ==========================================
# NEU: INTELLIGENTER SPARRECHNER
# ==========================================

def berechne_sparpotenzial(
    tankmenge,
    normalpreis,
    guenstiger_preis,
    mehrkilometer,
    verbrauch,
    fahrpreis
):
    """
    Berechnet, ob sich die Fahrt zu einer
    günstigeren Tankstelle finanziell lohnt.

    mehrkilometer = zusätzliche Strecke
    für Hin- und Rückfahrt insgesamt.
    """

    normale_tankkosten = tankmenge * normalpreis

    guenstige_tankkosten = (
        tankmenge * guenstiger_preis
    )

    brutto_ersparnis = (
        normale_tankkosten - guenstige_tankkosten
    )

    extra_liter = (
        mehrkilometer / 100
    ) * verbrauch

    fahrtkosten = extra_liter * fahrpreis

    netto_ersparnis = (
        brutto_ersparnis - fahrtkosten
    )

    return {
        "normale_tankkosten": normale_tankkosten,
        "guenstige_tankkosten": guenstige_tankkosten,
        "brutto_ersparnis": brutto_ersparnis,
        "extra_liter": extra_liter,
        "fahrtkosten": fahrtkosten,
        "netto_ersparnis": netto_ersparnis
    }


# ==========================================
# DATENBANK
# ==========================================

tankstellen = database.get_tankstellen()
favoriten = database.get_favoriten()
api_favoriten = database.get_api_favoriten()

api_favoriten_ids = [
    str(t["tankstelle_id"])
    for t in api_favoriten
]


# ==========================================
# NAVIGATION MIT SYMBOLEN
# ==========================================

seiten = [
    "Dashboard",
    "Tankstellen",
    "Preisvergleich",
    "Tankkosten",
    "Favoriten",
    "Tankstelle hinzufügen"
]

seiten_namen = {
    "Dashboard": "🏠 Dashboard",
    "Tankstellen": "⛽ Tankstellen",
    "Preisvergleich": "📊 Preisvergleich",
    "Tankkosten": "🧮 Tankkosten",
    "Favoriten": "⭐ Favoriten",
    "Tankstelle hinzufügen": "➕ Tankstelle hinzufügen"
}


def wechsle_seite(ziel):
    st.session_state["aktuelle_seite"] = ziel


if "aktuelle_seite" not in st.session_state:
    st.session_state["aktuelle_seite"] = "Dashboard"


st.sidebar.title("⛽ FuelSmart")
st.sidebar.caption("SMARTER TANKEN · MEHR SPAREN")

st.sidebar.divider()

seite = st.sidebar.radio(
    "Navigation",
    seiten,
    format_func=lambda x: seiten_namen[x],
    key="aktuelle_seite"
)

st.sidebar.divider()

st.sidebar.subheader("📍 Deine Suche")

ort_suche = st.sidebar.text_input(
    "Standort",
    value="Ingolstadt",
    disabled=st.session_state.get("gps_aktiv", False)
)

if st.session_state.get("gps_lat") is not None:
    st.sidebar.caption(
        "📍 GPS-Standort aktiv – die Tankstellensuche verwendet deine aktuelle Position."
    )



if st.sidebar.button("📍 Meinen Standort verwenden"):
    st.session_state["gps_aktiv"] = True

if st.session_state.get("gps_aktiv", False):

    gps_daten = get_geolocation()

    if (
        isinstance(gps_daten, dict)
        and isinstance(gps_daten.get("coords"), dict)
    ):
        coords = gps_daten["coords"]

        if (
            coords.get("latitude") is not None
            and coords.get("longitude") is not None
        ):
            st.session_state["gps_lat"] = coords["latitude"]
            st.session_state["gps_lng"] = coords["longitude"]

    if (
        st.session_state.get("gps_lat") is not None
        and st.session_state.get("gps_lng") is not None
    ):
        st.sidebar.markdown(
            '<div style="background:#DDF7F0;color:#145A46;padding:12px;border-radius:8px;font-weight:600;">📍 Standort erfolgreich ermittelt!</div>',
            unsafe_allow_html=True
        )

        st.sidebar.caption(
            "GPS-Koordinaten wurden übernommen."
        )

    else:
        st.sidebar.markdown(
            '<div style="background:#FFF3D6;color:#754C00;padding:12px;border-radius:8px;">📍 Standort wird angefragt. Bitte Standortzugriff erlauben.</div>',
            unsafe_allow_html=True
        )

kraftstoff = st.sidebar.selectbox(
    "Kraftstoff",
    ["e10", "super", "diesel"],
    format_func=lambda x: {
        "e10": "Super E10",
        "super": "Super E5",
        "diesel": "Diesel"
    }[x]
)

umkreis = st.sidebar.selectbox(
    "Suchradius",
    [5, 10, 15, 20, 25],
    index=0,
    format_func=lambda km: f"{km} km"
)

aktualisieren = st.sidebar.button(
    "🔄 Preise aktualisieren"
)


# ==========================================
# LIVE-API
# ==========================================

suchparameter = (
    ort_suche.strip().lower(),
    umkreis,
    kraftstoff,
    st.session_state.get("gps_lat"),
    st.session_state.get("gps_lng")
)


neue_suche_noetig = (
    st.session_state.get("api_suchparameter")
    != suchparameter
)

zeit_refresh_noetig = (
    st.session_state.get("api_refresh_count")
    != refresh_count
)

if (
    neue_suche_noetig
    or aktualisieren
    or zeit_refresh_noetig
):

    with st.spinner("Aktuelle Kraftstoffpreise werden geladen..."):

        try:
            
            if (
                st.session_state.get("gps_lat") is not None
                and st.session_state.get("gps_lng") is not None
            ):
                lat = st.session_state["gps_lat"]
                lng = st.session_state["gps_lng"]
            else:
                lat, lng = tankerkonig.ort_zu_koordinaten(
                    ort_suche
                )


            if lat is not None:

                api_key = st.secrets["TANKERKOENIG_API_KEY"]

                api_ergebnisse, fehler = (
                    tankerkonig.tankstellen_suchen(
                        api_key,
                        lat,
                        lng,
                        radius=umkreis,
                        kraftstoff={"super": "e5", "e5": "e5", "e10": "e10", "diesel": "diesel", "all": "all"}.get(kraftstoff, kraftstoff)                    )
                )

                if fehler:
                    st.session_state["api_status"] = (
                        f"Fehler: {fehler}"
                    )
                
                else:
                    offene_tankstellen = [
                        t for t in (api_ergebnisse or [])
                        if t.get("isOpen") is True
                    ]

                    st.session_state["api_tankstellen"] = (
                        offene_tankstellen
                    )


                    
                    st.session_state["api_status"] = (
                        f"{len(offene_tankstellen)} "
                        "geöffnete Tankstellen gefunden"
                    )


                    st.session_state["letzte_aktualisierung"] = (
                        datetime.now().strftime("%H:%M")
                    )

            else:
                st.session_state["api_status"] = (
                    "Standort nicht gefunden."
                )

                st.session_state["api_tankstellen"] = []

        except Exception as fehler:
            st.session_state["api_status"] = (
                f"API-Fehler: {fehler}"
            )

        st.session_state["api_suchparameter"] = suchparameter

st.session_state["api_refresh_count"] = refresh_count

api_daten = st.session_state.get(
    "api_tankstellen",
    []
)

letzte_aktualisierung = st.session_state.get(
    "letzte_aktualisierung"
)

st.sidebar.divider()

st.sidebar.caption(
    st.session_state.get(
        "api_status",
        "Noch keine Live-Daten"
    )
)

if letzte_aktualisierung:
    st.sidebar.caption(
        f"🕒 Zuletzt aktualisiert: {letzte_aktualisierung} Uhr"
    )


if st.sidebar.button("📍 Standort prüfen"):

    lat, lng = tankerkonig.ort_zu_koordinaten(
        ort_suche
    )

    if lat is not None:
        st.sidebar.markdown(
            """
            <div style="
                background-color: #D1FAE5;
                color: #065F46;
                padding: 12px;
                border-radius: 8px;
                font-weight: 600;
                margin-top: 10px;
            ">
                ✅ Standort gefunden
            </div>
            """,
            unsafe_allow_html=True
        )

        st.sidebar.caption(
            f"Koordinaten: {lat:.4f}, {lng:.4f}"
        )

    else:
        st.sidebar.error(
            "Standort konnte nicht gefunden werden."
        )



# ==========================================
# DASHBOARD
# ==========================================

if seite == "Dashboard":

    sicherer_ort = escape(ort_suche)

    st.markdown(
        '<div class="fs-hero">'
        '<div class="fs-eyebrow">'
        'FUELSMART · LIVE-SPRITPREISE'
        '</div>'
        '<h1>Tanken. Vergleichen.<br>Sparen.</h1>'
        '<p>'
        'Finde günstige Tankstellen in deiner Nähe. '
        'Vergleiche aktuelle Preise und spare bei '
        'deiner nächsten Tankfüllung.'
        '</p>'
        '<span class="fs-tag">'
        f'📍 {sicherer_ort} · {kraftstoff.upper()} · {umkreis} km'
        '</span>'
        '</div>',
        unsafe_allow_html=True
    )

    preis_daten = [
        t for t in api_daten
        if gueltiger_preis(t.get("price"))
    ]

    abschnitt(
        "📊 Dein Preisüberblick",
        "Die wichtigsten Informationen deiner aktuellen Suche."
    )

    if preis_daten:

        guenstigste = min(
            preis_daten,
            key=lambda t: t["price"]
        )

        durchschnitt = (
            sum(t["price"] for t in preis_daten)
            / len(preis_daten)
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "💰 Günstigster Preis",
                preis_text(guenstigste["price"])
            )

        with col2:
            st.metric(
                "⛽ Tankstellen gefunden",
                len(api_daten)
            )

        with col3:
            st.metric(
                "📈 Durchschnittspreis",
                f"{durchschnitt:.3f} €"
            )

        st.write("")

        abschnitt(
            "🏆 Die günstigsten Tankstellen",
            "Deine drei besten Treffer nach Literpreis."
        )

        top_tankstellen = sorted(
            preis_daten,
            key=lambda t: t["price"]
        )[:3]

        for nummer, t in enumerate(
            top_tankstellen,
            start=1
        ):

            station_karte(t, nummer)

            route_button(
                t,
                "🧭 Route zu dieser Tankstelle"
            )

        st.write("")

        links, rechts = st.columns(2)

        with links:
            st.button(
                "⛽ Alle Tankstellen ansehen",
                use_container_width=True,
                type="primary",
                on_click=wechsle_seite,
                args=("Tankstellen",)
            )

        with rechts:
            st.button(
                "📊 Preisvergleich öffnen",
                use_container_width=True,
                on_click=wechsle_seite,
                args=("Preisvergleich",)
            )

        st.caption(
            "Preise aus der letzten erfolgreichen "
            "Tankerkönig-API-Abfrage."
        )

    else:
        st.info(
            "Für deine Suche sind aktuell keine "
            "Live-Preise verfügbar. Prüfe deinen "
            "Standort oder aktualisiere die Preise."
        )

    st.divider()

    abschnitt(
        "🚀 Mehr mit FuelSmart",
        "Weitere Funktionen für deinen Tankalltag."
    )

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.subheader("🧮 Tankkosten berechnen")
            st.write(
                "Berechne, wie viel deine "
                "nächste Tankfüllung kostet."
            )

            st.button(
                "Zum Tankrechner",
                use_container_width=True,
                on_click=wechsle_seite,
                args=("Tankkosten",)
            )

    with col2:
        with st.container(border=True):
            st.subheader("⭐ Deine Favoriten")
            st.write(
                "Behalte deine bevorzugten "
                "Tankstellen im Blick."
            )

            st.button(
                "Favoriten ansehen",
                use_container_width=True,
                on_click=wechsle_seite,
                args=("Favoriten",)
            )


# ==========================================
# TANKSTELLEN
# ==========================================

elif seite == "Tankstellen":

    st.title("⛽ Tankstellen entdecken")

    st.write(
        "Finde Tankstellen in deiner Umgebung, "
        "vergleiche Preise und speichere Favoriten."
    )

    st.markdown(
        '<div class="fs-info">'
        '<div class="fs-info-title">📍 Aktuelle Suche</div>'
        '<div class="fs-info-text">'
        f'{escape(ort_suche)} · '
        f'{kraftstoff.upper()} · '
        f'{umkreis} km Umkreis'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    if api_daten:

        col1, col2 = st.columns([2, 1])

        with col1:
            sortierung_api = st.selectbox(
                "Sortieren nach",
                [
                    "Günstigster Preis",
                    "Kürzeste Entfernung"
                ]
            )

        with col2:
            st.metric(
                "⛽ Gefundene Tankstellen",
                len(api_daten)
            )

        if sortierung_api == "Günstigster Preis":

            api_daten_sortiert = sorted(
                api_daten,
                key=lambda t: (
                    not gueltiger_preis(t.get("price")),
                    t.get("price")
                    if gueltiger_preis(t.get("price"))
                    else float("inf")
                )
            )

        else:

            api_daten_sortiert = sorted(
                api_daten,
                key=lambda t: (
                    t.get("dist")
                    if isinstance(
                        t.get("dist"),
                        (int, float)
                    )
                    else float("inf")
                )
            )

        st.write("")

        abschnitt(
            "🗺️ Tankstellen auf der Karte",
            "Alle gefundenen Standorte im Überblick."
        )

        karten_punkte = [
            {
                "lat": t.get("lat"),
                "lon": t.get("lng")
            }
            for t in api_daten_sortiert
            if isinstance(t.get("lat"), (int, float))
            and isinstance(t.get("lng"), (int, float))
        ]

        if karten_punkte:
            st.map(pd.DataFrame(karten_punkte))
        else:
            st.info(
                "Keine Kartenkoordinaten verfügbar."
            )

        st.write("")

        abschnitt(
            "⛽ Tankstellen im Überblick",
            "Preise, Entfernungen und Öffnungsstatus."
        )

        for nummer, t in enumerate(
            api_daten_sortiert,
            start=1
        ):

            with st.container(border=True):

                links, rechts = st.columns([3, 1])

                with links:

                    st.markdown(
                        f"**{nummer}. "
                        f"{t.get('name', 'Tankstelle')}**"
                    )

                    st.caption(
                        f"📍 {adresse_api(t)}"
                    )

                    entfernung = t.get("dist")

                    if isinstance(
                        entfernung,
                        (int, float)
                    ):
                        st.caption(
                            f"📏 Entfernung: {entfernung:.1f} km"
                        )

                    if t.get("isOpen") is True:
                        st.caption("🟢 Geöffnet")

                    elif t.get("isOpen") is False:
                        st.caption("🔴 Geschlossen")

                    else:
                        st.caption(
                            "Öffnungsstatus unbekannt"
                        )

                with rechts:

                    st.metric(
                        "Preis / Liter",
                        preis_text(t.get("price"))
                    )

                    api_id = str(t.get("id", ""))

                    if api_id in api_favoriten_ids:

                        if st.button(
                            "⭐ Favorit entfernen",
                            key=f"api_entfernen_{api_id}",
                            use_container_width=True
                        ):
                            database.remove_api_favorit(
                                api_id
                            )
                            st.rerun()

                    else:

                        if st.button(
                            "☆ Als Favorit speichern",
                            key=f"api_favorit_{api_id}",
                            use_container_width=True
                        ):
                            database.add_api_favorit(t)
                            st.rerun()

                route_button(t)

    else:
        st.info(
            "Noch keine Live-Tankstellen verfügbar. "
            "Bitte überprüfe deine Suche."
        )

    st.divider()

    abschnitt(
        "💾 Eigene Tankstellen",
        "Deine manuell gespeicherten Einträge."
    )

    if tankstellen:

        suchtext = st.text_input(
            "🔎 Tankstelle oder Ort suchen"
        )

        gefilterte_tankstellen = tankstellen

        if suchtext:

            gefilterte_tankstellen = [
                t for t in gefilterte_tankstellen
                if suchtext.lower() in t["name"].lower()
                or suchtext.lower() in t["ort"].lower()
            ]

        orte = sorted(
            set(
                t["ort"]
                for t in gefilterte_tankstellen
            )
        )

        col1, col2 = st.columns(2)

        with col1:
            ort_filter = st.selectbox(
                "Ort",
                ["Alle Orte"] + orte
            )

        with col2:
            sortierung = st.selectbox(
                "Sortierung",
                [
                    "Name",
                    "Günstigste zuerst",
                    "Teuerste zuerst"
                ]
            )

        if ort_filter != "Alle Orte":

            gefilterte_tankstellen = [
                t for t in gefilterte_tankstellen
                if t["ort"] == ort_filter
            ]

        if sortierung == "Name":

            gefilterte_tankstellen = sorted(
                gefilterte_tankstellen,
                key=lambda t: t["name"].lower()
            )

        elif sortierung == "Günstigste zuerst":

            gefilterte_tankstellen = sorted(
                gefilterte_tankstellen,
                key=lambda t: t[kraftstoff]
            )

        else:

            gefilterte_tankstellen = sorted(
                gefilterte_tankstellen,
                key=lambda t: t[kraftstoff],
                reverse=True
            )

        if gefilterte_tankstellen:

            for tankstelle in gefilterte_tankstellen:

                with st.container(border=True):

                    links, rechts = st.columns([3, 1])

                    with links:
                        st.subheader(tankstelle["name"])
                        st.caption(
                            f"📍 {tankstelle['ort']}"
                        )

                    with rechts:
                        st.metric(
                            f"{kraftstoff.upper()} / Liter",
                            f"{tankstelle[kraftstoff]:.3f} €"
                        )

                    tankstelle_id = tankstelle["id"]

                    route_button_eigen(tankstelle)

                    if tankstelle_id in favoriten:

                        if st.button(
                            "⭐ Aus Favoriten entfernen",
                            key=f"entfernen_{tankstelle_id}"
                        ):
                            database.remove_favorit(
                                tankstelle_id
                            )
                            st.rerun()

                    else:

                        if st.button(
                            "☆ Als Favorit speichern",
                            key=f"favorit_{tankstelle_id}"
                        ):
                            database.add_favorit(
                                tankstelle_id
                            )
                            st.rerun()

                    if st.checkbox(
                        "🗑️ Tankstelle löschen",
                        key=f"loeschen_check_{tankstelle_id}"
                    ):

                        st.warning(
                            "Dieser Eintrag wird dauerhaft gelöscht."
                        )

                        if st.button(
                            "Löschen bestätigen",
                            key=f"loeschen_{tankstelle_id}"
                        ):
                            database.delete_tankstelle(
                                tankstelle_id
                            )
                            st.rerun()

        else:
            st.info(
                "Keine passenden Tankstellen gefunden."
            )

        st.write("")

        export_daten = pd.DataFrame(
            gefilterte_tankstellen
        )

        csv = export_daten.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            "📥 Tankstellen als CSV exportieren",
            data=csv,
            file_name="fuelsmart_tankstellen.csv",
            mime="text/csv"
        )

    else:
        st.info(
            "Du hast noch keine eigenen Tankstellen gespeichert."
        )

        st.button(
            "➕ Tankstelle hinzufügen",
            on_click=wechsle_seite,
            args=("Tankstelle hinzufügen",)
        )


# ==========================================
# PREISVERGLEICH
# ==========================================

elif seite == "Preisvergleich":

    st.title("📊 Preisvergleich")

    st.write(
        f"Vergleiche aktuelle {kraftstoff.upper()}-Preise "
        "und entdecke dein Sparpotenzial."
    )

    preis_daten = [
        t for t in api_daten
        if gueltiger_preis(t.get("price"))
    ]

    if preis_daten:

        sortierte_tankstellen = sorted(
            preis_daten,
            key=lambda t: t["price"]
        )

        guenstigste = sortierte_tankstellen[0]
        teuerste = sortierte_tankstellen[-1]

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "💚 Günstigster Preis",
                preis_text(guenstigste["price"])
            )

        with col2:
            st.metric(
                "📈 Höchster Preis",
                preis_text(teuerste["price"])
            )

        with col3:
            differenz = (
                teuerste["price"]
                - guenstigste["price"]
            )

            st.metric(
                "💰 Preisunterschied / Liter",
                f"{differenz:.3f} €"
            )

        st.write("")

        abschnitt(
            "🏆 Alle Preise im Vergleich",
            "Aufsteigend nach dem günstigsten Literpreis."
        )

        daten = pd.DataFrame([
            {
                "Tankstelle": t.get(
                    "name",
                    "Unbekannt"
                ),
                "Ort": t.get(
                    "place",
                    "Unbekannt"
                ),
                "Preis (€)": t["price"]
            }
            for t in sortierte_tankstellen
        ])

        st.dataframe(
            daten,
            use_container_width=True,
            hide_index=True
        )

        st.write("")

        abschnitt(
            "📊 Preisübersicht",
            "Die zehn günstigsten Tankstellen im Diagramm."
        )

        diagramm_daten = pd.DataFrame([
            {
                "Tankstelle": (
                    f"{t.get('name', 'Unbekannt')} "
                    f"({t['price']:.3f} €)"
                ),
                "Preis": t["price"]
            }
            for t in sortierte_tankstellen[:10]
        ])

        st.bar_chart(
            diagramm_daten.set_index("Tankstelle"),
            color="#16B8B3"
        )

        st.divider()

        abschnitt(
            "💰 Deine mögliche Ersparnis",
            "Vergleich zwischen der günstigsten und "
            "teuersten gefundenen Tankstelle."
        )

        liter = st.number_input(
            "Wie viele Liter möchtest du tanken?",
            min_value=1.0,
            value=50.0,
            step=1.0
        )

        ersparnis = differenz * liter

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Kosten beim günstigsten Anbieter",
                f"{guenstigste['price'] * liter:.2f} €"
            )

        with col2:
            st.metric(
                "Mögliche Ersparnis",
                f"{ersparnis:.2f} €"
            )

        st.success(
            f"Bei {liter:.0f} Litern kannst du "
            f"bis zu {ersparnis:.2f} € sparen, "
            "wenn du bei der günstigsten statt "
            "der teuersten gefundenen Tankstelle tankst."
        )

        st.write("")

        st.subheader("🧭 Zur günstigsten Tankstelle")

        st.write(
            f"**{guenstigste.get('name', 'Tankstelle')}**"
        )

        st.caption(
            adresse_api(guenstigste)
        )

        route_button(
            guenstigste,
            "🧭 Route zur günstigsten Tankstelle starten"
        )

    else:
        st.info(
            "Für den Preisvergleich werden Live-Daten benötigt."
        )


# ==========================================
# TANKKOSTEN
# ==========================================

elif seite == "Tankkosten":

    st.title("🧮 Tankkosten berechnen")

    st.write(
        "Berechne deine nächste Tankfüllung "
        "und finde heraus, ob sich die Fahrt "
        "zu einer günstigeren Tankstelle lohnt."
    )

    live_preise = [
        t["price"]
        for t in api_daten
        if gueltiger_preis(t.get("price"))
    ]

    standard_preis = (
        min(live_preise)
        if live_preise
        else 1.629
    )

    # ======================================
    # BISHERIGER TANKKOSTENRECHNER
    # ======================================

    with st.container(border=True):

        st.subheader("⛽ Deine Tankfüllung")

        col1, col2 = st.columns(2)

        with col1:
            liter = st.number_input(
                "Tankmenge in Litern",
                min_value=1.0,
                value=50.0,
                step=1.0,
                key="tankmenge_normal"
            )

        with col2:
            preis = st.number_input(
                "Preis pro Liter in Euro",
                min_value=0.01,
                value=float(standard_preis),
                step=0.001,
                format="%.3f",
                key="literpreis_normal"
            )

        gesamtkosten = liter * preis

    st.write("")

    abschnitt(
        "💰 Dein Ergebnis",
        "Berechnet anhand deiner Eingaben."
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Gesamtkosten",
            f"{gesamtkosten:.2f} €"
        )

    with col2:
        st.metric(
            "Tankmenge",
            f"{liter:.1f} Liter"
        )

    with col3:
        st.metric(
            "Literpreis",
            f"{preis:.3f} €"
        )

    st.info(
        "Der vorgeschlagene Literpreis basiert "
        "auf dem günstigsten verfügbaren Live-Preis. "
        "Ohne Live-Daten wird ein Beispielpreis verwendet."
    )

    # ======================================
    # NEU: INTELLIGENTER SPARRECHNER
    # ======================================

    st.divider()

    st.subheader("🧠 Intelligenter Sparrechner")

    st.write(
        "Eine Tankstelle ist günstiger, aber weiter "
        "entfernt? Berechne, ob sich der Umweg lohnt."
    )

    st.markdown(
        '<div class="fs-info">'
        '<div class="fs-info-title">'
        '🚗 Mehr sparen statt unnötig fahren'
        '</div>'
        '<div class="fs-info-text">'
        'FuelSmart berücksichtigt den Preisunterschied '
        'beim Tanken und die zusätzlichen Kraftstoffkosten '
        'für deinen Umweg.'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    # ======================================
    # LIVE-PREISE VORBEREITEN
    # ======================================

    if live_preise:
        billigster_livepreis = min(live_preise)
        teuerster_livepreis = max(live_preise)

        standard_normalpreis = float(
            teuerster_livepreis
        )

        standard_sparpreis = float(
            billigster_livepreis
        )

        st.success(
            "✅ Live-Preise wurden als Ausgangswerte "
            "für den Sparrechner übernommen."
        )

    else:
        standard_normalpreis = 1.750
        standard_sparpreis = 1.690

        st.warning(
            "Aktuell sind keine Live-Preise verfügbar. "
            "Der Sparrechner verwendet Beispielpreise."
        )

    # ======================================
    # EINGABEN
    # ======================================

    with st.container(border=True):

        st.subheader("📋 Deine Angaben")

        spar_liter = st.number_input(
            "⛽ Wie viele Liter möchtest du tanken?",
            min_value=1.0,
            max_value=200.0,
            value=float(liter),
            step=1.0,
            key="spar_tankmenge"
        )

        col1, col2 = st.columns(2)

        with col1:
            normalpreis = st.number_input(
                "💸 Preis der normalen Tankstelle (€)",
                min_value=0.01,
                max_value=5.0,
                value=standard_normalpreis,
                step=0.001,
                format="%.3f",
                key="spar_normalpreis"
            )

        with col2:
            sparpreis = st.number_input(
                "💚 Preis der günstigeren Tankstelle (€)",
                min_value=0.01,
                max_value=5.0,
                value=standard_sparpreis,
                step=0.001,
                format="%.3f",
                key="spar_guenstiger_preis"
            )

        st.divider()

        st.subheader("🚗 Zusätzliche Fahrtkosten")

        mehrkilometer = st.number_input(
            "📏 Zusätzliche Kilometer für den Umweg",
            min_value=0.0,
            max_value=500.0,
            value=10.0,
            step=1.0,
            key="spar_mehrkilometer",
            help=(
                "Gib die zusätzlichen Kilometer gegenüber "
                "der normalen Tankstelle ein. "
                "Hin- und Rückfahrt zusammen."
            )
        )

        col1, col2 = st.columns(2)

        with col1:
            verbrauch = st.number_input(
                "⛽ Verbrauch deines Autos (l/100 km)",
                min_value=1.0,
                max_value=30.0,
                value=7.0,
                step=0.5,
                key="spar_verbrauch"
            )

        with col2:
            fahrpreis = st.number_input(
                "💶 Kraftstoffpreis für die Fahrt (€)",
                min_value=0.01,
                max_value=5.0,
                value=float(standard_normalpreis),
                step=0.001,
                format="%.3f",
                key="spar_fahrpreis"
            )

    # ======================================
    # BERECHNUNG
    # ======================================

    ergebnis = berechne_sparpotenzial(
        tankmenge=spar_liter,
        normalpreis=normalpreis,
        guenstiger_preis=sparpreis,
        mehrkilometer=mehrkilometer,
        verbrauch=verbrauch,
        fahrpreis=fahrpreis
    )

    st.write("")

    st.subheader("📊 Dein Sparpotenzial")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "💰 Ersparnis beim Tanken",
            f"{ergebnis['brutto_ersparnis']:.2f} €"
        )

    with col2:
        st.metric(
            "🚗 Zusätzliche Fahrtkosten",
            f"{ergebnis['fahrtkosten']:.2f} €"
        )

    with col3:
        st.metric(
            "💚 Tatsächliche Ersparnis",
            f"{ergebnis['netto_ersparnis']:.2f} €"
        )

    # ======================================
    # INTELLIGENTE EMPFEHLUNG
    # ======================================

    netto = ergebnis["netto_ersparnis"]

    if netto > 0.01:

        st.success(
            f"✅ Der Umweg lohnt sich! "
            f"Du sparst voraussichtlich "
            f"{netto:.2f} €, nachdem die "
            f"zusätzlichen Kraftstoffkosten "
            f"abgezogen wurden."
        )

    elif netto < -0.01:

        st.error(
            f"❌ Der Umweg lohnt sich finanziell nicht. "
            f"Du würdest ungefähr "
            f"{abs(netto):.2f} € mehr ausgeben. "
            f"Bleib besser bei deiner normalen Tankstelle."
        )

    else:

        st.info(
            "⚖️ Beide Möglichkeiten kosten "
            "ungefähr gleich viel. "
            "Entscheide nach Entfernung und Komfort."
        )

    # ======================================
    # KOSTENVERGLEICH
    # ======================================

    st.write("")

    st.subheader("📈 Kosten im direkten Vergleich")

    gesamt_guenstig = (
        ergebnis["guenstige_tankkosten"]
        + ergebnis["fahrtkosten"]
    )

    vergleich_daten = pd.DataFrame(
        {
            "Variante": [
                "Normale Tankstelle",
                "Günstigere Tankstelle mit Umweg"
            ],
            "Gesamtkosten": [
                ergebnis["normale_tankkosten"],
                gesamt_guenstig
            ]
        }
    )

    st.bar_chart(
        vergleich_daten.set_index("Variante"),
        color="#16B8B3"
    )

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Normale Tankstelle",
            f"{ergebnis['normale_tankkosten']:.2f} €"
        )

    with col2:
        st.metric(
            "Günstigere Tankstelle inkl. Umweg",
            f"{gesamt_guenstig:.2f} €"
        )

    # ======================================
    # DETAILBERECHNUNG
    # ======================================

    with st.expander("🔍 So berechnet FuelSmart die Ersparnis"):

        st.write(
            "**1. Tankkosten an der normalen Tankstelle:**"
        )

        st.write(
            f"{spar_liter:.1f} Liter × "
            f"{normalpreis:.3f} € = "
            f"{ergebnis['normale_tankkosten']:.2f} €"
        )

        st.write(
            "**2. Tankkosten an der günstigeren Tankstelle:**"
        )

        st.write(
            f"{spar_liter:.1f} Liter × "
            f"{sparpreis:.3f} € = "
            f"{ergebnis['guenstige_tankkosten']:.2f} €"
        )

        st.write(
            "**3. Zusätzlicher Kraftstoffverbrauch:**"
        )

        st.write(
            f"{mehrkilometer:.1f} km ÷ 100 × "
            f"{verbrauch:.1f} l = "
            f"{ergebnis['extra_liter']:.2f} Liter"
        )

        st.write(
            "**4. Zusätzliche Fahrtkosten:**"
        )

        st.write(
            f"{ergebnis['extra_liter']:.2f} Liter × "
            f"{fahrpreis:.3f} € = "
            f"{ergebnis['fahrtkosten']:.2f} €"
        )

        st.write(
            "**5. Endgültige Ersparnis:**"
        )

        st.write(
            f"{ergebnis['brutto_ersparnis']:.2f} € − "
            f"{ergebnis['fahrtkosten']:.2f} € = "
            f"**{netto:.2f} €**"
        )

    st.caption(
        "Hinweis: Die Berechnung berücksichtigt "
        "zusätzliche Kraftstoffkosten, aber keine "
        "Fahrzeit, Parkgebühren, Fahrzeugabnutzung "
        "oder andere Betriebskosten. "
        "Die zusätzlichen Kilometer musst du selbst "
        "anhand der tatsächlichen Route bestimmen."
    )


# ==========================================
# FAVORITEN
# ==========================================

elif seite == "Favoriten":

    st.title("⭐ Deine Favoriten")

    st.write(
        "Alle deine bevorzugten Tankstellen "
        "an einem Ort."
    )

    abschnitt(
        "🌍 Live-Tankstellen",
        "Deine Favoriten mit aktuellen API-Preisen."
    )

    api_favoriten = database.get_api_favoriten()

    if api_favoriten:

        api_key = st.secrets.get(
            "TANKERKOENIG_API_KEY",
            ""
        )

        if st.button("🔄 Favoritenpreise aktualisieren"):
            st.session_state["favoriten_preise"] = {}

        if "favoriten_preise" not in st.session_state:
            st.session_state["favoriten_preise"] = {}

        for tankstelle in api_favoriten:

            api_id = str(
                tankstelle["tankstelle_id"]
            )

            if api_id not in st.session_state[
                "favoriten_preise"
            ]:

                if api_key:
                    station = (
                        tankerkonig.favorit_preis_abrufen(
                            api_key,
                            api_id
                        )
                    )
                else:
                    station = None

                st.session_state[
                    "favoriten_preise"
                ][api_id] = station

            live_tankstelle = st.session_state[
                "favoriten_preise"
            ][api_id]

            with st.container(border=True):

                links, rechts = st.columns([3, 1])

                with links:

                    st.subheader(
                        tankstelle["name"]
                    )

                    adresse = (
                        f"{tankstelle.get('street', '')} "
                        f"{tankstelle.get('house_number', '')}, "
                        f"{tankstelle.get('place', '')}"
                    )

                    st.caption(
                        f"📍 {adresse.strip(' ,')}"
                    )

                    if (
                        live_tankstelle
                        and live_tankstelle.get("isOpen") is False
                    ):
                        st.warning(
                            "Diese Tankstelle ist aktuell geschlossen."
                        )

                with rechts:

                    if live_tankstelle:

                        preis = live_tankstelle.get(
                            kraftstoff
                        )

                        if gueltiger_preis(preis):
                            st.metric(
                                f"{kraftstoff.upper()} / Liter",
                                preis_text(preis)
                            )
                        else:
                            st.caption(
                                "Kein Preis verfügbar"
                            )

                    else:
                        st.caption(
                            "Live-Preis nicht verfügbar"
                        )

                navigations_daten = {
                    "name": tankstelle.get("name"),
                    "street": tankstelle.get("street"),
                    "houseNumber": tankstelle.get("house_number"),
                    "place": tankstelle.get("place")
                }

                route_button(navigations_daten)

                if st.button(
                    "⭐ Aus Favoriten entfernen",
                    key=f"api_favoriten_seite_{api_id}"
                ):

                    database.remove_api_favorit(
                        api_id
                    )

                    st.session_state[
                        "favoriten_preise"
                    ].pop(api_id, None)

                    st.rerun()

    else:
        st.info(
            "Du hast noch keine Live-Tankstellen "
            "als Favoriten gespeichert."
        )

    st.divider()

    abschnitt(
        "💾 Eigene Favoriten",
        "Deine selbst gespeicherten Tankstellen."
    )

    favoriten_tankstellen = [
        t for t in tankstellen
        if t["id"] in favoriten
    ]

    if favoriten_tankstellen:

        for tankstelle in favoriten_tankstellen:

            with st.container(border=True):

                links, rechts = st.columns([3, 1])

                with links:
                    st.subheader(
                        tankstelle["name"]
                    )
                    st.caption(
                        f"📍 {tankstelle['ort']}"
                    )

                with rechts:
                    st.metric(
                        f"{kraftstoff.upper()} / Liter",
                        f"{tankstelle[kraftstoff]:.3f} €"
                    )

                route_button_eigen(tankstelle)

                if st.button(
                    "⭐ Aus Favoriten entfernen",
                    key=(
                        f"favoriten_seite_"
                        f"{tankstelle['id']}"
                    )
                ):

                    database.remove_favorit(
                        tankstelle["id"]
                    )

                    st.rerun()

    else:
        st.info(
            "Du hast noch keine eigenen Tankstellen "
            "als Favoriten gespeichert."
        )


# ==========================================
# TANKSTELLE HINZUFÜGEN
# ==========================================

elif seite == "Tankstelle hinzufügen":

    st.title("➕ Tankstelle hinzufügen")

    st.write(
        "Lege eine eigene Tankstelle an und "
        "speichere ihre Kraftstoffpreise."
    )

    st.markdown(
        '<div class="fs-info">'
        '<div class="fs-info-title">💾 Eigene Tankstelle</div>'
        '<div class="fs-info-text">'
        'Hier kannst du Tankstellen manuell speichern. '
        'Die eingegebenen Preise sind keine Live-Preise.'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

    with st.form("tankstelle_formular"):

        st.subheader("📍 Allgemeine Informationen")

        name = st.text_input(
            "Name der Tankstelle"
        )

        ort = st.text_input(
            "Ort"
        )

        st.write("")

        st.subheader("⛽ Kraftstoffpreise")

        col1, col2, col3 = st.columns(3)

        with col1:
            e10 = st.number_input(
                "E10 (€)",
                min_value=0.01,
                value=1.629,
                step=0.001,
                format="%.3f"
            )

        with col2:
            super_preis = st.number_input(
                "Super E5 (€)",
                min_value=0.01,
                value=1.689,
                step=0.001,
                format="%.3f"
            )

        with col3:
            diesel = st.number_input(
                "Diesel (€)",
                min_value=0.01,
                value=1.599,
                step=0.001,
                format="%.3f"
            )

        st.write("")

        abgesendet = st.form_submit_button(
            "💾 Tankstelle speichern",
            use_container_width=True,
            type="primary"
        )

        if abgesendet:

            if name.strip() and ort.strip():

                database.add_tankstelle(
                    name.strip(),
                    ort.strip(),
                    e10,
                    super_preis,
                    diesel
                )

                st.success(
                    "Tankstelle erfolgreich gespeichert!"
                )

                st.rerun()

            else:
                st.error(
                    "Bitte gib einen Namen und einen Ort ein."
                )

# ==========================================
# FUELSMART – DESIGN-FEINSCHLIFF
# ==========================================

st.markdown("""
<style>

/* Einheitliche Eingabefelder */

div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input,
div[data-testid="stSelectbox"] > div {
    border-radius: 10px !important;
}

/* Modernere Karten */

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-color: #E2EAF0;
    border-radius: 14px;
}

/* Einheitliche Buttons */

section[data-testid="stMain"] .stButton button,
section[data-testid="stMain"] .stDownloadButton button,
div[data-testid="stLinkButton"] a {
    min-height: 42px;
    border-radius: 10px !important;
    transition: background-color 0.2s ease;
}

/* Übersichtlichere Kennzahlen */

div[data-testid="stMetric"] {
    min-width: 0;
    border-radius: 14px;
}

div[data-testid="stMetricLabel"] {
    line-height: 1.4;
}

/* Tankstellenkarten */

.fs-station {
    box-shadow: 0 3px 12px rgba(16, 43, 70, 0.04);
    transition: box-shadow 0.2s ease;
}

.fs-station:hover {
    box-shadow: 0 5px 18px rgba(16, 43, 70, 0.09);
}

/* Tablet */

@media (max-width: 1024px) {

    .block-container {
        padding-left: 1.2rem;
        padding-right: 1.2rem;
    }

    .fs-hero {
        padding: 26px;
    }

}

/* Smartphone */

@media (max-width: 640px) {

    .block-container {
        padding: 0.8rem 0.85rem 3rem;
    }

    .fs-hero {
        padding: 22px 18px;
        margin-bottom: 16px;
    }

    .fs-hero h1 {
        font-size: 1.75rem !important;
        line-height: 1.25;
    }

    .fs-hero p {
        font-size: 0.9rem;
        line-height: 1.55;
    }

    .fs-tag {
        font-size: 0.76rem;
        line-height: 1.5;
    }

    section[data-testid="stMain"] h1 {
        font-size: 1.65rem;
    }

    section[data-testid="stMain"] h2 {
        font-size: 1.25rem;
    }

    section[data-testid="stMain"] h3 {
        font-size: 1.05rem;
    }

    div[data-testid="stMetric"] {
        padding: 12px 10px;
    }

    div[data-testid="stMetricValue"] {
        font-size: 1.3rem;
        overflow-wrap: anywhere;
    }

    div[data-testid="stMetricLabel"] {
        font-size: 0.78rem;
    }

    .fs-station {
        padding: 14px 12px;
        gap: 8px;
        align-items: flex-start;
    }

    .fs-station-name {
        font-size: 0.88rem;
    }

    .fs-station-detail {
        font-size: 0.76rem;
    }

    .fs-station-price {
        font-size: 1.03rem;
    }

    .fs-info {
        padding: 15px;
    }

    div[data-testid="stDataFrame"] {
        max-width: 100%;
    }

}

</style>
""", unsafe_allow_html=True)

