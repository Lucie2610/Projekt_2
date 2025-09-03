import unittest
from projekt_2 import (
    pripojeni_db,
    pridat_ukol_test,
    aktualizovat_ukol_test,
    odstranit_ukol_test
)

class TestUkoly(unittest.TestCase):

    def setUp(self):
        # připojení k databázi a vytvoření tabulky
        self.db = "test_databaze"
        conn = pripojeni_db()
        cur = conn.cursor()
        cur.execute("CREATE DATABASE IF NOT EXISTS test_databaze")
        cur.execute("USE test_databaze")
        cur.execute("""
            CREATE TABLE IF NOT EXISTS ukoly (
                id INT AUTO_INCREMENT PRIMARY KEY,
                nazev VARCHAR(100) NOT NULL,
                popis TEXT,
                stav ENUM('nezahájeno', 'probíhá', 'hotovo') DEFAULT 'nezahájeno',
                datum_vytvoreni DATE NOT NULL
            )
        """)
        conn.commit()
        cur.close()
        conn.close()

    def tearDown(self):
        # po každém testu smažu všechna data
        conn = pripojeni_db()
        cur = conn.cursor()
        cur.execute("USE test_databaze")
        cur.execute("DELETE FROM ukoly")
        conn.commit()
        cur.close()
        conn.close()

    def test_pridat_ukol_pozitivni(self):
        # zkusím přidat platný úkol
        ok = pridat_ukol_test("Domácí úkol", "Napsat test", self.db)
        self.assertTrue(ok)

    def test_pridat_ukol_negativni(self):
        # zadám prázdné údaje, to by nemělo projít
        ok = pridat_ukol_test("", "", self.db)
        self.assertFalse(ok)

    def test_aktualizovat_ukol_pozitivni(self):
        pridat_ukol_test("Přepsat kód", "Test aktualizace", self.db)
        conn = pripojeni_db()
        cur = conn.cursor()
        cur.execute("USE test_databaze")
        cur.execute("SELECT id FROM ukoly LIMIT 1")
        ukol_id = cur.fetchone()[0]
        cur.close()
        conn.close()
        ok = aktualizovat_ukol_test(ukol_id, "hotovo", self.db)
        self.assertTrue(ok)

    def test_aktualizovat_ukol_negativni(self):
        # zadám neexistující ID
        ok = aktualizovat_ukol_test(123456, "hotovo", self.db)
        self.assertFalse(ok)

    def test_odstranit_ukol_pozitivni(self):
        pridat_ukol_test("Smazat úkol", "Zkusmo", self.db)
        conn = pripojeni_db()
        cur = conn.cursor()
        cur.execute("USE test_databaze")
        cur.execute("SELECT id FROM ukoly LIMIT 1")
        ukol_id = cur.fetchone()[0]
        cur.close()
        conn.close()
        ok = odstranit_ukol_test(ukol_id, self.db)
        self.assertTrue(ok)

    def test_odstranit_ukol_negativni(self):
        # zkouším smazat něco, co neexistuje
        ok = odstranit_ukol_test(9999, self.db)
        self.assertFalse(ok)

if __name__ == "__main__":
    unittest.main()

