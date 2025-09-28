# Repository pour l'accès aux données Pokémons stockées dans un fichier JSON
# Cette classe implémente l'interface PokemonRepositoryInterface

import json
from typing import List, Optional
from interfaces.pokemon_repository_interface import PokemonRepositoryInterface

class PokemonJsonRepository(PokemonRepositoryInterface):
    """
    Implémentation du repository pour les données stockées dans un fichier JSON.

    Cette classe respecte le contrat défini par PokemonRepositoryInterface
    et s'occupe spécifiquement de :
    - Lire les données depuis un fichier JSON
    - Maintenir les données en mémoire pour la performance
    - Gérer la génération automatique des IDs
    - Sauvegarder les nouveaux Pokémons

    Avantages de cette implémentation :
    - Simple à mettre en place (pas de base de données)
    - Données lisibles (format JSON)
    - Parfait pour le développement et les tests

    Inconvénients :
    - Données perdues si l'application redémarre
    - Pas de persistence des modifications
    - Pas de gestion de la concurrence

    Pour passer à une vraie base de données, il suffit de créer
    une nouvelle classe (ex: PokemonPostgreSQLRepository) qui
    implémente la même interface. Le reste du code ne change pas !
    """

    def __init__(self, fichier_json: str):
        """
        Initialise le repository avec le chemin du fichier JSON.

        Args:
            fichier_json (str): Chemin vers le fichier JSON contenant les Pokémons

        Ce constructeur :
        1. Stocke le chemin du fichier
        2. Charge immédiatement les données en mémoire
        3. Transforme la liste en dictionnaire indexé par ID

        Exemple d'utilisation:
            repository = PokemonJsonRepository("pokemons.json")
        """
        self.fichier_json = fichier_json
        # Chargement des données au démarrage pour la performance
        self._donnees_pokemon = self._charger_donnees()

    def _charger_donnees(self) -> dict:
        """
        Charge les données depuis le fichier JSON et les indexe par ID.

        Cette méthode privée (préfixe _) :
        1. Lit le fichier JSON
        2. Convertit la liste en dictionnaire {id: pokemon}
        3. Gère les erreurs de lecture

        Returns:
            dict: Dictionnaire indexé par ID {1: pokemon1, 2: pokemon2, ...}

        Pourquoi indexer par ID ?
        - Accès direct : O(1) au lieu de O(n)
        - Plus efficace pour rechercher un Pokémon par ID
        - Facilite les opérations CRUD

        Transformation :
        Avant : [pokemon1, pokemon2, pokemon3]
        Après : {1: pokemon1, 2: pokemon2, 3: pokemon3}
        """
        try:
            # Ouverture et lecture du fichier JSON
            with open(self.fichier_json, "r", encoding="utf-8") as fichier:
                pokemon_list = json.load(fichier)

            # Transformation de liste en dictionnaire indexé par ID
            # k+1 car les index de liste commencent à 0, mais on veut des IDs à partir de 1
            donnees_indexees = {}
            for index, pokemon in enumerate(pokemon_list):
                # Si le Pokémon n'a pas d'ID, on lui en assigne un
                if "id" not in pokemon or pokemon["id"] is None:
                    pokemon["id"] = index + 1
                donnees_indexees[pokemon["id"]] = pokemon

            print(f"✅ Chargement réussi: {len(donnees_indexees)} Pokémons depuis {self.fichier_json}")
            return donnees_indexees

        except FileNotFoundError:
            print(f"❌ Erreur: Fichier {self.fichier_json} non trouvé")
            return {}
        except json.JSONDecodeError as e:
            print(f"❌ Erreur de format JSON: {e}")
            return {}
        except Exception as e:
            print(f"❌ Erreur inattendue lors du chargement: {e}")
            return {}

    def obtenir_tous_pokemons(self) -> List[dict]:
        """
        Récupère tous les Pokémons sous forme de liste.

        Cette méthode implémente le contrat de l'interface.
        Elle convertit le dictionnaire interne en liste pour l'API.

        Returns:
            List[dict]: Liste de tous les Pokémons

        Pourquoi retourner une copie de la liste ?
        - Éviter les modifications accidentelles des données internes
        - Respecter le principe d'encapsulation
        - Sécuriser les données du repository

        Exemple d'utilisation:
            tous_les_pokemons = repository.obtenir_tous_pokemons()
            print(f"Il y a {len(tous_les_pokemons)} Pokémons")
        """
        # Conversion du dictionnaire en liste
        # list(dict.values()) extrait toutes les valeurs du dictionnaire
        return list(self._donnees_pokemon.values())

    def obtenir_pokemon_par_id(self, pokemon_id: int) -> Optional[dict]:
        """
        Récupère un Pokémon spécifique par son ID.

        Cette méthode utilise l'indexation par ID pour un accès rapide O(1).

        Args:
            pokemon_id (int): L'identifiant unique du Pokémon

        Returns:
            Optional[dict]: Le Pokémon trouvé, ou None si non trouvé

        Avantage de l'indexation :
        Au lieu de parcourir toute la liste (O(n)), on accède directement (O(1)).

        Exemple d'utilisation:
            pikachu = repository.obtenir_pokemon_par_id(25)
            if pikachu:
                print(f"Trouvé: {pikachu['name']}")
            else:
                print("Pokémon non trouvé")
        """
        # dict.get() retourne la valeur ou None si la clé n'existe pas
        return self._donnees_pokemon.get(pokemon_id)

    def sauvegarder_pokemon(self, pokemon_data: dict) -> dict:
        """
        Sauvegarde un nouveau Pokémon avec génération automatique d'ID.

        Cette méthode :
        1. Génère un nouvel ID unique
        2. Ajoute l'ID au Pokémon
        3. Stocke le Pokémon en mémoire
        4. Retourne le Pokémon avec son ID

        Args:
            pokemon_data (dict): Les données du Pokémon à sauvegarder

        Returns:
            dict: Le Pokémon sauvegardé avec son ID généré

        Stratégie de génération d'ID :
        - Prendre le plus grand ID existant + 1
        - Si aucun Pokémon, commencer à 1
        - Garantit l'unicité des IDs

        Exemple d'utilisation:
            nouveau_pokemon = {
                "name": "Mew",
                "types": ["Psychic"],
                "total": 600,
                ...
            }
            pokemon_cree = repository.sauvegarder_pokemon(nouveau_pokemon)
            print(f"Pokémon créé avec l'ID: {pokemon_cree['id']}")
        """
        # Génération d'un nouvel ID unique
        if self._donnees_pokemon:
            # max() trouve la plus grande clé (ID) existante
            nouvel_id = max(self._donnees_pokemon.keys()) + 1
        else:
            # Premier Pokémon, commencer à 1
            nouvel_id = 1

        # Création d'une copie des données pour éviter les modifications externes
        pokemon_a_sauvegarder = pokemon_data.copy()
        pokemon_a_sauvegarder["id"] = nouvel_id

        # Stockage en mémoire (dans notre dictionnaire indexé)
        self._donnees_pokemon[nouvel_id] = pokemon_a_sauvegarder

        print(f"✅ Pokémon '{pokemon_a_sauvegarder['name']}' créé avec l'ID {nouvel_id}")

        # Retour du Pokémon avec son ID pour confirmation
        return pokemon_a_sauvegarder

    def mettre_a_jour_pokemon(self, pokemon_id: int, pokemon_data: dict) -> Optional[dict]:
        """
        Met à jour un Pokémon existant.

        Args:
            pokemon_id (int): L'ID du Pokémon à mettre à jour
            pokemon_data (dict): Les nouvelles données

        Returns:
            Optional[dict]: Le Pokémon mis à jour, ou None si non trouvé

        Cette méthode :
        1. Vérifie que le Pokémon existe
        2. Met à jour les données en conservant l'ID
        3. Retourne le Pokémon mis à jour
        """
        # Vérification de l'existence
        if pokemon_id not in self._donnees_pokemon:
            return None

        # Mise à jour des données en conservant l'ID
        pokemon_mis_a_jour = pokemon_data.copy()
        pokemon_mis_a_jour["id"] = pokemon_id

        # Sauvegarde des modifications
        self._donnees_pokemon[pokemon_id] = pokemon_mis_a_jour

        print(f"✅ Pokémon ID {pokemon_id} mis à jour")
        return pokemon_mis_a_jour

    def supprimer_pokemon(self, pokemon_id: int) -> bool:
        """
        Supprime un Pokémon de la source de données.

        Args:
            pokemon_id (int): L'ID du Pokémon à supprimer

        Returns:
            bool: True si supprimé avec succès, False si non trouvé

        Cette méthode utilise dict.pop() qui :
        - Supprime et retourne l'élément si trouvé
        - Retourne None si non trouvé (avec default=None)
        """
        # dict.pop() supprime et retourne l'élément, ou None si inexistant
        pokemon_supprime = self._donnees_pokemon.pop(pokemon_id, None)

        if pokemon_supprime:
            print(f"✅ Pokémon '{pokemon_supprime['name']}' (ID {pokemon_id}) supprimé")
            return True
        else:
            print(f"❌ Pokémon ID {pokemon_id} non trouvé pour suppression")
            return False

    def rechercher_par_nom(self, nom: str) -> List[dict]:
        """
        Recherche des Pokémons par nom (recherche partielle, insensible à la casse).

        Cette méthode bonus permet de chercher des Pokémons par nom.
        Utile pour auto-complétion ou recherche textuelle.

        Args:
            nom (str): Le nom ou partie du nom à rechercher

        Returns:
            List[dict]: Liste des Pokémons dont le nom contient la chaîne recherchée

        Exemple d'utilisation:
            # Chercher tous les Pokémons contenant "char"
            results = repository.rechercher_par_nom("char")
            # Pourrait retourner: Charizard, Charmander, Charmeleon
        """
        nom_recherche = nom.lower()  # Conversion en minuscules pour recherche insensible à la casse
        resultats = []

        for pokemon in self._donnees_pokemon.values():
            if nom_recherche in pokemon["name"].lower():
                resultats.append(pokemon)

        print(f"🔍 Recherche '{nom}': {len(resultats)} résultats trouvés")
        return resultats

    def obtenir_statistiques(self) -> dict:
        """
        Retourne des statistiques sur la collection de Pokémons.

        Cette méthode bonus fournit des informations utiles sur les données.

        Returns:
            dict: Statistiques diverses sur la collection

        Exemple de retour:
        {
            "total_pokemons": 151,
            "types_uniques": ["Fire", "Water", "Grass", ...],
            "total_moyen": 456.7,
            "pokemon_le_plus_puissant": {"name": "Mewtwo", "total": 680}
        }
        """
        if not self._donnees_pokemon:
            return {"total_pokemons": 0}

        # Collecte des statistiques
        tous_les_pokemons = list(self._donnees_pokemon.values())
        tous_les_types = set()
        totaux = []

        for pokemon in tous_les_pokemons:
            # Collecte des types uniques
            tous_les_types.update(pokemon.get("types", []))
            # Collecte des totaux pour moyenne
            totaux.append(pokemon.get("total", 0))

        # Pokémon le plus puissant
        pokemon_le_plus_puissant = max(tous_les_pokemons, key=lambda p: p.get("total", 0))

        return {
            "total_pokemons": len(tous_les_pokemons),
            "types_uniques": sorted(list(tous_les_types)),
            "nombre_types": len(tous_les_types),
            "total_moyen": sum(totaux) / len(totaux) if totaux else 0,
            "total_maximum": max(totaux) if totaux else 0,
            "total_minimum": min(totaux) if totaux else 0,
            "pokemon_le_plus_puissant": pokemon_le_plus_puissant
        }