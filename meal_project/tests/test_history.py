from helpers import CasIntegration, panier


class TestHistoriques(CasIntegration):
    def test_I12_tri_et_separation(self):
        premiere = self.commander(panier((101, 1)))
        deuxieme = self.commander(panier((102, 1)))
        autre = self.commander({"user_id": 2, "restaurant_id": 2,
                                "items": [{"dish_id": 201, "quantity": 1}]})

        self.assertEqual([c["id"] for c in self.lire_historiques()], [deuxieme, premiere])
        self.assertEqual([c["id"] for c in self.lire("/api/orders?user_id=2")], [autre])
        self.assertEqual(self.lire("/api/orders?user_id=3"), [])
        reponse = self.client.get("/api/orders?user_id=99")
        self.verifier_refus(reponse, 404, "NOT_FOUND")
