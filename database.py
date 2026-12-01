
import sqlite3
from pathlib import Path

# Datenbankdatei im FuelSmart-Ordner
DB_PATH = Path(__file__).with_name("fuelsmart.db")


# Datenbank verbinden
def connect_db():
    return sqlite3.connect(DB_PATH)


# Datenbank und Tabellen erstellen
def init_db():

    connection = connect_db()
    cursor = connection.cursor()

    # Tankstellen-Tabelle
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tankstellen (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            ort TEXT NOT NULL,
            e10 REAL NOT NULL,
            super REAL NOT NULL,
            diesel REAL NOT NULL
        )
    """)

    # Bisherige Favoriten-Tabelle
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS favoriten (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tankstelle_id INTEGER NOT NULL UNIQUE,
            FOREIGN KEY (tankstelle_id)
            REFERENCES tankstellen(id)
        )
    """)

    # Neue Tabelle für Tankerkönig-Live-Favoriten
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS api_favoriten (
            tankstelle_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            street TEXT,
            house_number TEXT,
            place TEXT,
            lat REAL,
            lng REAL
        )
    """)

    # Beispieldaten nur beim ersten Start einfügen
    cursor.execute("SELECT COUNT(*) FROM tankstellen")
    anzahl = cursor.fetchone()[0]

    if anzahl == 0:

        beispieldaten = [
            ("City Tankstelle", "Zentrum", 1.629, 1.689, 1.599),
            ("AutoFuel", "Nord", 1.659, 1.719, 1.619),
            ("Green Energy", "Süd", 1.619, 1.679, 1.589),
            ("Power Tank", "West", 1.679, 1.739, 1.639),
            ("Smart Oil", "Ost", 1.639, 1.699, 1.609)
        ]

        cursor.executemany("""
            INSERT INTO tankstellen
            (name, ort, e10, super, diesel)
            VALUES (?, ?, ?, ?, ?)
        """, beispieldaten)

    connection.commit()
    connection.close()


# Alle Tankstellen abrufen
def get_tankstellen():

    connection = connect_db()
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM tankstellen ORDER BY name")

    daten = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return daten


# Alle bisherigen Favoriten abrufen
def get_favoriten():

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT tankstelle_id FROM favoriten")

    daten = [row[0] for row in cursor.fetchall()]

    connection.close()

    return daten


# Bisherige Tankstelle als Favorit speichern
def add_favorit(tankstelle_id):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO favoriten (tankstelle_id)
        VALUES (?)
    """, (tankstelle_id,))

    connection.commit()
    connection.close()


# Bisherigen Favorit entfernen
def remove_favorit(tankstelle_id):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM favoriten
        WHERE tankstelle_id = ?
    """, (tankstelle_id,))

    connection.commit()
    connection.close()


# Neue Tankstelle speichern
def add_tankstelle(name, ort, e10, super_preis, diesel):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO tankstellen (name, ort, e10, super, diesel)
        VALUES (?, ?, ?, ?, ?)
    """, (name, ort, e10, super_preis, diesel))

    connection.commit()
    connection.close()


# Tankstelle löschen
def delete_tankstelle(tankstelle_id):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "DELETE FROM favoriten WHERE tankstelle_id = ?",
        (tankstelle_id,)
    )

    cursor.execute(
        "DELETE FROM tankstellen WHERE id = ?",
        (tankstelle_id,)
    )

    connection.commit()
    connection.close()


# Alle API-Favoriten abrufen
def get_api_favoriten():

    connection = connect_db()
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM api_favoriten
        ORDER BY name
    """)

    daten = [dict(row) for row in cursor.fetchall()]

    connection.close()

    return daten


# Tankerkönig-Tankstelle als Favorit speichern
def add_api_favorit(tankstelle):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO api_favoriten
        (tankstelle_id, name, street, house_number, place, lat, lng)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        str(tankstelle["id"]),
        tankstelle.get("name", "Unbekannte Tankstelle"),
        tankstelle.get("street", ""),
        tankstelle.get("houseNumber", ""),
        tankstelle.get("place", ""),
        tankstelle.get("lat"),
        tankstelle.get("lng")
    ))

    connection.commit()
    connection.close()


# API-Favorit entfernen
def remove_api_favorit(tankstelle_id):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM api_favoriten
        WHERE tankstelle_id = ?
    """, (str(tankstelle_id),))

    connection.commit()
    connection.close()


if __name__ == "__main__":

    init_db()

    print("FuelSmart-Datenbank erfolgreich erstellt!")

    print("\nGespeicherte Tankstellen:")

    for tankstelle in get_tankstellen():
        print(tankstelle["name"], "-", tankstelle["ort"])

    print("\nDatenbankpfad:", DB_PATH)
