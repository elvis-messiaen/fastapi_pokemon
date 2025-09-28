# Modèle métier représentant un Pokémon
# Cette classe encapsule toutes les données et comportements d'un Pokémon

from dataclasses import dataclass
from typing import List, Optional

@dataclass
class Pokemon:
    """
    Classe métier représentant un Pokémon avec toutes ses caractéristiques.

    Cette classe fait plus que stocker des données :
    - Elle encapsule les données d'un Pokémon
    - Elle contient des méthodes métier (logique liée aux Pokémons)
    - Elle valide la cohérence des données
    - Elle facilite la manipulation des objets Pokémon

    Le décorateur @dataclass génère automatiquement :
    - __init__() : constructeur
    - __repr__() : représentation textuelle
    - __eq__() : comparaison d'égalité
    - Et d'autres méthodes utiles

    Pourquoi utiliser une classe au lieu d'un simple dictionnaire ?
    - Type safety : Python peut vérifier les types
    - Auto-complétion dans l'IDE
    - Méthodes métier intégrées
    - Documentation claire des champs
    - Validation automatique
    """

    # Champs obligatoires (définis en premier)
    name: str                           # Nom du Pokémon (ex: "Pikachu")
    types: List[str]                   # Liste des types (ex: ["Electric"])
    total: int                         # Total des statistiques
    hp: int                           # Points de vie
    attack: int                       # Attaque
    defense: int                      # Défense
    attack_special: int               # Attaque spéciale
    defense_special: int              # Défense spéciale
    speed: int                        # Vitesse

    # Champs optionnels (avec valeurs par défaut)
    evolution_id: Optional[int] = None  # ID du Pokémon d'évolution (None si pas d'évolution)
    id: Optional[int] = None           # ID unique (généré automatiquement)

    def peut_evoluer(self) -> bool:
        """
        Détermine si ce Pokémon peut évoluer.

        Logique métier : Un Pokémon peut évoluer s'il a un evolution_id défini.

        Returns:
            bool: True si le Pokémon peut évoluer, False sinon

        Exemple d'utilisation:
            pikachu = Pokemon(name="Pikachu", ..., evolution_id=26)
            if pikachu.peut_evoluer():
                print(f"{pikachu.name} peut évoluer !")
        """
        return self.evolution_id is not None

    def est_puissant(self, seuil: int = 500) -> bool:
        """
        Détermine si ce Pokémon est considéré comme puissant.

        Logique métier : Un Pokémon est puissant si son total dépasse un seuil.
        Le seuil par défaut est 500, mais on peut le personnaliser.

        Args:
            seuil (int): Le seuil minimum pour être considéré comme puissant

        Returns:
            bool: True si le Pokémon est puissant, False sinon

        Exemple d'utilisation:
            mewtwo = Pokemon(name="Mewtwo", ..., total=680)
            print(mewtwo.est_puissant())      # True (> 500)
            print(mewtwo.est_puissant(700))   # False (< 700)
        """
        return self.total >= seuil

    def obtenir_type_principal(self) -> str:
        """
        Retourne le type principal (premier type) du Pokémon.

        Logique métier : Le premier type dans la liste est considéré
        comme le type principal du Pokémon.

        Returns:
            str: Le type principal, ou "Inconnu" si aucun type

        Exemple d'utilisation:
            charizard = Pokemon(name="Charizard", types=["Fire", "Flying"], ...)
            print(charizard.obtenir_type_principal())  # "Fire"
        """
        return self.types[0] if self.types else "Inconnu"

    def est_de_type(self, type_recherche: str) -> bool:
        """
        Vérifie si ce Pokémon possède un type spécifique.

        Args:
            type_recherche (str): Le type à rechercher

        Returns:
            bool: True si le Pokémon possède ce type, False sinon

        Exemple d'utilisation:
            charizard = Pokemon(name="Charizard", types=["Fire", "Flying"], ...)
            print(charizard.est_de_type("Fire"))    # True
            print(charizard.est_de_type("Water"))   # False
        """
        return type_recherche in self.types

    def calculer_moyenne_stats(self) -> float:
        """
        Calcule la moyenne des statistiques de base (hors total).

        Returns:
            float: La moyenne des 6 statistiques de base

        Exemple d'utilisation:
            pikachu = Pokemon(name="Pikachu", hp=35, attack=55, defense=40, ...)
            moyenne = pikachu.calculer_moyenne_stats()
            print(f"Moyenne des stats: {moyenne:.1f}")
        """
        stats = [self.hp, self.attack, self.defense,
                self.attack_special, self.defense_special, self.speed]
        return sum(stats) / len(stats)

    def obtenir_stat_dominante(self) -> str:
        """
        Retourne le nom de la statistique la plus élevée.

        Returns:
            str: Le nom de la stat dominante

        Exemple d'utilisation:
            snorlax = Pokemon(name="Snorlax", hp=160, attack=110, ...)
            print(f"Stat dominante: {snorlax.obtenir_stat_dominante()}")  # "hp"
        """
        stats = {
            "hp": self.hp,
            "attack": self.attack,
            "defense": self.defense,
            "attack_special": self.attack_special,
            "defense_special": self.defense_special,
            "speed": self.speed
        }
        return max(stats, key=stats.get)

    def __str__(self) -> str:
        """
        Représentation textuelle améliorée du Pokémon.

        Returns:
            str: Description lisible du Pokémon

        Cette méthode est appelée automatiquement par print().
        """
        types_str = "/".join(self.types)
        evolution_info = f" (évolue en {self.evolution_id})" if self.peut_evoluer() else ""

        return (f"{self.name} (#{self.id}) - {types_str} - "
                f"Total: {self.total}{evolution_info}")

    @classmethod
    def from_dict(cls, data: dict) -> 'Pokemon':
        """
        Crée un objet Pokemon à partir d'un dictionnaire.

        Cette méthode de classe permet de créer facilement un Pokemon
        à partir des données brutes (ex: depuis une base de données).

        Args:
            data (dict): Dictionnaire contenant les données du Pokémon

        Returns:
            Pokemon: Nouvel objet Pokemon

        Exemple d'utilisation:
            data = {"name": "Pikachu", "types": ["Electric"], "total": 320, ...}
            pikachu = Pokemon.from_dict(data)
        """
        return cls(**data)

    def to_dict(self) -> dict:
        """
        Convertit cet objet Pokemon en dictionnaire.

        Utile pour :
        - Sauvegarder en base de données
        - Sérialiser en JSON
        - Transmettre via une API

        Returns:
            dict: Dictionnaire contenant toutes les données du Pokémon

        Exemple d'utilisation:
            pikachu = Pokemon(name="Pikachu", ...)
            data = pikachu.to_dict()
            # Peut être sauvegardé en JSON ou en base
        """
        return {
            "id": self.id,
            "name": self.name,
            "types": self.types,
            "total": self.total,
            "hp": self.hp,
            "attack": self.attack,
            "defense": self.defense,
            "attack_special": self.attack_special,
            "defense_special": self.defense_special,
            "speed": self.speed,
            "evolution_id": self.evolution_id
        }