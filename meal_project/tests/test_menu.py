from helpers import CasIntegration, panier


class TestMenu(CasIntegration):
    def test_I08_modification_du_menu(self):
        carte = self.lire("/api/restaurants/1/menu")
        reponse = self.client.post("/api/restaurants/1/menu/102",
                                   json={"price_cents": 700, "available": False})
        self.assertEqual(reponse.status_code, 200)
        carte[1] = {"id": 102, "name": "Soup", "price_cents": 700, "available": False}
        self.assertEqual(self.lire("/api/restaurants/1/menu"), carte)

        reponse = self.client.post("/api/orders", json=panier((102, 1)))
        self.verifier_refus(reponse, 409, "DISH_UNAVAILABLE")
        self.changer_prix(102, 700)
        self.commander(panier((102, 1)))
        self.assertEqual(self.lire_historiques()[0]["total_cents"], 700)

    def test_I09_modification_refusee(self):
        carte = self.lire("/api/restaurants/1/menu")
        essais = [
            (101, {"price_cents": -1, "available": True}, 400, "INVALID_REQUEST"),
            (101, {"price_cents": 12.5, "available": True}, 400, "INVALID_REQUEST"),
            (101, {"price_cents": 1300}, 400, "INVALID_REQUEST"),
            (999, {"price_cents": 1300, "available": True}, 404, "NOT_FOUND"),
        ]
        for plat, contenu, statut, code in essais:
            with self.subTest(plat=plat, contenu=contenu):
                reponse = self.client.post(f"/api/restaurants/1/menu/{plat}", json=contenu)
                self.verifier_refus(reponse, statut, code)
        self.assertEqual(self.lire("/api/restaurants/1/menu"), carte)
