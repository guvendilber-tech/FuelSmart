# ⛽ FuelSmart – Smarter tanken und Geld sparen

FuelSmart ist eine mit Python und Streamlit entwickelte Webanwendung zur Suche und zum Vergleich von Tankstellen und Kraftstoffpreisen in Deutschland. Ziel ist es, Nutzerinnen und Nutzern dabei zu helfen, günstige Tankstellen in ihrer Umgebung zu finden und ihre Tankkosten besser einzuschätzen.

## Funktionen

- Live-Tankstellensuche: Abruf aktueller Tankstelleninformationen und Kraftstoffpreise über die Tankerkönig-API.
- Kraftstoffauswahl: Super E5, Super E10 und Diesel.
- Standortsuche: Suche nach Städten sowie nach Straßen und Hausnummern.
- Suchradius: Eingrenzung der Tankstellen in der Umgebung.
- Preisvergleich: Sortierung der Ergebnisse nach Kraftstoffpreis oder Entfernung (Luftlinie).
- Kartenansicht: Darstellung gefundener Tankstellen auf einer interaktiven Karte.
- Tankkostenrechner: Berechnung von Tankkosten und möglichen Preisunterschieden.
- Favoriten: Speichern und Verwalten bevorzugter Tankstellen.
- Navigation: Öffnen von Tankstellen in Google Maps.
- Manuelle Tankstellenverwaltung: Hinzufügen und Löschen lokal gespeicherter Tankstellen.

## Verwendete Technologien

| Technologie | Zweck |
| --- | --- |
| Python | Programmiersprache und Anwendungslogik |
| Streamlit | Weboberfläche |
| SQLite (`sqlite3`) | Lokale Speicherung von Tankstellen und Favoriten |
| Pandas | Verarbeitung und Darstellung von Daten |
| Requests | HTTP-Anfragen an externe APIs |
| Tankerkönig-API | Tankstellen und aktuelle Kraftstoffpreise |
| OpenStreetMap Nominatim | Umwandlung von Adressen in Koordinaten |
| Open-Meteo Geocoding | Ergänzende Ortssuche, falls die Adresssuche kein Ergebnis liefert |
| Google Maps | Externe Navigation zu Tankstellen |

## Projektstruktur

```text
FuelSmart/
├── app.py                 # Streamlit-Oberfläche und Anwendungslogik
├── database.py            # SQLite-Datenbankfunktionen
├── tankerkonig.py         # API-Anfragen und Standortsuche
├── requirements.txt       # Python-Abhängigkeiten (falls vorhanden)
├── README.md              # Projektdokumentation
└── .streamlit/
    ├── config.toml        # Theme und Farben
    └── secrets.toml       # Lokaler API-Schlüssel (nicht veröffentlichen!)
```

Die SQLite-Datenbankdatei `fuelsmart.db` wird lokal verwendet. Sie ist nicht für die dauerhafte gemeinsame Datenspeicherung in einer öffentlich bereitgestellten Streamlit-App ausgelegt.

## Voraussetzungen

- Python 3.10 oder neuer
- Internetverbindung für die Live-Daten
- Ein gültiger API-Schlüssel von [Tankerkönig](https://creativecommons.tankerkoenig.de/)

## Installation und lokaler Start

1. Repository herunterladen oder klonen und im Terminal in den Projektordner wechseln:

```bash
cd FuelSmart
```

2. Benötigte Pakete installieren:

```bash
python3 -m pip install streamlit pandas requests pydeck
```

Falls eine vollständige `requirements.txt` vorhanden ist, können die Abhängigkeiten stattdessen so installiert werden:

```bash
python3 -m pip install -r requirements.txt
```

3. Tankerkönig-API-Schlüssel einrichten:

Im Projektordner den Unterordner `.streamlit` anlegen (falls nicht vorhanden) und darin die Datei `secrets.toml` erstellen:

```toml
TANKERKOENIG_API_KEY = "HIER_DEN_EIGENEN_API_SCHLUESSEL_EINTRAGEN"
```

Wichtig: Den echten API-Schlüssel nicht in einem öffentlichen GitHub-Repository veröffentlichen. Die Datei `.streamlit/secrets.toml` sollte in `.gitignore` stehen.

4. Anwendung starten:

```bash
python3 -m streamlit run app.py
```

Die Anwendung ist anschließend normalerweise unter http://localhost:8501 erreichbar.

## Öffentliche Bereitstellung

FuelSmart kann über Streamlit Community Cloud mit einem GitHub-Repository verbunden und veröffentlicht werden. Der API-Schlüssel muss dort separat in den App-Secrets hinterlegt werden; er darf nicht im öffentlichen Quellcode stehen.

## Aufbau und Datenfluss

1. Nutzer wählen einen Standort, einen Kraftstofftyp und einen Suchradius in der Streamlit-Oberfläche (`app.py`).
2. Die Standortsuche in `tankerkonig.py` wandelt die Eingabe in geografische Koordinaten um.
3. Die Tankerkönig-API liefert passende Tankstellen, Preise und Entfernungsangaben.
4. `app.py` bereitet die Daten für Ergebnisliste, Preisvergleich, Karte und Berechnungen auf.
5. `database.py` verwaltet lokal gespeicherte Tankstellen und Favoriten mithilfe von SQLite.

## Hinweise und Grenzen

- Die angezeigten Kraftstoffpreise hängen von der Verfügbarkeit und Aktualität der Tankerkönig-Daten ab.
- Die Sortierung nach Entfernung verwendet die Luftlinie, nicht die tatsächliche Fahrstrecke.
- Für API-Abfragen ist eine Internetverbindung erforderlich.
- Bei der öffentlichen Bereitstellung können lokal gespeicherte SQLite-Daten durch Neustarts oder erneute Bereitstellungen verloren gehen.

## Projektkontext

Entwickelt im Rahmen des Moduls "Internettechnologien" im Studiengang "Digital Business" an der Technischen Hochschule Ingolstadt.

Die Entwicklung erfolgte mit Unterstützung eines KI-Assistenten. Einsatzbereiche, eigene Tests und Korrekturen werden im separaten KI-Protokoll dokumentiert.
 