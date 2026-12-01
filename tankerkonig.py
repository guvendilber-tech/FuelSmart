
import requests


# ==========================================
# STANDORTSUCHE: STADT ODER GENAUE ADRESSE
# ==========================================

def ort_zu_koordinaten(ort):
    ort = ort.strip()

    if not ort:
        return None, None

    # Zuerst über OpenStreetMap nach dem
    # eingegebenen Standort suchen.
    url = "https://nominatim.openstreetmap.org/search"

    parameter = {
        "q": ort,
        "format": "json",
        "limit": 1,
        "countrycodes": "de",
        "addressdetails": 1
    }

    headers = {
        "User-Agent": "FuelSmart-Studentenprojekt/1.0"
    }

    try:
        antwort = requests.get(
            url,
            params=parameter,
            headers=headers,
            timeout=15
        )
        antwort.raise_for_status()

        ergebnisse = antwort.json()

        if ergebnisse:
            latitude = float(ergebnisse[0]["lat"])
            longitude = float(ergebnisse[0]["lon"])

            return latitude, longitude

    except (requests.RequestException, ValueError, KeyError) as fehler:
        print("Fehler bei der Adresssuche:", fehler)

    # Falls die genaue Suche nichts findet,
    # versuchen wir die bisherige Städtesuche.
    url = "https://geocoding-api.open-meteo.com/v1/search"

    parameter = {
        "name": ort,
        "count": 1,
        "language": "de",
        "format": "json"
    }

    try:
        antwort = requests.get(
            url,
            params=parameter,
            timeout=15
        )
        antwort.raise_for_status()

        daten = antwort.json()
        ergebnisse = daten.get("results", [])

        if not ergebnisse:
            return None, None

        latitude = ergebnisse[0]["latitude"]
        longitude = ergebnisse[0]["longitude"]

        return latitude, longitude

    except (requests.RequestException, ValueError, KeyError) as fehler:
        print("Fehler bei der Ortssuche:", fehler)
        return None, None


# ==========================================
# TANKSTELLEN ÜBER TANKERKÖNIG SUCHEN
# ==========================================

def tankstellen_suchen(
    api_key,
    lat,
    lng,
    radius=10,
    kraftstoff="all"
):
    api_url = "https://creativecommons.tankerkoenig.de/json/list.php"

    parameter = {
        "lat": lat,
        "lng": lng,
        "rad": radius,
        "sort": "price",
        "type": kraftstoff,
        "apikey": api_key
    }

    try:
        antwort = requests.get(
            api_url,
            params=parameter,
            timeout=15
        )
        antwort.raise_for_status()

        daten = antwort.json()

        if not daten.get("ok"):
            return None, daten.get(
                "message",
                "API-Anfrage fehlgeschlagen"
            )

        return daten.get("stations", []), None

    except requests.RequestException as fehler:
        return None, str(fehler)

    except ValueError:
        return None, "Ungültige Antwort von der API."


# ==========================================
# LIVE-PREISE FÜR FAVORITEN
# ==========================================

def favorit_preis_abrufen(api_key, tankstelle_id):
    url = "https://creativecommons.tankerkoenig.de/json/detail.php"

    parameter = {
        "id": tankstelle_id,
        "apikey": api_key
    }

    try:
        antwort = requests.get(
            url,
            params=parameter,
            timeout=15
        )
        antwort.raise_for_status()

        daten = antwort.json()

        if not daten.get("ok"):
            return None

        return daten.get("station")

    except (requests.RequestException, ValueError) as fehler:
        print("Fehler beim Abrufen des Favoriten:", fehler)
        return None


# ==========================================
# EINFACHER TEST
# ==========================================

if __name__ == "__main__":
    print("FuelSmart – Standortsuche testen")

    test_adresse = "Theresienstraße 12, Ingolstadt"

    lat, lng = ort_zu_koordinaten(test_adresse)

    if lat is not None:
        print("Standort gefunden!")
        print("Breitengrad:", lat)
        print("Längengrad:", lng)
    else:
        print("Standort konnte nicht gefunden werden.")

