
import streamlit as st
from streamlit_autorefresh import st_autorefresh
import pandas as pd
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

print("ICON-DATEI:", ICON_PATH)
print("ICON GEFUNDEN:", ICON_PATH.is_file())

if ICON_PATH.is_file():
    try:
        app_icon = Image.open(ICON_PATH).convert("RGBA")
    except Exception:
        app_icon = "⛽"
else:
    app_icon = "⛽"

st.set_page_config(
    page_title="FuelSmart | Smarter tanken",
    page_icon=app_icon,
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# AUTOMATISCHE AKTUALISIERUNG
# ==========================================

refresh_count = st_autorefresh(
    interval=5 * 60 * 1000,
    key="fuelsmart_auto_refresh"
)

database.init_db()


# ==========================================
# MODERN & PREMIUM DESIGN
# ==========================================

st.markdown("""
<style>

:root {
    --navy: #0B2545;
    --navy-dark: #071B33;
    --turquoise: #00B8B0;
    --background: #F3F7FA;
    --white: #FFFFFF;
}

.stApp {
    background-color: var(--background);
    color: var(--navy);
}

h1, h2, h3 {
    color: var(--navy) !important;
    font-weight: 700 !important;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        var(--navy-dark) 0%,
        var(--navy) 100%
    ) !important;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] label {
    color: var(--white) !important;
}

section[data-testid="stSidebar"] [role="radiogroup"] label {
    border-radius: 10px;
    padding: 8px;
}

section[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background-color: #163C5B;
}

section[data-testid="stSidebar"] input[type="radio"] {
    accent-color: var(--turquoise);
}

section[data-testid="stSidebar"] .stButton button {
    background-color: var(--turquoise) !important;
    color: var(--navy-dark) !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    width: 100%;
}

section[data-testid="stSidebar"] .stButton button p {
    color: var(--navy-dark) !important;
}

section[data-testid="stSidebar"] .stButton button:hover {
    background-color: #00D3C9 !important;
    color: var(--navy-dark) !important;
}

section[data-testid="stSidebar"] .stButton button:hover p {
    color: var(--navy-dark) !important;
}

div[data-testid="stMetric"] {
    background-color: var(--white);
    padding: 20px;
    border-radius: 16px;
    border: 1px solid #E1EAF0;
    box-shadow: 0 5px 18px rgba(11, 37, 69, 0.06);
}

div[data-testid="stMetricValue"] {
    color: var(--navy) !important;
    font-weight: 800;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 16px;
}

section[data-testid="stMain"] .stButton button[kind="primary"] {
    background-color: var(--turquoise);
    color: var(--navy-dark);
    border: none;
    border-radius: 10px;
}

input {
    border-radius: 9px !important;
}

hr {
    border-color: #DCE7ED;
}

.fs-hero {
    padding: 34px 32px;
    border-radius: 22px;
    background: linear-gradient(
        115deg,
        #071B33 0%,
        #123E5E 65%,
        #087E84 100%
    );
    margin-bottom: 25px;
    box-shadow: 0 12px 30px rgba(8, 39, 67, 0.13);
}

.fs-hero h1 {
    color: #FFFFFF !important;
    font-size: clamp(2rem, 5vw, 3.2rem);
    margin: 8px 0 12px;
}

.fs-hero p {
    color: #D8EAF2;
    font-size: 1.02rem;
}

.fs-eyebrow {
    color: #75E8E4;
    font-weight: 750;
    letter-spacing: 0.13em;
    font-size: 0.75rem;
}

.fs-tag {
    display: inline-block;
    background: rgba(0, 218, 206, 0.16);
    color: #90FFF1;
    padding: 7px 12px;
    border-radius: 999px;
    margin-top: 15px;
    font-size: 0.82rem;
}

[data-testid="stStatusWidget"] {
    display: none !important;
}

#MainMenu {
    visibility: hidden;
}

footer {
    visibility: hidden;
}

@media (max-width: 768px) {
    div[data-testid="stMetric"] {
        padding: 14px;
    }

    h1 {
        font-size: 1.8rem !important;
    }

    .fs-hero {
        padding: 24px 20px;
        border-radius: 16px;
    }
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
        and preis > 0
    )


def preis_text(preis):
    if gueltiger_preis(preis):
        return f"{preis:.3f} €"
    return "Kein Preis verfügbar"


def adresse_api(t):
    teile = [
        str(t.get("street") or "").strip(),
        str(t.get("houseNumber") or "").strip()
    ]

    strasse = " ".join(x for x in teile if x)
    ort = str(t.get("place") or "").strip()

    return ", ".join(x for x in [strasse, ort] if x)


# ==========================================
# DATENBANK LADEN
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


# ==========================================
# LIVE-API
# ==========================================

st.sidebar.divider()
st.sidebar.subheader("🔄 Live-Preise")

suchparameter = (
    ort_suche.strip().lower(),
    umkreis,
    kraftstoff
)

aktualisieren = st.sidebar.button(
    "🔄 Preise aktualisieren"
)

neue_suche_noetig = (
    "api_suchparameter" not in st.session_state
    or st.session_state["api_suchparameter"] != suchparameter
)

zeit_refresh_noetig = (
    st.session_state.get("api_refresh_count") != refresh_count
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

                st.session_state["api_suchparameter"] = (
                    suchparameter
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

            st.session_state["api_suchparameter"] = (
                suchparameter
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
        "🕒 Letzte Preisaktualisierung: "
        f"{letzte_aktualisierung} Uhr"
    )

st.sidebar.caption(
    st.session_state.get(
        "api_status",
        "Noch keine Live-Daten geladen."
    )
)


# ==========================================
# STANDORT PRÜFEN
# ==========================================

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
# DASHBOARD
# ==========================================

if seite == "Dashboard":

    sicherer_ort = escape(ort_suche)

    st.markdown(
        f"""
        <div class="fs-hero">
            <div class="fs-eyebrow">
                FUELSMART · LIVE-SPRITPREISE
            </div>
            <h1>Smarter tanken.<br>Mehr sparen.</h1>
            <p>
                Vergleiche aktuelle Kraftstoffpreise,
                entdecke günstige Tankstellen und
                behalte deine Favoriten im Blick.
            </p>
            <span class="fs-tag">
                📍 {sicherer_ort}
                &nbsp;·&nbsp;
                {kraftstoff.upper()}
                &nbsp;·&nbsp;
                {umkreis} km
            </span>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.subheader("Dein Preisüberblick")

    preis_daten = [
        t for t in api_daten
        if gueltiger_preis(t.get("price"))
    ]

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
            preis_text(guenstigste["price"])
        )

        col3.metric(
            "Durchschnittspreis",
            f"{durchschnitt:.3f} €"
        )

        st.divider()

        st.subheader("🏆 Top 3 – Günstigste Tankstellen")

        top_tankstellen = sorted(
            preis_daten,
            key=lambda t: t["price"]
        )[:3]

        for platz, t in enumerate(
            top_tankstellen,
            start=1
        ):

            with st.container(border=True):

                links, rechts = st.columns([3, 1])

                with links:
                    st.markdown(
                        f"**{platz}. "
                        f"{t.get('name', 'Tankstelle')}**"
                    )

                    st.caption(
                        f"📍 {t.get('place', 'Unbekannter Ort')}"
                    )

                with rechts:
                    st.metric(
                        "Preis / Liter",
                        preis_text(t["price"])
                    )

        st.success(
            "Günstigste Tankstelle: "
            f"{guenstigste.get('name', 'Tankstelle')} "
            f"mit {guenstigste['price']:.3f} € pro Liter."
        )

        st.caption(
            "Live-Daten aus deiner letzten erfolgreichen API-Suche."
        )

    else:
        st.info(
            "Noch keine Live-Daten vorhanden. "
            "Bitte überprüfe deine Standortangabe "
            "oder aktualisiere die Preise."
        )


# ==========================================
# TANKSTELLEN
# ==========================================

elif seite == "Tankstellen":

    st.title("⛽ Alle Tankstellen")

    st.write(
        "Entdecke Tankstellen in deiner Umgebung "
        "und vergleiche ihre Preise."
    )

    st.subheader("🌍 Tankstellen in deiner Umgebung")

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

        st.success(
            f"{len(api_daten_sortiert)} "
            "Tankstellen gefunden!"
        )

        st.subheader("🗺️ Tankstellen auf der Karte")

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

            karten_daten = pd.DataFrame(
                karten_punkte
            )

            st.map(karten_daten)

        else:
            st.info(
                "Für diese Tankstellen sind keine "
                "Kartenkoordinaten vorhanden."
            )

        st.subheader("Tankstellen im Überblick")

        for nummer, t in enumerate(
            api_daten_sortiert,
            start=1
        ):

            with st.container(border=True):

                links, rechts = st.columns([3, 1])

                with links:

                    st.subheader(
                        f"{nummer}. "
                        f"{t.get('name', 'Tankstelle')}"
                    )

                    st.write(
                        f"📍 {adresse_api(t)}"
                    )

                    entfernung = t.get("dist")

                    if entfernung is not None:
                        st.write(
                            f"📏 Entfernung: {entfernung} km"
                        )

                    if t.get("isOpen") is True:
                        st.write("🟢 Geöffnet")

                    elif t.get("isOpen") is False:
                        st.write("🔴 Geschlossen")

                    else:
                        st.write(
                            "ℹ️ Öffnungsstatus unbekannt"
                        )

                with rechts:

                    st.metric(
                        "Preis pro Liter",
                        preis_text(t.get("price"))
                    )

                    api_id = str(t.get("id", ""))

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
                            key=f"api_favorit_{api_id}"
                        ):
                            database.add_api_favorit(t)
                            st.rerun()

    else:
        st.info(
            "Noch keine Live-Daten vorhanden. "
            "Bitte Standort und API-Verbindung überprüfen."
        )

    # --------------------------------------
    # SELBST GESPEICHERTE TANKSTELLEN
    # --------------------------------------

    st.divider()
    st.subheader("💾 Gespeicherte Tankstellen")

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

        ort_filter = st.selectbox(
            "Nach Ort filtern",
            ["Alle Orte"] + orte
        )

        if ort_filter != "Alle Orte":

            gefilterte_tankstellen = [
                t for t in gefilterte_tankstellen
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

            guenstigste = min(
                gefilterte_tankstellen,
                key=lambda t: t[kraftstoff]
            )

            st.success(
                "Günstigste gespeicherte Tankstelle: "
                f"{guenstigste['name']} – "
                f"{guenstigste[kraftstoff]:.3f} €"
            )

            for tankstelle in gefilterte_tankstellen:

                with st.container(border=True):

                    st.subheader(
                        tankstelle["name"]
                    )

                    st.write(
                        f"📍 Ort: {tankstelle['ort']}"
                    )

                    st.metric(
                        f"{kraftstoff.upper()} pro Liter",
                        f"{tankstelle[kraftstoff]:.3f} €"
                    )

                    tankstelle_id = tankstelle["id"]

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
                            "☆ Zu Favoriten hinzufügen",
                            key=f"favorit_{tankstelle_id}"
                        ):
                            database.add_favorit(
                                tankstelle_id
                            )
                            st.rerun()

                    if st.checkbox(
                        "Löschen vorbereiten",
                        key=f"loeschen_check_{tankstelle_id}"
                    ):

                        if st.button(
                            "🗑️ Tankstelle endgültig löschen",
                            key=f"loeschen_{tankstelle_id}"
                        ):
                            database.delete_tankstelle(
                                tankstelle_id
                            )
                            st.rerun()

        else:
            st.warning(
                "Keine passenden Tankstellen gefunden."
            )

        st.subheader("📥 Tankstellen exportieren")

        export_daten = pd.DataFrame(
            gefilterte_tankstellen
        )

        csv = export_daten.to_csv(
            index=False
        ).encode("utf-8-sig")

        st.download_button(
            label="Tankstellen als CSV herunterladen",
            data=csv,
            file_name="fuelsmart_tankstellen.csv",
            mime="text/csv"
        )

    else:
        st.info(
            "Es sind noch keine Tankstellen gespeichert."
        )


# ==========================================
# PREISVERGLEICH
# ==========================================

elif seite == "Preisvergleich":

    st.title("📊 Preisvergleich")

    st.write(
        f"Vergleich der {kraftstoff.upper()}-Preise "
        "aller verfügbaren Tankstellen."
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

        st.subheader("🏆 Günstigste Tankstellen")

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

        st.subheader("📊 Preisübersicht")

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
            diagramm_daten.set_index(
                "Tankstelle"
            )
        )

        guenstigste = sortierte_tankstellen[0]
        teuerste = sortierte_tankstellen[-1]

        st.divider()
        st.subheader("💰 Ersparnis berechnen")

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
            preis_text(guenstigste["price"])
        )

        col2.metric(
            "Teuerster Preis",
            preis_text(teuerste["price"])
        )

        st.success(
            f"Du kannst bis zu {ersparnis:.2f} € sparen, "
            f"wenn du {liter:.0f} Liter bei "
            f"{guenstigste.get('name', 'der günstigsten Tankstelle')} "
            "statt bei der teuersten Tankstelle tankst."
        )

    else:
        st.warning(
            "Keine Live-Preise vorhanden."
        )


# ==========================================
# TANKKOSTEN
# ==========================================

elif seite == "Tankkosten":

    st.title("🧮 Tankkosten berechnen")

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
        for t in api_daten
        if gueltiger_preis(t.get("price"))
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

    gesamtkosten = liter * preis

    st.metric(
        "Gesamtkosten",
        f"{gesamtkosten:.2f} €"
    )

    st.caption(
        "Der angezeigte Standardpreis basiert "
        "auf dem günstigsten verfügbaren Live-Preis. "
        "Ohne Live-Daten wird ein Beispielpreis verwendet."
    )


# ==========================================
# FAVORITEN
# ==========================================

elif seite == "Favoriten":

    st.title("⭐ Deine Favoriten")

    st.subheader("🌍 Deine Live-Tankstellen")

    api_favoriten = database.get_api_favoriten()

    if api_favoriten:

        api_key = st.secrets.get(
            "TANKERKOENIG_API_KEY",
            ""
        )

        if st.button(
            "🔄 Favoritenpreise aktualisieren"
        ):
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

                st.subheader(
                    tankstelle["name"]
                )

                adresse = (
                    f"{tankstelle.get('street', '')} "
                    f"{tankstelle.get('house_number', '')}, "
                    f"{tankstelle.get('place', '')}"
                )

                st.write(
                    f"📍 {adresse.strip(' ,')}"
                )

                if live_tankstelle:

                    preis = live_tankstelle.get(
                        kraftstoff
                    )

                    if gueltiger_preis(preis):

                        st.metric(
                            f"Aktueller "
                            f"{kraftstoff.upper()}-Preis",
                            preis_text(preis)
                        )

                    else:
                        st.info(
                            "Für diesen Kraftstoff ist "
                            "aktuell kein Preis verfügbar."
                        )

                    if live_tankstelle.get(
                        "isOpen"
                    ) is False:

                        st.warning(
                            "Diese Tankstelle ist "
                            "aktuell geschlossen."
                        )

                else:
                    st.info(
                        "Der Live-Preis konnte nicht "
                        "abgerufen werden. Versuche es "
                        "über 'Favoritenpreise "
                        "aktualisieren' erneut."
                    )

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
            "als Favorit gespeichert."
        )

    st.divider()

    st.subheader(
        "💾 Deine selbst gespeicherten Tankstellen"
    )

    favoriten_tankstellen = [
        t for t in tankstellen
        if t["id"] in favoriten
    ]

    if favoriten_tankstellen:

        for tankstelle in favoriten_tankstellen:

            with st.container(border=True):

                st.subheader(
                    tankstelle["name"]
                )

                st.write(
                    f"📍 Ort: {tankstelle['ort']}"
                )

                st.metric(
                    "Gespeicherter Preis",
                    f"{tankstelle[kraftstoff]:.3f} €"
                )

                if st.button(
                    "Aus Favoriten entfernen",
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
            "als Favorit gespeichert."
        )


# ==========================================
# TANKSTELLE HINZUFÜGEN
# ==========================================

elif seite == "Tankstelle hinzufügen":

    st.title("➕ Neue Tankstelle hinzufügen")

    st.write(
        "Hier kannst du eine eigene Tankstelle "
        "mit gespeicherten Preisen anlegen."
    )

    with st.form("tankstelle_formular"):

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

        abgesendet = st.form_submit_button(
            "Tankstelle speichern"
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
                    "Tankstelle wurde erfolgreich gespeichert!"
                )

                st.rerun()

            else:
                st.error(
                    "Bitte Name und Ort eingeben."
                )

