
import requests


def ort_zu_koordinaten(ort):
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

    except requests.RequestException as fehler:
        print("Fehler bei der Ortssuche:", fehler)
        return None, None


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


if __name__ == "__main__":
    print("FuelSmart – Tankstellensuche testen")

    lat, lng = ort_zu_koordinaten("Ingolstadt")

    if lat is not None:
        print("Standort gefunden!")

        api_key = "00000000-0000-0000-0000-000000000002"

        tankstellen, fehler = tankstellen_suchen(
            api_key,
            lat,
            lng,
            radius=10,
            kraftstoff="e10"
        )

        if fehler:
            print("Fehler:", fehler)
        else:
            print("Gefundene Tankstellen:", len(tankstellen))

            for tankstelle in tankstellen:
                print(tankstelle)

    else:
        print("Ort konnte nicht gefunden werden.")

def favorit_preis_abrufen(api_key, tankstelle_id):
    import requests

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

