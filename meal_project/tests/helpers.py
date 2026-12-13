import unittest
from unittest.mock import patch

from app import app as application
from business import pricing
from storage import data_access as data

HISTORIQUE_CLIENT = "/api/orders?user_id=1"
HISTORIQUE_RESTAURANT = "/api/restaurants/1/orders"


def panier(*lignes):
    return {"user_id": 1, "restaurant_id": 1,
            "items": [{"dish_id": plat, "quantity": quantite} for plat, quantite in lignes]}


def prix_par_plat(commande):
    return {ligne["dish_id"]: ligne["unit_price_cents"] for ligne in commande["items"]}


def activer_pour_essai(cas):
    reglage = patch.object(pricing, "promotion_active", True)
    reglage.start()
    cas.addCleanup(reglage.stop)
    return reglage


class CasIntegration(unittest.TestCase):
    def setUp(self):
        data.reset()
        self.addCleanup(data.reset)
        self.client = application.test_client()

    def commander(self, commande):
        reponse = self.client.post("/api/orders", json=commande)
        self.assertEqual(reponse.status_code, 201)
        return reponse.get_json()["order_id"]

    def lire(self, chemin):
        reponse = self.client.get(chemin)
        self.assertEqual(reponse.status_code, 200)
        return reponse.get_json()

    def lire_historiques(self):
        clients = self.lire(HISTORIQUE_CLIENT)
        self.assertEqual(clients, self.lire(HISTORIQUE_RESTAURANT))
        return clients

    def verifier_refus(self, reponse, statut, code):
        self.assertEqual(reponse.status_code, statut)
        erreur = reponse.get_json()["error"]
        self.assertEqual(erreur["code"], code)
        self.assertTrue(erreur["message"])

    def changer_prix(self, plat, prix):
        reponse = self.client.post(f"/api/restaurants/1/menu/{plat}",
                                   json={"price_cents": prix, "available": True})
        self.assertEqual(reponse.status_code, 200)
