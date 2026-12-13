from business import pricing
from storage import data_access as data
from helpers import CasIntegration, panier, prix_par_plat, activer_pour_essai


class TestPromotion(CasIntegration):
    def test_I03_promotion_et_historique(self):
        carte = data.read_menu(1)
        self.commander(panier((101, 2), (102, 1)))
        premiere = self.lire_historiques()[0]
        self.assertEqual(premiere["total_cents"], 3150)

        activer_pour_essai(self)
        self.commander(panier((101, 2), (102, 1)))
        seconde, ancienne = self.lire_historiques()
        self.assertEqual((prix_par_plat(seconde), seconde["total_cents"]),
                         ({101: 1125, 102: 650}, 2900))
        self.assertEqual(ancienne, premiere)
        self.assertEqual(data.read_menu(1), carte)


class TestArrondiPromotion(CasIntegration):
    def test_I04_arrondi_unitaire(self):
        self.changer_prix(101, 1245)
        activer_pour_essai(self)
        self.commander(panier((101, 2)))
        commande = self.lire_historiques()[0]
        self.assertEqual((prix_par_plat(commande), commande["total_cents"]), ({101: 1121}, 2242))


class TestCommandePassee(CasIntegration):
    def test_I05_commande_conservee(self):
        reglage = activer_pour_essai(self)
        self.commander(panier((101, 1)))
        avant = self.lire_historiques()
        self.assertEqual((prix_par_plat(avant[0]), avant[0]["total_cents"]), ({101: 1125}, 1125))

        reglage.stop()
        self.changer_prix(101, 1300)
        self.assertEqual(self.lire_historiques(), avant)


class TestArrondiInferieur(CasIntegration):
    def test_I07_sous_la_moitie(self):
        self.changer_prix(101, 1246)
        activer_pour_essai(self)
        devis = pricing.quote_items(1, [{"dish_id": 101, "quantity": 2}])
        self.assertEqual(devis["data"]["items"][0]["unit_price_cents"], 1121)
        self.assertEqual(devis["data"]["total_cents"], 2242)
        self.assertEqual(self.lire_historiques(), [])
