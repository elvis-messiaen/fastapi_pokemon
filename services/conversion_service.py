# Service spécialisé dans la conversion de données
# Ce service gère toutes les conversions entre formats de données

from typing import List
from models.pokemon import Pokemon

class ConversionService:
    """
    Service spécialisé dans la conversion de données.

    Responsabilité unique : Ce service ne fait QUE des conversions.
    Il transforme les données d'un format à un autre :
    - Dictionnaire -> Objet Pokemon
    - Objet Pokemon -> Dictionnaire
    - Liste de dictionnaires -> Liste d'objets Pokemon
    - Validation et nettoyage des données

    Avantages de cette séparation :
    - Logique de conversion centralisée
    - Facilite les tests unitaires
    - Réutilisable dans différents contextes
    - Évolution indépendante des formats

    Analogie : C'est comme un traducteur spécialisé.
    Il connaît parfaitement les deux langues (formats)
    et sait faire la traduction dans les deux sens.
    """

    def convertir_en_objets_pokemon(self, donnees_pokemon: List[dict]) -> List[Pokemon]:
        """
        Convertit une liste de dictionnaires en liste d'objets Pokemon.

        Cette méthode est le point d'entrée principal pour convertir
        les données brutes (depuis repository) en objets métier.

        Args:
            donnees_pokemon (List[dict]): Liste des Pokémons sous forme de dictionnaires

        Returns:
            List[Pokemon]: Liste d'objets Pokemon validés et enrichis

        Processus de conversion :
        1. Validation de chaque dictionnaire
        2. Nettoyage et normalisation des données
        3. Création de l'objet Pokemon
        4. Gestion des erreurs de conversion

        Exemple d'utilisation :
            donnees_brutes = [
                {"id": 1, "name": "Bulbasaur", "types": ["Grass", "Poison"], ...},
                {"id": 2, "name": "Ivysaur", "types": ["Grass", "Poison"], ...}
            ]
            pokemons = service.convertir_en_objets_pokemon(donnees_brutes)
        """
        if not donnees_pokemon:
            print("ℹ️  Aucune donnée à convertir")
            return []

        print(f"🔄 Conversion de {len(donnees_pokemon)} Pokémons en objets métier")

        objets_pokemon = []
        erreurs_conversion = 0

        for index, donnees in enumerate(donnees_pokemon):
            try:
                # Conversion individuelle avec validation
                pokemon_objet = self.convertir_dict_en_pokemon(donnees)
                objets_pokemon.append(pokemon_objet)

            except Exception as e:
                # Gestion des erreurs de conversion
                nom_pokemon = donnees.get("name", f"Pokémon #{index}")
                print(f"❌ Erreur de conversion pour {nom_pokemon}: {e}")
                erreurs_conversion += 1

        # Rapport de conversion
        succes = len(objets_pokemon)
        print(f"✅ Conversion terminée: {succes} succès, {erreurs_conversion} erreurs")

        return objets_pokemon

    def convertir_dict_en_pokemon(self, donnees: dict) -> Pokemon:
        """
        Convertit un dictionnaire en objet Pokemon avec validation.

        Cette méthode :
        1. Valide la présence des champs obligatoires
        2. Nettoie et normalise les données
        3. Applique les transformations métier nécessaires
        4. Crée l'objet Pokemon

        Args:
            donnees (dict): Dictionnaire contenant les données d'un Pokémon

        Returns:
            Pokemon: Objet Pokemon validé et enrichi

        Raises:
            ValueError: Si les données sont invalides ou incomplètes

        Exemple d'utilisation :
            donnees = {"id": 25, "name": "pikachu", "types": ["electric"], ...}
            pikachu = service.convertir_dict_en_pokemon(donnees)
        """
        # Validation des données d'entrée
        donnees_validees = self._valider_donnees_pokemon(donnees)

        # Nettoyage et normalisation
        donnees_nettoyees = self._nettoyer_donnees_pokemon(donnees_validees)

        # Création de l'objet Pokemon
        try:
            pokemon = Pokemon.from_dict(donnees_nettoyees)
            return pokemon

        except Exception as e:
            nom = donnees.get("name", "Inconnu")
            raise ValueError(f"Impossible de créer l'objet Pokemon pour '{nom}': {e}")

    def convertir_pokemon_en_dict(self, pokemon: Pokemon) -> dict:
        """
        Convertit un objet Pokemon en dictionnaire.

        Utile pour :
        - Sauvegarder en base de données
        - Sérialiser en JSON pour l'API
        - Logs et débogage

        Args:
            pokemon (Pokemon): Objet Pokemon à convertir

        Returns:
            dict: Dictionnaire représentant le Pokémon

        Exemple d'utilisation :
            pikachu = Pokemon(name="Pikachu", ...)
            donnees = service.convertir_pokemon_en_dict(pikachu)
            # Peut être sauvegardé ou envoyé via API
        """
        if not pokemon:
            raise ValueError("Objet Pokemon vide ou None")

        try:
            # Utilisation de la méthode to_dict() du modèle
            return pokemon.to_dict()

        except Exception as e:
            raise ValueError(f"Erreur lors de la conversion de {pokemon.name}: {e}")

    def _valider_donnees_pokemon(self, donnees: dict) -> dict:
        """
        Valide que les données contiennent les champs obligatoires.

        Args:
            donnees (dict): Données à valider

        Returns:
            dict: Données validées (copie de l'original)

        Raises:
            ValueError: Si des champs obligatoires manquent
        """
        if not isinstance(donnees, dict):
            raise ValueError("Les données doivent être un dictionnaire")

        # Liste des champs obligatoires
        champs_obligatoires = [
            "name", "types", "total", "hp", "attack", "defense",
            "attack_special", "defense_special", "speed"
        ]

        # Vérification de la présence des champs
        champs_manquants = []
        for champ in champs_obligatoires:
            if champ not in donnees or donnees[champ] is None:
                champs_manquants.append(champ)

        if champs_manquants:
            nom = donnees.get("name", "Pokémon inconnu")
            raise ValueError(f"Champs manquants pour {nom}: {', '.join(champs_manquants)}")

        # Validation des types de données
        self._valider_types_donnees(donnees)

        return donnees.copy()

    def _valider_types_donnees(self, donnees: dict):
        """
        Valide que les données ont les bons types.

        Args:
            donnees (dict): Données à valider

        Raises:
            ValueError: Si les types de données sont incorrects
        """
        nom = donnees.get("name", "Pokémon inconnu")

        # Validation du nom
        if not isinstance(donnees["name"], str) or not donnees["name"].strip():
            raise ValueError(f"Le nom doit être une chaîne non vide pour {nom}")

        # Validation des types
        if not isinstance(donnees["types"], list) or not donnees["types"]:
            raise ValueError(f"Les types doivent être une liste non vide pour {nom}")

        # Validation des statistiques numériques
        stats_numeriques = ["total", "hp", "attack", "defense", "attack_special", "defense_special", "speed"]
        for stat in stats_numeriques:
            valeur = donnees[stat]
            if not isinstance(valeur, (int, float)) or valeur < 0:
                raise ValueError(f"La statistique '{stat}' doit être un nombre positif pour {nom}")

        # Validation de l'ID si présent
        if "id" in donnees and donnees["id"] is not None:
            if not isinstance(donnees["id"], (int, float)) or donnees["id"] < 1:
                raise ValueError(f"L'ID doit être un nombre entier positif pour {nom}")

        # Validation de evolution_id si présent
        if "evolution_id" in donnees and donnees["evolution_id"] is not None:
            if not isinstance(donnees["evolution_id"], (int, float)) or donnees["evolution_id"] < 1:
                raise ValueError(f"L'evolution_id doit être un nombre entier positif pour {nom}")

    def _nettoyer_donnees_pokemon(self, donnees: dict) -> dict:
        """
        Nettoie et normalise les données d'un Pokémon.

        Args:
            donnees (dict): Données à nettoyer

        Returns:
            dict: Données nettoyées et normalisées

        Nettoyages appliqués :
        - Normalisation du nom (première lettre majuscule)
        - Normalisation des types (première lettre majuscule)
        - Conversion des nombres en entiers
        - Suppression des espaces superflus
        """
        donnees_nettoyees = donnees.copy()

        # Nettoyage du nom
        nom = str(donnees_nettoyees["name"]).strip()
        donnees_nettoyees["name"] = nom.capitalize()  # Première lettre majuscule

        # Nettoyage des types
        types_nettoyes = []
        for type_pokemon in donnees_nettoyees["types"]:
            type_nettoye = str(type_pokemon).strip().capitalize()
            if type_nettoye and type_nettoye not in types_nettoyes:
                types_nettoyes.append(type_nettoye)

        donnees_nettoyees["types"] = types_nettoyes

        # Conversion des statistiques en entiers
        stats_numeriques = ["total", "hp", "attack", "defense", "attack_special", "defense_special", "speed"]
        for stat in stats_numeriques:
            donnees_nettoyees[stat] = int(donnees_nettoyees[stat])

        # Conversion de l'ID si présent
        if "id" in donnees_nettoyees and donnees_nettoyees["id"] is not None:
            donnees_nettoyees["id"] = int(donnees_nettoyees["id"])

        # Conversion de evolution_id si présent
        if "evolution_id" in donnees_nettoyees and donnees_nettoyees["evolution_id"] is not None:
            donnees_nettoyees["evolution_id"] = int(donnees_nettoyees["evolution_id"])

        return donnees_nettoyees

    def convertir_pour_api(self, pokemons: List[Pokemon]) -> List[dict]:
        """
        Convertit des objets Pokemon en format optimisé pour l'API.

        Cette méthode peut appliquer des transformations spécifiques à l'API :
        - Ajout de champs calculés
        - Renommage de champs
        - Formatage spécial

        Args:
            pokemons (List[Pokemon]): Liste d'objets Pokemon

        Returns:
            List[dict]: Liste de dictionnaires optimisés pour l'API

        Exemple d'enrichissement :
        - Ajout du champ "puissant" (booléen)
        - Ajout du champ "type_principal"
        - Formatage des noms en titre
        """
        resultats = []

        for pokemon in pokemons:
            donnees_api = self.convertir_pokemon_en_dict(pokemon)

            # Enrichissements pour l'API
            donnees_api["puissant"] = pokemon.est_puissant()
            donnees_api["type_principal"] = pokemon.obtenir_type_principal()
            donnees_api["peut_evoluer"] = pokemon.peut_evoluer()
            donnees_api["moyenne_stats"] = round(pokemon.calculer_moyenne_stats(), 1)

            resultats.append(donnees_api)

        return resultats

    def obtenir_statistiques_conversion(self, donnees_brutes: List[dict]) -> dict:
        """
        Fournit des statistiques sur la qualité des données à convertir.

        Args:
            donnees_brutes (List[dict]): Données brutes à analyser

        Returns:
            dict: Statistiques sur la qualité des données

        Exemple de retour :
        {
            "total_entrees": 151,
            "entrees_valides": 149,
            "entrees_invalides": 2,
            "champs_manquants": {"name": 1, "hp": 1},
            "taux_succes": 98.7
        }
        """
        if not donnees_brutes:
            return {"total_entrees": 0}

        total = len(donnees_brutes)
        valides = 0
        invalides = 0
        champs_manquants = {}

        for donnees in donnees_brutes:
            try:
                self._valider_donnees_pokemon(donnees)
                valides += 1
            except ValueError as e:
                invalides += 1
                # Analyse des erreurs pour statistiques
                if "manquants" in str(e):
                    # Extraction des champs manquants (parsing basique)
                    erreur_str = str(e)
                    if ":" in erreur_str:
                        champs_partie = erreur_str.split(":")[-1].strip()
                        for champ in champs_partie.split(","):
                            champ = champ.strip()
                            champs_manquants[champ] = champs_manquants.get(champ, 0) + 1

        taux_succes = (valides / total * 100) if total > 0 else 0

        return {
            "total_entrees": total,
            "entrees_valides": valides,
            "entrees_invalides": invalides,
            "champs_manquants": champs_manquants,
            "taux_succes": round(taux_succes, 1)
        }