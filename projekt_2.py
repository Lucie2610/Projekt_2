import mysql.connector
from mysql.connector import Error

# Funkce pro připojení k databázi
def pripojeni_db():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="90512643"
        )
        if connection.is_connected():
            return connection
        else:
            return None
    except Error as e:
        print("Chyba při připojení:", e)
        return None

# Funkce pro vytvoření tabulky, pokud neexistuje
def vytvoreni_tabulky(connection):
    try:
        cursor = connection.cursor()
        cursor.execute("CREATE DATABASE IF NOT EXISTS moje_databaze")
        cursor.execute("USE moje_databaze")
        create_table_query = """
        CREATE TABLE IF NOT EXISTS ukoly (
            id INT AUTO_INCREMENT PRIMARY KEY,
            nazev VARCHAR(100) NOT NULL,
            popis TEXT,
            stav ENUM('nezahájeno', 'probíhá', 'hotovo') DEFAULT 'nezahájeno',
            datum_vytvoreni DATE NOT NULL
        )
        """
        cursor.execute(create_table_query)
    except Error as e:
        print("Chyba při vytváření tabulky:", e)
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# Funkce pro přidání nového úkolu
def pridat_ukol():
    print("Přidání nového úkolu")
    nazev = input("Zadejte název úkolu: ").strip()
    if not nazev:
        print("Název nesmí být prázdný.")
        return
    popis = input("Zadejte popis úkolu: ").strip()
    if not popis:
        print("Popis nesmí být prázdný.")
        return

    connection = pripojeni_db()
    if connection is None:
        print("Nepodařilo se připojit k databázi.")
        return

    try:
        cursor = connection.cursor()
        cursor.execute("USE moje_databaze")
        query = """
        INSERT INTO ukoly (nazev, popis, stav, datum_vytvoreni)
        VALUES (%s, %s, 'nezahájeno', CURDATE())
        """
        cursor.execute(query, (nazev, popis))
        connection.commit()
        print("Úkol byl přidán.")
    except Error as e:
        print("Chyba při přidání úkolu:", e)
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# Testovací verze funkce pro přidání úkolu
def pridat_ukol_test(nazev, popis, databaze="moje_databaze"):
    if not nazev or not popis:
        return False
    connection = pripojeni_db()
    if connection is None:
        return False
    try:
        cursor = connection.cursor()
        cursor.execute(f"USE {databaze}")
        query = """
        INSERT INTO ukoly (nazev, popis, stav, datum_vytvoreni)
        VALUES (%s, %s, 'nezahájeno', CURDATE())
        """
        cursor.execute(query, (nazev, popis))
        connection.commit()
        return True
    except Exception as e:
        print("Chyba v pridat_ukol_test:", e)
        return False
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# Funkce pro zobrazení všech aktivních úkolů
def zobrazit_ukoly():
    print("Zobrazení aktivních úkolů")
    connection = pripojeni_db()
    if connection is None:
        print("Nepodařilo se připojit k databázi.")
        return
    try:
        cursor = connection.cursor()
        cursor.execute("USE moje_databaze")
        query = """
        SELECT id, nazev, popis, stav FROM ukoly
        WHERE stav IN ('nezahájeno', 'probíhá')
        """
        cursor.execute(query)
        ukoly = cursor.fetchall()
        if not ukoly:
            print("Žádné aktivní úkoly nejsou.")
        else:
            for ukol in ukoly:
                print(f"ID: {ukol[0]}, Název: {ukol[1]}, Stav: {ukol[3]}")
                print(f"Popis: {ukol[2]}")
                print("-" * 30)
    except Error as e:
        print("Chyba při načítání úkolů:", e)
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# Funkce pro aktualizaci stavu úkolu
def aktualizovat_ukol():
    print("Aktualizace stavu úkolu")
    connection = pripojeni_db()
    if connection is None:
        print("Nepodařilo se připojit k databázi.")
        return
    try:
        cursor = connection.cursor()
        cursor.execute("USE moje_databaze")
        cursor.execute("SELECT id, nazev, stav FROM ukoly")
        ukoly = cursor.fetchall()
        if not ukoly:
            print("Žádné úkoly nejsou k dispozici.")
            return
        for ukol in ukoly:
            print(f"ID: {ukol[0]}, Název: {ukol[1]}, Stav: {ukol[2]}")
        platne_id = [str(ukol[0]) for ukol in ukoly]
        while True:
            vybrane_id = input("Zadejte ID úkolu k aktualizaci: ").strip()
            if vybrane_id in platne_id:
                break
            print("Neplatné ID.")
        while True:
            print("1. Probíhá")
            print("2. Hotovo")
            nova_volba = input("Zadejte číslo nové volby: ")
            if nova_volba == "1":
                novy_stav = "probíhá"
                break
            elif nova_volba == "2":
                novy_stav = "hotovo"
                break
            print("Neplatná volba.")
        query = "UPDATE ukoly SET stav = %s WHERE id = %s"
        cursor.execute(query, (novy_stav, vybrane_id))
        connection.commit()
        print("Stav úkolu byl aktualizován.")
    except Error as e:
        print("Chyba při aktualizaci:", e)
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# Testovací verze funkce pro aktualizaci úkolu
def aktualizovat_ukol_test(ukol_id, novy_stav, databaze="moje_databaze"):
    if novy_stav not in ["probíhá", "hotovo"]:
        return False
    connection = pripojeni_db()
    if connection is None:
        return False
    try:
        cursor = connection.cursor()
        cursor.execute(f"USE {databaze}")
        query = "UPDATE ukoly SET stav = %s WHERE id = %s"
        cursor.execute(query, (novy_stav, ukol_id))
        connection.commit()
        if cursor.rowcount == 0:
            return False  # úkol s daným ID neexistuje
        return True
    except Exception as e:
        print("Chyba v aktualizovat_ukol_test:", e)
        return False
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# Funkce pro odstranění úkolu
def odstranit_ukol():
    print("Odstranění úkolu")
    connection = pripojeni_db()
    if connection is None:
        print("Nepodařilo se připojit k databázi.")
        return
    try:
        cursor = connection.cursor()
        cursor.execute("USE moje_databaze")
        cursor.execute("SELECT id, nazev FROM ukoly")
        ukoly = cursor.fetchall()
        if not ukoly:
            print("Žádné úkoly nejsou k dispozici.")
            return
        for ukol in ukoly:
            print(f"ID: {ukol[0]}, Název: {ukol[1]}")
        platne_id = [str(ukol[0]) for ukol in ukoly]
        while True:
            vybrane_id = input("Zadejte ID úkolu k odstranění: ").strip()
            if vybrane_id in platne_id:
                break
            print("Neplatné ID.")
        potvrzeni = input(f"Opravdu chcete úkol ID {vybrane_id} odstranit? (a/n): ").lower()
        if potvrzeni == "a":
            query = "DELETE FROM ukoly WHERE id = %s"
            cursor.execute(query, (vybrane_id,))
            connection.commit()
            print("Úkol byl odstraněn.")
        else:
            print("Odstranění zrušeno.")
    except Error as e:
        print("Chyba při odstranění:", e)
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# Testovací verze funkce pro odstranění úkolu
def odstranit_ukol_test(ukol_id, databaze="moje_databaze"):
    connection = pripojeni_db()
    if connection is None:
        return False
    try:
        cursor = connection.cursor()
        cursor.execute(f"USE {databaze}")
        query = "DELETE FROM ukoly WHERE id = %s"
        cursor.execute(query, (ukol_id,))
        connection.commit()
        if cursor.rowcount == 0:
            return False  # ID neexistuje
        return True
    except Exception as e:
        print("Chyba v odstranit_ukol_test:", e)
        return False
    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()

# Hlavní menu programu
def hlavni_menu():
    while True:
        print("\nHlavní menu:")
        print("1. Přidat úkol")
        print("2. Zobrazit úkol")
        print("3. Aktualizovat úkol")
        print("4. Odstranit úkol")
        print("5. Ukončit program")
        volba = input("Zadejte číslo volby (1-5): ")
        if volba == "1":
            pridat_ukol()
        elif volba == "2":
            zobrazit_ukoly()
        elif volba == "3":
            aktualizovat_ukol()
        elif volba == "4":
            odstranit_ukol()
        elif volba == "5":
            print("Program byl ukončen.")
            break
        else:
            print("Neplatná volba.")

if __name__ == "__main__":
    print("Spouštění programu...")
    conn = pripojeni_db()
    if conn:
        vytvoreni_tabulky(conn)
    hlavni_menu()
    