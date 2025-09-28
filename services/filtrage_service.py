# Service spécialisé dans le filtrage des Pokémons
# Ce service encapsule toute la logique de filtrage pour respecter le principe de responsabilité unique

from typing import List
from models.criteres_recherche import CriteresRecherche

class FiltrageService:
    """
    Service spécialisé dans le filtrage des Pokémons.

    Responsabilité unique : Ce service ne fait QUE du filtrage.
    Il ne s'occupe pas de :
    - Récupérer les données (c'est le rôle du repository)
    - Trier les résultats (c'est le rôle du TriService)
    - Convertir en objets métier (c'est le rôle du ConversionService)

    Avantages de cette séparation :
    - Code plus lisible et maintenable
    - Tests unitaires plus faciles
    - Réutilisable dans d'autres contextes
    - Évolution indépendante de chaque logique

    Analogie : C'est comme un employé spécialisé dans le tri du courrier.
    Il ne fait que ça, mais il le fait très bien.
    """

    def appliquer_filtres(self, pokemons: List[dict], criteres: CriteresRecherche) -> List[dict]:
        """
        Applique tous les filtres de recherche sur une liste de Pokémons.

        Cette méthode orchestre l'application de tous les filtres possibles.
        Elle appelle les méthodes spécialisées pour chaque type de filtre.

        Args:
            pokemons (List[dict]): Liste des Pokémons à filtrer
            criteres (CriteresRecherche): Objet contenant tous les critères de filtrage

        Returns:
            List[dict]: Liste filtrée des Pokémons

        Stratégie de filtrage :
        1. Commencer avec tous les Pokémons
        2. Appliquer chaque filtre successivement
        3. Chaque filtre réduit la liste
        4. Retourner la liste finale

        Exemple d'utilisation:
            criteres = CriteresRecherche(types="Fire", total_minimum=500)
            pokemons_filtres = service.appliquer_filtres(tous_les_pokemons, criteres)
        """
        # Commencer avec une copie de la liste pour éviter les modifications
        resultats = pokemons.copy()

        print(f"🔍 Début du filtrage avec {len(resultats)} Pokémons")

        # Application successive de chaque filtre
        if criteres.types:
            resultats = self._filtrer_par_types(resultats, criteres.types)
            print(f"   Après filtre types '{criteres.types}': {len(resultats)} Pokémons")

        if criteres.evolution:
            resultats = self._filtrer_par_evolution(resultats, criteres.evolution)
            print(f"   Après filtre évolution '{criteres.evolution}': {len(resultats)} Pokémons")

        if criteres.total_minimum:
            resultats = self._filtrer_par_total_minimum(resultats, criteres.total_minimum)
            print(f"   Après filtre total minimum {criteres.total_minimum}: {len(resultats)} Pokémons")

        if criteres.total_maximum:
            resultats = self._filtrer_par_total_maximum(resultats, criteres.total_maximum)
            print(f"   Après filtre total maximum {criteres.total_maximum}: {len(resultats)} Pokémons")

        print(f"✅ Filtrage terminé: {len(resultats)} Pokémons correspondent aux critères")
        return resultats

    def _filtrer_par_types(self, pokemons: List[dict], types_recherches: str) -> List[dict]:
        """
        Filtre les Pokémons par leurs types.

        Cette méthode supporte la recherche multi-types :
        - "Fire" : Pokémons de type Fire
        - "Fire,Water" : Pokémons ayant TOUS les types Fire ET Water

        Args:
            pokemons (List[dict]): Liste des Pokémons à filtrer
            types_recherches (str): Types recherchés, séparés par virgules

        Returns:
            List[dict]: Pokémons ayant tous les types recherchés

        Logique utilisée :
        1. Convertir la chaîne en ensemble de types : "Fire,Water" -> {"Fire", "Water"}
        2. Pour chaque Pokémon, vérifier si ses types contiennent tous les types recherchés
        3. Utiliser issubset() pour vérifier l'inclusion

        Exemple :
            Pokémon: types=["Fire", "Flying"]
            Recherche: "Fire" -> Match ✅
            Recherche: "Fire,Flying" -> Match ✅
            Recherche: "Fire,Water" -> Pas de match ❌
        """
        # Conversion de la chaîne en ensemble pour vérification d'inclusion
        ensemble_types_recherches = set(types_recherches.split(","))

        pokemon_filtres = []
        for pokemon in pokemons:
            # Récupération des types du Pokémon
            types_pokemon = set(pokemon.get("types", []))

            # Vérification que tous les types recherchés sont présents
            if ensemble_types_recherches.issubset(types_pokemon):
                pokemon_filtres.append(pokemon)

        return pokemon_filtres

    def _filtrer_par_evolution(self, pokemons: List[dict], filtre_evolution: str) -> List[dict]:
        """
        Filtre les Pokémons selon leur capacité d'évolution.

        Args:
            pokemons (List[dict]): Liste des Pokémons à filtrer
            filtre_evolution (str): "true" pour ceux qui évoluent, "false" pour ceux qui n'évoluent pas

        Returns:
            List[dict]: Pokémons correspondant au critère d'évolution

        Logique d'évolution :
        - Un Pokémon peut évoluer s'il a un champ "evolution_id" non null
        - Un Pokémon n'évolue pas s'il n'a pas de champ "evolution_id" ou si celui-ci est null

        Cas d'usage :
        - "true" : Chercher les Pokémons qui peuvent encore évoluer
        - "false" : Chercher les formes finales (qui n'évoluent plus)
        """
        pokemon_filtres = []

        for pokemon in pokemons:
            # Vérification de la présence et validité de evolution_id
            a_evolution = "evolution_id" in pokemon and pokemon["evolution_id"] is not None

            # Application du filtre selon le critère demandé
            if filtre_evolution == "true" and a_evolution:
                pokemon_filtres.append(pokemon)
            elif filtre_evolution == "false" and not a_evolution:
                pokemon_filtres.append(pokemon)

        return pokemon_filtres

    def _filtrer_par_total_minimum(self, pokemons: List[dict], total_minimum: int) -> List[dict]:
        """
        Filtre les Pokémons ayant un total de statistiques supérieur au minimum.

        Args:
            pokemons (List[dict]): Liste des Pokémons à filtrer
            total_minimum (int): Total minimum requis

        Returns:
            List[dict]: Pokémons avec un total supérieur au minimum

        Utilité :
        - Trouver les Pokémons "puissants" (total élevé)
        - Filtrer pour des équipes compétitives
        - Analyses statistiques
        """
        pokemon_filtres = []

        for pokemon in pokemons:
            total_pokemon = pokemon.get("total", 0)

            # Strictement supérieur pour éviter les égalités
            if total_pokemon > total_minimum:
                pokemon_filtres.append(pokemon)

        return pokemon_filtres

    def _filtrer_par_total_maximum(self, pokemons: List[dict], total_maximum: int) -> List[dict]:
        """
        Filtre les Pokémons ayant un total de statistiques inférieur au maximum.

        Args:
            pokemons (List[dict]): Liste des Pokémons à filtrer
            total_maximum (int): Total maximum autorisé

        Returns:
            List[dict]: Pokémons avec un total inférieur au maximum

        Utilité :
        - Trouver des Pokémons pour débutants (total plus faible)
        - Respecter des contraintes de ligue (limite de puissance)
        - Équilibrage d'équipe
        """
        pokemon_filtres = []

        for pokemon in pokemons:
            total_pokemon = pokemon.get("total", 0)

            # Strictement inférieur pour éviter les égalités
            if total_pokemon < total_maximum:
                pokemon_filtres.append(pokemon)

        return pokemon_filtres

    def filtrer_par_nom_partiel(self, pokemons: List[dict], nom_recherche: str) -> List[dict]:
        """
        Filtre les Pokémons dont le nom contient la chaîne recherchée (méthode bonus).

        Cette méthode bonus permet une recherche textuelle flexible.

        Args:
            pokemons (List[dict]): Liste des Pokémons à filtrer
            nom_recherche (str): Partie du nom à rechercher

        Returns:
            List[dict]: Pokémons dont le nom contient la chaîne

        Fonctionnalités :
        - Recherche insensible à la casse
        - Recherche partielle (substring)
        - Gestion des accents (optionnel)

        Exemple :
            Recherche "char" trouvera : Charizard, Charmander, Charmeleon
        """
        if not nom_recherche:
            return pokemons

        nom_recherche_lower = nom_recherche.lower()
        pokemon_filtres = []

        for pokemon in pokemons:
            nom_pokemon = pokemon.get("name", "").lower()

            if nom_recherche_lower in nom_pokemon:
                pokemon_filtres.append(pokemon)

        return pokemon_filtres

    def compter_par_critere(self, pokemons: List[dict], criteres: CriteresRecherche) -> dict:
        """
        Compte les Pokémons par critère sans les filtrer (méthode d'analyse).

        Cette méthode fournit des statistiques sur l'impact de chaque filtre.

        Args:
            pokemons (List[dict]): Liste complète des Pokémons
            criteres (CriteresRecherche): Critères à analyser

        Returns:
            dict: Statistiques par critère

        Exemple de retour :
        {
            "total": 151,
            "avec_types_demandes": 25,
            "qui_evoluent": 78,
            "total_minimum": 45,
            "apres_tous_filtres": 12
        }
        """
        stats = {"total": len(pokemons)}

        # Comptage par type si critère défini
        if criteres.types:
            matches = self._filtrer_par_types(pokemons, criteres.types)
            stats["avec_types_demandes"] = len(matches)

        # Comptage par évolution si critère défini
        if criteres.evolution:
            matches = self._filtrer_par_evolution(pokemons, criteres.evolution)
            stats[f"evolution_{criteres.evolution}"] = len(matches)

        # Comptage par total minimum si critère défini
        if criteres.total_minimum:
            matches = self._filtrer_par_total_minimum(pokemons, criteres.total_minimum)
            stats["total_minimum"] = len(matches)

        # Comptage par total maximum si critère défini
        if criteres.total_maximum:
            matches = self._filtrer_par_total_maximum(pokemons, criteres.total_maximum)
            stats["total_maximum"] = len(matches)

        # Comptage après application de tous les filtres
        matches_finaux = self.appliquer_filtres(pokemons, criteres)
        stats["apres_tous_filtres"] = len(matches_finaux)

        return stats