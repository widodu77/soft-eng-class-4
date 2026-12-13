from storage import data_access as data
from helpers import CasIntegration, panier


class TestCommandeAcceptee(CasIntegration):
    def test_I01_enregistrement(self):
        carte = data.read_menu(1)
        identifiant = self.commander(panier((101, 2), (102, 1)))

        historique = self.lire_historiques()
        self.assertEqual(len(historique), 1)
        commande = historique[0]
        self.assertEqual(commande["id"], identifiant)
        self.assertEqual((commande["user_id"], commande["restaurant_id"]), (1, 1))
        self.assertTrue(commande["created_at"].endswith("Z"))
        self.assertEqual(commande["items"], [
            {"dish_id": 101, "name": "Vegetable bowl", "quantity": 2, "unit_price_cents": 1250},
            {"dish_id": 102, "name": "Soup", "quantity": 1, "unit_price_cents": 650}])
        self.assertEqual(commande["total_cents"], 3150)
        self.assertEqual(data.read_menu(1), carte)


class TestCommandeRefusee(CasIntegration):
    def test_I02_aucune_ecriture_partielle(self):
        self.commander(panier((102, 1)))
        historique = self.lire_historiques()
        self.assertEqual(len(historique), 1)
        carte = data.read_menu(1)

        reponse = self.client.post("/api/orders", json=panier((101, 1), (103, 1)))
        self.verifier_refus(reponse, 409, "DISH_UNAVAILABLE")
        self.assertEqual(self.lire_historiques(), historique)
        self.assertEqual(data.read_menu(1), carte)


class TestQuantiteLimite(CasIntegration):
    def test_I06_quantite_99_et_100(self):
        self.commander(panier((102, 99)))
        historique = self.lire_historiques()
        self.assertEqual(historique[0]["total_cents"], 64350)

        reponse = self.client.post("/api/orders", json=panier((102, 100)))
        self.verifier_refus(reponse, 400, "INVALID_REQUEST")
        self.assertEqual(self.lire_historiques(), historique)


class TestCommandesInvalides(CasIntegration):
    def test_I10_commandes_invalides(self):
        essais = [
            (panier(), 400, "INVALID_REQUEST"),
            (panier((101, 0)), 400, "INVALID_REQUEST"),
            (panier((101, True)), 400, "INVALID_REQUEST"),
            (panier((101, 1), (101, 2)), 400, "INVALID_REQUEST"),
            ({"user_id": 1, "restaurant_id": 1}, 400, "INVALID_REQUEST"),
            (panier((201, 1)), 404, "NOT_FOUND"),
            ({**panier((101, 1)), "user_id": 99}, 404, "NOT_FOUND"),
            ({**panier((101, 1)), "restaurant_id": 99}, 404, "NOT_FOUND"),
        ]
        for commande, statut, code in essais:
            with self.subTest(commande=commande):
                reponse = self.client.post("/api/orders", json=commande)
                self.verifier_refus(reponse, statut, code)
        self.assertEqual(self.lire_historiques(), [])

    def test_I11_corps_illisible(self):
        reponse = self.client.post("/api/orders", data="hello", content_type="text/plain")
        self.verifier_refus(reponse, 415, "UNSUPPORTED_MEDIA_TYPE")
        reponse = self.client.post("/api/orders", data="{", content_type="application/json")
        self.verifier_refus(reponse, 400, "INVALID_REQUEST")
        self.assertEqual(self.lire_historiques(), [])
