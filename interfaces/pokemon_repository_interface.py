# Interface définissant le contrat pour l'accès aux données des Pokémons
# Une interface est comme un contrat : elle dit ce qu'il faut faire, pas comment le faire

from abc import ABC, abstractmethod
from typing import List, Optional

class PokemonRepositoryInterface(ABC):
    """
    Interface (contrat) définissant toutes les opérations d'accès aux données des Pokémons.

    Cette interface permet de découpler la logique métier de la source de données.
    On peut avoir différentes implémentations :
    - Une pour les fichiers JSON
    - Une pour PostgreSQL
    - Une pour MongoDB
    - etc.

    Toutes ces implémentations respecteront le même contrat (cette interface).

    Analogie : Cette interface est comme le menu d'un restaurant.
    Peu importe le chef en cuisine, le menu reste le même.
    """

    @abstractmethod
    def obtenir_tous_pokemons(self) -> List[dict]:
        """
        Récupère tous les Pokémons depuis la source de données.

        Cette méthode DOIT être implémentée par toutes les classes
        qui héritent de cette interface.

        Returns:
            List[dict]: Liste de dictionnaires représentant tous les Pokémons

        Exemple de retour:
        [
            {"id": 1, "name": "Bulbasaur", "types": ["Grass", "Poison"], ...},
            {"id": 2, "name": "Ivysaur", "types": ["Grass", "Poison"], ...}
        ]
        """
        pass

    @abstractmethod
    def obtenir_pokemon_par_id(self, pokemon_id: int) -> Optional[dict]:
        """
        Récupère un Pokémon spécifique par son ID.

        Args:
            pokemon_id (int): L'identifiant unique du Pokémon recherché

        Returns:
            Optional[dict]: Le dictionnaire du Pokémon trouvé, ou None si non trouvé

        Exemple d'utilisation:
            pokemon = repository.obtenir_pokemon_par_id(25)  # Pikachu
            if pokemon:
                print(f"Trouvé: {pokemon['name']}")
            else:
                print("Pokémon non trouvé")
        """
        pass

    @abstractmethod
    def sauvegarder_pokemon(self, pokemon_data: dict) -> dict:
        """
        Sauvegarde un nouveau Pokémon dans la source de données.

        Cette méthode doit :
        1. Générer automatiquement un nouvel ID
        2. Sauvegarder le Pokémon
        3. Retourner le Pokémon avec son ID généré

        Args:
            pokemon_data (dict): Les données du Pokémon à sauvegarder

        Returns:
            dict: Le Pokémon sauvegardé avec son ID généré

        Exemple d'utilisation:
            nouveau_pokemon = {
                "name": "Mew",
                "types": ["Psychic"],
                "total": 600,
                "hp": 100,
                ...
            }
            pokemon_sauvegarde = repository.sauvegarder_pokemon(nouveau_pokemon)
            print(f"Pokémon créé avec l'ID: {pokemon_sauvegarde['id']}")
        """
        pass

    @abstractmethod
    def mettre_a_jour_pokemon(self, pokemon_id: int, pokemon_data: dict) -> Optional[dict]:
        """
        Met à jour un Pokémon existant.

        Args:
            pokemon_id (int): L'ID du Pokémon à mettre à jour
            pokemon_data (dict): Les nouvelles données du Pokémon

        Returns:
            Optional[dict]: Le Pokémon mis à jour, ou None si non trouvé
        """
        pass

    @abstractmethod
    def supprimer_pokemon(self, pokemon_id: int) -> bool:
        """
        Supprime un Pokémon de la source de données.

        Args:
            pokemon_id (int): L'ID du Pokémon à supprimer

        Returns:
            bool: True si le Pokémon a été supprimé, False sinon
        """
        pass