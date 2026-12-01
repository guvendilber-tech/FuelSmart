import streamlit as st
from streamlit_autorefresh import st_autorefresh
import pandas as pd
import altair as alt
import database
import tankerkonig

from datetime import datetime
from pathlib import Path
from html import escape
from PIL import Image


# ==========================================
# APP-ICON UND SEITENEINSTELLUNGEN
# ==========================================

ICON_PATH = Path(__file__).with_name("fuelsmart_icon.png")

if ICON_PATH.is_file():
    with Image.open(ICON_PATH) as bild:
        app_icon = bild.copy()
else:
    app_icon = "⛽"

st.set_page_config(
    page_title="FuelSmart | Smarter tanken",
    page_icon=app_icon,
    layout="wide",
    initial_sidebar_state="expanded"
)

refresh_count = st_autorefresh(
    interval=5 * 60 * 1000,
    key="fuelsmart_auto_refresh"
)

database.init_db()


# ==========================================
# DESIGN
# ==========================================

st.markdown(
    """
<style>
:root {
    color-scheme: light;
}

.stApp {
    background-color: #f3f7fb;
    color: #14283c;
}

[data-testid="stSidebar"] {
    background: linear-gradient(
        165deg,
        #071b31 0%,
        #103757 100%
    );
}

[data-testid="stSidebar"] * {
    color: #f1f8fc;
}

[data-testid="stSidebar"] input,
[data-testid="stSidebar"] [data-baseweb="select"] * {
    color: #122d44 !important;
}

h1, h2, h3 {
    color: #102b46 !important;
}

[data-testid="stMetric"] {
    background: #ffffff;
    padding: 20px;
    border-radius: 18px;
    border: 1px solid #e1edf4;
    box-shadow: 0 7px 22px rgba(8,39,67,0.06);
}

[data-testid="stMetricValue"] {
    color: #087f82;
    font-weight: 750;
}

.stButton > button {
    border-radius: 11px;
    border-color: #b7d7df;
}

.stButton > button:hover {
    border-color: #00b8b6;
    color: #007f82;
}

[data-testid="stDataFrame"],
[data-testid="stAlert"] {
    border-radius: 14px;
}

.fs-hero {
    padding: 34px 32px;
    border-radius: 22px;
    background: linear-gradient(
        115deg,
        #071d34 0%,
        #123e5e 65%,
        #087e84 100%
    );
    color: #ffffff;
    margin-bottom: 25px;
}

.fs-hero h1 {
    color: #ffffff !important;
    font-size: clamp(2rem, 5vw, 3.2rem);
    font-weight: 750;
    line-height: 1.2;
    margin: 20px 0;
}

.fs-hero p {
    color: #d8eaf2;
    font-size: 16px;
}

.fs-tag {
    display: inline-block;
    background: rgba(0,218,206,.16);
    color: #90fff1;
    padding: 9px 14px;
    border-radius: 999px;
    margin-top: 20px;
}

.fs-price-wrap {
    max-height: 480px;
    overflow: auto;
    border: 1px solid #dce8f0;
    border-radius: 14px;
    background: #ffffff;
}

.fs-price-table {
    width: 100%;
    border-collapse: collapse;
    background: #ffffff !important;
    color: #14283c !important;
    font-size: 15px;
}

.fs-price-table th,
.fs-price-table td {
    padding: 12px 14px;
    border-bottom: 1px solid #dce8f0;
    text-align: left;
    color: #14283c !important;
    background: #ffffff !important;
}

.fs-price-table th {
    background: #e8f4f6 !important;
    font-weight: 700;
    position: sticky;
    top: 0;
}

.fs-price-table tr:hover td {
    background: #edf8fa !important;
}

@media (max-width: 700px) {
    .fs-hero {
        padding: 24px 20px;
        border-radius: 16px;
    }

    .fs-hero h1 {
        font-size: 2rem;
    }

    [data-testid="stMetric"] {
        padding: 15px;
    }
}

#MainMenu, footer {
    visibility: hidden;
}
</style>
    """,
    unsafe_allow_html=True
)


# ==========================================
# DATEN LADEN
# ==========================================

tankstellen = database.get_tankstellen()
favoriten = database.get_favoriten()
api_favoriten = database.get_api_favoriten()

api_favoriten_ids = [
    str(t["tankstelle_id"])
    for t in api_favoriten
]


# ==========================================
# SEITENLEISTE
# ==========================================

st.sidebar.title("⛽ FuelSmart")
st.sidebar.caption("SMARTER TANKEN · MEHR SPAREN")

seite = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Tankstellen",
        "Preisvergleich",
        "Tankkosten",
        "Favoriten",
        "Tankstelle hinzufügen"
    ]
)

kraftstoff = st.sidebar.selectbox(
    "Kraftstoff auswählen",
    ["e10", "super", "diesel"]
)

ort_suche = st.sidebar.text_input(
    "📍 Dein Standort",
    value="Ingolstadt"
)

umkreis = st.sidebar.selectbox(
    "Suchradius",
    [5, 10, 15, 20, 25],
    index=1,
    format_func=lambda km: f"{km} km"
)

st.sidebar.divider()
st.sidebar.subheader("🔄 Live-Preise")

aktualisieren = st.sidebar.button(
    "🔄 Preise aktualisieren"
)


# ==========================================
# AUTOMATISCHE LIVE-SUCHE
# ==========================================

suchparameter = (
    ort_suche.strip().lower(),
    umkreis,
    kraftstoff
)

neue_suche_noetig = (
    st.session_state.get("api_suchparameter")
    != suchparameter
)

zeit_refresh_noetig = (
    st.session_state.get("api_refresh_count")
    != refresh_count
)

if neue_suche_noetig or aktualisieren or zeit_refresh_noetig:

    with st.spinner("Lade aktuelle Tankstellenpreise..."):

        try:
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
                        kraftstoff=kraftstoff
                    )
                )

                if fehler:
                    st.session_state["api_status"] = (
                        f"Fehler: {fehler}"
                    )

                else:
                    st.session_state["api_tankstellen"] = (
                        api_ergebnisse or []
                    )

                    st.session_state["api_status"] = (
                        f"{len(api_ergebnisse or [])} "
                        "Tankstellen geladen"
                    )

                    st.session_state["letzte_aktualisierung"] = (
                        datetime.now().strftime("%H:%M:%S")
                    )

            else:
                st.session_state["api_status"] = (
                    "Standort konnte nicht gefunden werden."
                )

            st.session_state["api_suchparameter"] = (
                suchparameter
            )

        except Exception as fehler:
            st.session_state["api_status"] = (
                f"API-Fehler: {fehler}"
            )

st.session_state["api_refresh_count"] = refresh_count

api_daten = st.session_state.get(
    "api_tankstellen",
    []
)

letzte_aktualisierung = st.session_state.get(
    "letzte_aktualisierung"
)

if letzte_aktualisierung:
    st.sidebar.caption(
        f"🕒 Letzte Aktualisierung: "
        f"{letzte_aktualisierung} Uhr"
    )

st.sidebar.caption(
    st.session_state.get(
        "api_status",
        "Noch keine Live-Daten geladen."
    )
)

if st.sidebar.button("📍 Standort prüfen"):

    lat, lng = tankerkonig.ort_zu_koordinaten(
        ort_suche
    )

    if lat is not None:
        st.sidebar.success("Standort gefunden!")
        st.sidebar.write(f"Breitengrad: {lat}")
        st.sidebar.write(f"Längengrad: {lng}")

    else:
        st.sidebar.error(
            "Standort konnte nicht gefunden werden."
        )


# ==========================================
# HILFSFUNKTIONEN
# ==========================================

def gueltiger_preis(tankstelle):
    preis = tankstelle.get("price")

    return (
        isinstance(preis, (int, float))
        and preis > 0
    )


preis_daten = [
    t for t in api_daten
    if gueltiger_preis(t)
]


# ==========================================
# DASHBOARD
# ==========================================

if seite == "Dashboard":

    # HTML bewusst ohne Einrückung innerhalb
    # des Strings, damit kein Codekasten entsteht.

    dashboard_html = (
        '<div class="fs-hero">'
        '<div style="color:#75e8e4;font-weight:bold">'
        'FUELSMART · LIVE-SPRITPREISE'
        '</div>'
        '<h1>Smarter tanken.<br>Mehr sparen.</h1>'
        '<p>'
        'Vergleiche aktuelle Kraftstoffpreise, '
        'entdecke günstige Tankstellen und '
        'behalte deine Favoriten im Blick.'
        '</p>'
        '<span class="fs-tag">'
        f'📍 {escape(ort_suche)} · '
        f'{kraftstoff.upper()} · {umkreis} km'
        '</span>'
        '</div>'
    )

    st.markdown(
        dashboard_html,
        unsafe_allow_html=True
    )

    st.subheader("Dein Preisüberblick")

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

        col1.metric(
            "Tankstellen gefunden",
            len(api_daten)
        )

        col2.metric(
            "Günstigster Preis",
            f"{guenstigste['price']:.3f} €"
        )

        col3.metric(
            "Durchschnittspreis",
            f"{durchschnitt:.3f} €"
        )

        st.divider()

        st.subheader(
            "🏆 Top 3 – Günstigste Tankstellen"
        )

        top_drei = sorted(
            preis_daten,
            key=lambda t: t["price"]
        )[:3]

        for nummer, t in enumerate(top_drei, 1):

            with st.container(border=True):

                st.write(
                    f"**{nummer}. "
                    f"{t.get('name', 'Tankstelle')}**"
                )

                st.write(
                    f"📍 {t.get('place', 'Unbekannt')}"
                )

                st.metric(
                    "Preis pro Liter",
                    f"{t['price']:.3f} €"
                )

        st.success(
            f"Günstigste Tankstelle: "
            f"{guenstigste.get('name', 'Tankstelle')} "
            f"mit {guenstigste['price']:.3f} €."
        )

    else:
        st.info(
            "Noch keine Live-Preise vorhanden. "
            "Bitte Standort oder API-Verbindung überprüfen."
        )


# ==========================================
# TANKSTELLEN
# ==========================================

elif seite == "Tankstellen":

    st.title("⛽ Alle Tankstellen")
    st.write(
        "Finde günstige Tankstellen in deiner Umgebung."
    )

    if api_daten:

        sortierung_api = st.selectbox(
            "Tankstellen sortieren nach:",
            [
                "Günstigster Preis",
                "Kürzeste Entfernung"
            ]
        )

        if sortierung_api == "Günstigster Preis":

            api_daten_sortiert = sorted(
                api_daten,
                key=lambda t: (
                    not gueltiger_preis(t),
                    t["price"]
                    if gueltiger_preis(t)
                    else 999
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
                    else 999
                )
            )

        st.success(
            f"{len(api_daten_sortiert)} "
            "Tankstellen gefunden!"
        )

        st.subheader(
            "🗺️ Tankstellen auf der Karte"
        )

        karten_punkte = [
            {
                "lat": t["lat"],
                "lon": t["lng"]
            }
            for t in api_daten_sortiert
            if t.get("lat") is not None
            and t.get("lng") is not None
        ]

        if karten_punkte:

            st.map(
                pd.DataFrame(karten_punkte)
            )

        else:
            st.info(
                "Keine Kartenkoordinaten vorhanden."
            )

        for nummer, t in enumerate(
            api_daten_sortiert,
            1
        ):

            with st.container(border=True):

                st.subheader(
                    f"{nummer}. "
                    f"{t.get('name', 'Tankstelle')}"
                )

                adresse = (
                    f"{t.get('street', '')} "
                    f"{t.get('houseNumber', '')}, "
                    f"{t.get('place', '')}"
                )

                st.write(
                    f"📍 {adresse.strip(' ,')}"
                )

                entfernung = t.get("dist")

                if entfernung is not None:
                    st.write(
                        f"📏 Entfernung: "
                        f"{entfernung} km"
                    )

                if t.get("isOpen") is True:
                    st.write("🟢 Geöffnet")

                elif t.get("isOpen") is False:
                    st.write("🔴 Geschlossen")

                if gueltiger_preis(t):

                    st.metric(
                        "Preis pro Liter",
                        f"{t['price']:.3f} €"
                    )

                else:
                    st.info(
                        "Preis nicht verfügbar."
                    )

                api_id = str(
                    t.get("id", "")
                )

                if api_id:

                    if api_id in api_favoriten_ids:

                        if st.button(
                            "⭐ Aus Favoriten entfernen",
                            key=f"api_entfernen_{api_id}"
                        ):

                            database.remove_api_favorit(
                                api_id
                            )

                            st.rerun()

                    else:

                        if st.button(
                            "☆ Zu Favoriten hinzufügen",
                            key=f"api_hinzufuegen_{api_id}"
                        ):

                            database.add_api_favorit(t)

                            st.rerun()

    else:
        st.info(
            "Noch keine Live-Tankstellen gefunden."
        )

    st.divider()

    st.subheader(
        "💾 Gespeicherte Tankstellen"
    )

    if tankstellen:

        suchtext = st.text_input(
            "🔎 Tankstelle oder Ort suchen"
        )

        gefilterte = [
            t for t in tankstellen
            if (
                suchtext.lower()
                in t["name"].lower()
                or
                suchtext.lower()
                in t["ort"].lower()
            )
        ]

        orte = sorted(
            set(
                t["ort"]
                for t in gefilterte
            )
        )

        ort_filter = st.selectbox(
            "Nach Ort filtern",
            ["Alle Orte"] + orte
        )

        if ort_filter != "Alle Orte":

            gefilterte = [
                t for t in gefilterte
                if t["ort"] == ort_filter
            ]

        sortierung = st.selectbox(
            "Sortierung",
            [
                "Name",
                "Günstigste zuerst",
                "Teuerste zuerst"
            ]
        )

        if sortierung == "Name":

            gefilterte.sort(
                key=lambda t: t["name"].lower()
            )

        elif sortierung == "Günstigste zuerst":

            gefilterte.sort(
                key=lambda t: t[kraftstoff]
            )

        else:

            gefilterte.sort(
                key=lambda t: t[kraftstoff],
                reverse=True
            )

        for t in gefilterte:

            with st.container(border=True):

                st.subheader(
                    t["name"]
                )

                st.write(
                    f"📍 {t['ort']}"
                )

                st.metric(
                    f"{kraftstoff.upper()}-Preis",
                    f"{t[kraftstoff]:.3f} €"
                )

                tankstelle_id = t["id"]

                if tankstelle_id in favoriten:

                    if st.button(
                        "⭐ Favorit entfernen",
                        key=f"entfernen_{tankstelle_id}"
                    ):

                        database.remove_favorit(
                            tankstelle_id
                        )

                        st.rerun()

                else:

                    if st.button(
                        "☆ Favorit hinzufügen",
                        key=f"favorit_{tankstelle_id}"
                    ):

                        database.add_favorit(
                            tankstelle_id
                        )

                        st.rerun()

                if st.checkbox(
                    "Löschen vorbereiten",
                    key=f"check_{tankstelle_id}"
                ):

                    if st.button(
                        "🗑️ Tankstelle endgültig löschen",
                        key=f"loeschen_{tankstelle_id}"
                    ):

                        database.delete_tankstelle(
                            tankstelle_id
                        )

                        st.rerun()

        csv = (
            pd.DataFrame(gefilterte)
            .to_csv(index=False)
            .encode("utf-8-sig")
        )

        st.download_button(
            "📥 Tankstellen als CSV herunterladen",
            data=csv,
            file_name="fuelsmart_tankstellen.csv",
            mime="text/csv"
        )

    else:
        st.info(
            "Noch keine eigenen Tankstellen gespeichert."
        )


# ==========================================
# PREISVERGLEICH
# ==========================================

elif seite == "Preisvergleich":

    st.title("📊 Preisvergleich")

    st.write(
        f"Vergleiche aktuelle "
        f"{kraftstoff.upper()}-Preise."
    )

    if preis_daten:

        sortierte = sorted(
            preis_daten,
            key=lambda t: t["price"]
        )

        # Tabelle mit festen Farben
        # statt Streamlit-Dataframe-Theme.

        tabellenzeilen = ""

        for t in sortierte:

            name = escape(
                str(
                    t.get(
                        "name",
                        "Unbekannt"
                    )
                )
            )

            ort = escape(
                str(
                    t.get(
                        "place",
                        "Unbekannt"
                    )
                )
            )

            preis_text = (
                f"{t['price']:.3f} €"
            )

            tabellenzeilen += (
                "<tr>"
                f"<td>{name}</td>"
                f"<td>{ort}</td>"
                f"<td>{preis_text}</td>"
                "</tr>"
            )

        html_tabelle = (
            '<div class="fs-price-wrap">'
            '<table class="fs-price-table">'
            '<thead>'
            '<tr>'
            '<th>Tankstelle</th>'
            '<th>Ort</th>'
            '<th>Preis (€)</th>'
            '</tr>'
            '</thead>'
            f'<tbody>{tabellenzeilen}</tbody>'
            '</table>'
            '</div>'
        )

        st.markdown(
            html_tabelle,
            unsafe_allow_html=True
        )

        st.divider()

        st.subheader(
            "📊 Preisübersicht"
        )

        diagramm = pd.DataFrame([
            {
                "Tankstelle": t.get(
                    "name",
                    "Unbekannt"
                ),
                "Preis": t["price"]
            }
            for t in sortierte[:10]
        ])

        # Eigenes Diagramm mit festen
        # Farben für Balken und Beschriftung.

        chart = (
            alt.Chart(
                diagramm,
                background="#ffffff"
            )
            .mark_bar(
                color="#00B8B0"
            )
            .encode(
                x=alt.X(
                    "Tankstelle:N",
                    sort="-y",
                    title="Tankstelle",
                    axis=alt.Axis(
                        labelColor="#14283c",
                        titleColor="#14283c",
                        labelAngle=-35
                    )
                ),
                y=alt.Y(
                    "Preis:Q",
                    title="Preis (€)",
                    axis=alt.Axis(
                        labelColor="#14283c",
                        titleColor="#14283c"
                    )
                ),
                tooltip=[
                    alt.Tooltip(
                        "Tankstelle:N",
                        title="Tankstelle"
                    ),
                    alt.Tooltip(
                        "Preis:Q",
                        title="Preis (€)",
                        format=".3f"
                    )
                ]
            )
            .properties(
                height=340
            )
            .configure_view(
                stroke=None
            )
            .configure_axis(
                gridColor="#e1edf4",
                domainColor="#a8bdc9",
                tickColor="#a8bdc9"
            )
        )

        st.altair_chart(
            chart,
            use_container_width=True,
            theme=None
        )

        st.divider()

        guenstigste = sortierte[0]
        teuerste = sortierte[-1]

        st.subheader(
            "💰 Ersparnis berechnen"
        )

        liter = st.number_input(
            "Wie viele Liter möchtest du tanken?",
            min_value=1.0,
            value=50.0,
            step=1.0
        )

        ersparnis = (
            teuerste["price"]
            - guenstigste["price"]
        ) * liter

        col1, col2 = st.columns(2)

        col1.metric(
            "Günstigster Preis",
            f"{guenstigste['price']:.3f} €"
        )

        col2.metric(
            "Teuerster Preis",
            f"{teuerste['price']:.3f} €"
        )

        st.success(
            f"Du kannst bis zu "
            f"{ersparnis:.2f} € sparen, "
            f"wenn du {liter:.0f} Liter bei "
            f"{guenstigste.get('name', 'der günstigsten Tankstelle')} "
            f"statt bei "
            f"{teuerste.get('name', 'der teuersten Tankstelle')} "
            f"tankst."
        )

    else:
        st.warning(
            "Keine Live-Preise vorhanden."
        )


# ==========================================
# TANKKOSTEN
# ==========================================

elif seite == "Tankkosten":

    st.title(
        "🧮 Tankkosten berechnen"
    )

    st.write(
        "Berechne die Kosten deiner Tankfüllung."
    )

    liter = st.number_input(
        "Wie viele Liter möchtest du tanken?",
        min_value=1.0,
        value=50.0,
        step=1.0
    )

    live_preise = [
        t["price"]
        for t in preis_daten
    ]

    standard_preis = (
        min(live_preise)
        if live_preise
        else 1.629
    )

    preis = st.number_input(
        "Preis pro Liter in Euro",
        min_value=0.01,
        value=float(standard_preis),
        step=0.001,
        format="%.3f"
    )

    gesamtkosten = (
        liter * preis
    )

    st.metric(
        "Gesamtkosten",
        f"{gesamtkosten:.2f} €"
    )


# ==========================================
# FAVORITEN
# ==========================================

elif seite == "Favoriten":

    st.title(
        "⭐ Deine Favoriten"
    )

    st.subheader(
        "🌍 Deine Live-Tankstellen"
    )

    api_favoriten = (
        database.get_api_favoriten()
    )

    if api_favoriten:

        api_key = st.secrets.get(
            "TANKERKOENIG_API_KEY",
            ""
        )

        if st.button(
            "🔄 Favoritenpreise aktualisieren"
        ):

            st.session_state[
                "favoriten_preise"
            ] = {}

        if (
            "favoriten_preise"
            not in st.session_state
        ):

            st.session_state[
                "favoriten_preise"
            ] = {}

        for t in api_favoriten:

            api_id = str(
                t["tankstelle_id"]
            )

            if (
                api_id not in
                st.session_state["favoriten_preise"]
            ):

                if api_key:

                    live_tankstelle = (
                        tankerkonig.favorit_preis_abrufen(
                            api_key,
                            api_id
                        )
                    )

                else:
                    live_tankstelle = None

                st.session_state[
                    "favoriten_preise"
                ][api_id] = live_tankstelle

            live_tankstelle = (
                st.session_state[
                    "favoriten_preise"
                ][api_id]
            )

            with st.container(border=True):

                st.subheader(
                    t["name"]
                )

                adresse = (
                    f"{t.get('street', '')} "
                    f"{t.get('house_number', '')}, "
                    f"{t.get('place', '')}"
                )

                st.write(
                    f"📍 {adresse.strip(' ,')}"
                )

                if live_tankstelle:

                    preis = live_tankstelle.get(
                        kraftstoff
                    )

                    if (
                        isinstance(
                            preis,
                            (int, float)
                        )
                        and preis > 0
                    ):

                        st.metric(
                            f"Aktueller "
                            f"{kraftstoff.upper()}-Preis",
                            f"{preis:.3f} €"
                        )

                    else:
                        st.info(
                            "Kein aktueller Preis verfügbar."
                        )

                else:
                    st.info(
                        "Live-Preis konnte nicht geladen werden."
                    )

                if st.button(
                    "⭐ Aus Favoriten entfernen",
                    key=f"api_fav_seite_{api_id}"
                ):

                    database.remove_api_favorit(
                        api_id
                    )

                    st.session_state[
                        "favoriten_preise"
                    ].pop(
                        api_id,
                        None
                    )

                    st.rerun()

    else:
        st.info(
            "Noch keine Live-Tankstellen "
            "als Favorit gespeichert."
        )

    st.divider()

    st.subheader(
        "💾 Deine selbst gespeicherten Tankstellen"
    )

    eigene_favoriten = [
        t for t in tankstellen
        if t["id"] in favoriten
    ]

    if eigene_favoriten:

        for t in eigene_favoriten:

            with st.container(border=True):

                st.subheader(
                    t["name"]
                )

                st.write(
                    f"📍 Ort: {t['ort']}"
                )

                st.metric(
                    "Gespeicherter Preis",
                    f"{t[kraftstoff]:.3f} €"
                )

                if st.button(
                    "Aus Favoriten entfernen",
                    key=f"eigener_fav_{t['id']}"
                ):

                    database.remove_favorit(
                        t["id"]
                    )

                    st.rerun()

    else:
        st.info(
            "Noch keine eigenen Favoriten gespeichert."
        )


# ==========================================
# TANKSTELLE HINZUFÜGEN
# ==========================================

elif seite == "Tankstelle hinzufügen":

    st.title(
        "➕ Neue Tankstelle hinzufügen"
    )

    st.write(
        "Hier kannst du eine eigene "
        "Tankstelle speichern."
    )

    with st.form(
        "tankstelle_formular"
    ):

        name = st.text_input(
            "Name der Tankstelle"
        )

        ort = st.text_input(
            "Ort"
        )

        e10 = st.number_input(
            "E10 Preis (€)",
            min_value=0.01,
            value=1.629,
            step=0.001,
            format="%.3f"
        )

        super_preis = st.number_input(
            "Super Preis (€)",
            min_value=0.01,
            value=1.689,
            step=0.001,
            format="%.3f"
        )

        diesel = st.number_input(
            "Diesel Preis (€)",
            min_value=0.01,
            value=1.599,
            step=0.001,
            format="%.3f"
        )

        abgesendet = (
            st.form_submit_button(
                "Tankstelle speichern"
            )
        )

        if abgesendet:

            if (
                name.strip()
                and ort.strip()
            ):

                database.add_tankstelle(
                    name.strip(),
                    ort.strip(),
                    e10,
                    super_preis,
                    diesel
                )

                st.success(
                    "Tankstelle wurde "
                    "erfolgreich gespeichert!"
                )

                st.rerun()

            else:
                st.error(
                    "Bitte Name und Ort eingeben."
                )
