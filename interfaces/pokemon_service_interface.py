# Interface définissant le contrat pour les services métier des Pokémons
# Cette interface définit QUOI faire au niveau métier, pas COMMENT le faire

from abc import ABC, abstractmethod
from typing import List, Optional
from models.pokemon import Pokemon

class PokemonServiceInterface(ABC):
    """
    Interface (contrat) définissant tous les services métier liés aux Pokémons.

    Un service métier contient la logique de l'application :
    - Les règles de gestion
    - Les traitements complexes
    - L'orchestration des différentes opérations

    Cette interface garantit que tous les services Pokémon
    respecteront le même contrat, peu importe leur implémentation.

    Analogie : Cette interface est comme le manuel de procédures
    d'un chef cuisinier. Tous les chefs doivent suivre les mêmes règles.
    """

    @abstractmethod
    def obtenir_tous_pokemons(self) -> List[Pokemon]:
        """
        Récupère tous les Pokémons et les convertit en objets métier.

        Cette méthode orchestre :
        1. La récupération des données via le repository
        2. La conversion en objets Pokemon
        3. L'application d'éventuelles règles métier

        Returns:
            List[Pokemon]: Liste d'objets Pokemon prêts à être utilisés

        Pourquoi cette méthode existe-t-elle ?
        - Elle garantit que les données sont toujours dans le bon format
        - Elle peut appliquer des filtres ou transformations métier
        - Elle découple le contrôleur du repository
        """
        pass

    @abstractmethod
    def obtenir_pokemon_par_id(self, pokemon_id: int) -> Optional[Pokemon]:
        """
        Récupère un Pokémon spécifique et l'enrichit avec la logique métier.

        Args:
            pokemon_id (int): L'identifiant du Pokémon recherché

        Returns:
            Optional[Pokemon]: L'objet Pokemon enrichi, ou None si non trouvé

        Exemple d'enrichissement métier :
        - Calculer si le Pokémon est "puissant" (total > 500)
        - Déterminer s'il peut évoluer
        - Ajouter des statistiques dérivées
        """
        pass

    @abstractmethod
    def rechercher_pokemons(
        self,
        types: Optional[str] = None,
        evolution: Optional[str] = None,
        total_min: Optional[int] = None,
        total_max: Optional[int] = None,
        tri: Optional[str] = None,
        ordre: Optional[str] = None
    ) -> List[Pokemon]:
        """
        Recherche des Pokémons selon des critères complexes.

        Cette méthode orchestre :
        1. La récupération des données
        2. L'application de tous les filtres
        3. Le tri des résultats
        4. La conversion en objets métier

        Args:
            types (Optional[str]): Types recherchés (ex: "Fire,Water")
            evolution (Optional[str]): Filtre d'évolution ("true" ou "false")
            total_min (Optional[int]): Total minimum des statistiques
            total_max (Optional[int]): Total maximum des statistiques
            tri (Optional[str]): Critère de tri ("name", "total", "id")
            ordre (Optional[str]): Ordre du tri ("asc" ou "desc")

        Returns:
            List[Pokemon]: Liste des Pokémons correspondant aux critères

        Exemple d'utilisation:
            # Rechercher les Pokémons de type Feu avec un total > 500
            pokemons = service.rechercher_pokemons(
                types="Fire",
                total_min=500,
                tri="total",
                ordre="desc"
            )
        """
        pass

    @abstractmethod
    def creer_pokemon(self, donnees_pokemon: dict) -> Pokemon:
        """
        Crée un nouveau Pokémon avec validation métier.

        Cette méthode peut :
        1. Valider les données reçues
        2. Appliquer des transformations métier
        3. Sauvegarder via le repository
        4. Retourner l'objet métier créé

        Args:
            donnees_pokemon (dict): Les données du Pokémon à créer

        Returns:
            Pokemon: L'objet Pokemon créé avec son ID généré

        Exemple de validation métier :
        - Vérifier que le nom n'existe pas déjà
        - S'assurer que les statistiques sont cohérentes
        - Formater le nom (première lettre majuscule)
        - Vérifier que les types existent

        Raises:
            ValueError: Si les données ne respectent pas les règles métier
        """
        pass

    @abstractmethod
    def mettre_a_jour_pokemon(self, pokemon_id: int, donnees_pokemon: dict) -> Optional[Pokemon]:
        """
        Met à jour un Pokémon existant avec validation métier.

        Args:
            pokemon_id (int): L'ID du Pokémon à mettre à jour
            donnees_pokemon (dict): Les nouvelles données

        Returns:
            Optional[Pokemon]: Le Pokémon mis à jour, ou None si non trouvé
        """
        pass

    @abstractmethod
    def supprimer_pokemon(self, pokemon_id: int) -> bool:
        """
        Supprime un Pokémon avec vérifications métier.

        Cette méthode peut vérifier :
        - Si le Pokémon existe
        - S'il n'est pas référencé par d'autres entités
        - Si l'utilisateur a les droits de suppression

        Args:
            pokemon_id (int): L'ID du Pokémon à supprimer

        Returns:
            bool: True si supprimé avec succès, False sinon
        """
        pass

    @abstractmethod
    def obtenir_types_disponibles(self) -> List[str]:
        """
        Récupère la liste de tous les types de Pokémons disponibles.

        Cette méthode permet d'avoir une liste propre et triée
        de tous les types existants dans la base de données.

        Returns:
            List[str]: Liste triée des types uniques

        Exemple de retour:
        ["Bug", "Dark", "Dragon", "Electric", "Fairy", "Fighting", ...]
        """
        pass