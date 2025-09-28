# Modèle métier pour encapsuler les critères de recherche
# Cette classe permet de passer un objet structuré au lieu de multiples paramètres

from dataclasses import dataclass
from typing import Optional, List

@dataclass
class CriteresRecherche:
    """
    Classe encapsulant tous les critères de recherche pour les Pokémons.

    Pourquoi créer cette classe ?
    1. Éviter d'avoir 6+ paramètres dans les fonctions de recherche
    2. Faciliter l'ajout de nouveaux critères sans casser l'API
    3. Avoir une validation centralisée des critères
    4. Rendre le code plus lisible et maintenable

    Avant (difficile à lire) :
        rechercher_pokemons("Fire,Water", "true", 500, 600, "total", "desc")

    Après (clair et expressif) :
        criteres = CriteresRecherche(
            types="Fire,Water",
            evolution="true",
            total_minimum=500,
            total_maximum=600,
            critere_tri="total",
            ordre_tri="desc"
        )
        rechercher_pokemons(criteres)

    Cette approche respecte le principe "Clean Code" :
    les fonctions avec moins de 3 paramètres sont plus lisibles.
    """

    # Critères de filtrage (tous optionnels)
    types: Optional[str] = None              # Types recherchés, séparés par virgules (ex: "Fire,Water")
    evolution: Optional[str] = None          # Filtre d'évolution : "true", "false", ou None
    total_minimum: Optional[int] = None      # Total minimum des statistiques
    total_maximum: Optional[int] = None      # Total maximum des statistiques

    # Critères de tri (optionnels)
    critere_tri: Optional[str] = None        # Champ pour trier : "id", "name", "total"
    ordre_tri: Optional[str] = None          # Ordre du tri : "asc" ou "desc"

    def a_des_filtres(self) -> bool:
        """
        Vérifie si au moins un critère de filtrage est défini.

        Cette méthode permet d'optimiser les requêtes :
        - Si aucun filtre, on peut récupérer tous les Pokémons directement
        - Si des filtres existent, on applique la logique de filtrage

        Returns:
            bool: True si au moins un filtre est défini, False sinon

        Exemple d'utilisation:
            criteres = CriteresRecherche(types="Fire")
            if criteres.a_des_filtres():
                # Appliquer les filtres
                pokemons_filtres = appliquer_filtres(pokemons, criteres)
            else:
                # Retourner tous les Pokémons
                pokemons_filtres = tous_les_pokemons
        """
        return any([
            self.types,
            self.evolution,
            self.total_minimum,
            self.total_maximum
        ])

    def a_un_tri(self) -> bool:
        """
        Vérifie si un tri est demandé.

        Returns:
            bool: True si un critère de tri est défini, False sinon

        Exemple d'utilisation:
            criteres = CriteresRecherche(critere_tri="total")
            if criteres.a_un_tri():
                # Appliquer le tri
                pokemons = trier_pokemons(pokemons, criteres)
        """
        return self.critere_tri is not None

    def valider(self) -> List[str]:
        """
        Valide la cohérence des critères de recherche.

        Cette méthode vérifie que :
        - Les valeurs numériques sont positives
        - total_minimum <= total_maximum
        - Le critère de tri est valide
        - L'ordre de tri est valide

        Returns:
            List[str]: Liste des erreurs de validation (vide si tout est OK)

        Exemple d'utilisation:
            criteres = CriteresRecherche(total_minimum=600, total_maximum=500)
            erreurs = criteres.valider()
            if erreurs:
                print("Erreurs:", erreurs)
                # ["Le total minimum ne peut pas être supérieur au total maximum"]
        """
        erreurs = []

        # Validation des totaux
        if self.total_minimum is not None and self.total_minimum < 0:
            erreurs.append("Le total minimum ne peut pas être négatif")

        if self.total_maximum is not None and self.total_maximum < 0:
            erreurs.append("Le total maximum ne peut pas être négatif")

        if (self.total_minimum is not None and self.total_maximum is not None
                and self.total_minimum > self.total_maximum):
            erreurs.append("Le total minimum ne peut pas être supérieur au total maximum")

        # Validation du critère de tri
        criteres_tri_valides = ["id", "name", "total"]
        if self.critere_tri is not None and self.critere_tri not in criteres_tri_valides:
            erreurs.append(f"Critère de tri invalide. Valeurs autorisées: {criteres_tri_valides}")

        # Validation de l'ordre de tri
        ordres_tri_valides = ["asc", "desc"]
        if self.ordre_tri is not None and self.ordre_tri not in ordres_tri_valides:
            erreurs.append(f"Ordre de tri invalide. Valeurs autorisées: {ordres_tri_valides}")

        # Validation de l'évolution
        evolution_valides = ["true", "false"]
        if self.evolution is not None and self.evolution not in evolution_valides:
            erreurs.append(f"Filtre d'évolution invalide. Valeurs autorisées: {evolution_valides}")

        return erreurs

    def obtenir_types_liste(self) -> List[str]:
        """
        Convertit la chaîne de types en liste.

        Returns:
            List[str]: Liste des types individuels

        Exemple d'utilisation:
            criteres = CriteresRecherche(types="Fire,Water,Grass")
            types_liste = criteres.obtenir_types_liste()
            # Retourne: ["Fire", "Water", "Grass"]
        """
        if not self.types:
            return []

        # Séparer par virgule et nettoyer les espaces
        return [type_name.strip() for type_name in self.types.split(",") if type_name.strip()]

    def est_vide(self) -> bool:
        """
        Vérifie si aucun critère n'est défini.

        Returns:
            bool: True si aucun critère n'est défini, False sinon

        Utile pour :
        - Optimiser les requêtes (pas besoin de filtrer si tout est vide)
        - Validation côté API
        - Messages d'erreur personnalisés
        """
        return not any([
            self.types,
            self.evolution,
            self.total_minimum,
            self.total_maximum,
            self.critere_tri,
            self.ordre_tri
        ])

    def __str__(self) -> str:
        """
        Représentation textuelle des critères de recherche.

        Returns:
            str: Description lisible des critères

        Exemple d'utilisation:
            criteres = CriteresRecherche(types="Fire", total_minimum=500)
            print(criteres)
            # "Critères: types=Fire, total_min=500"
        """
        criteres_actifs = []

        if self.types:
            criteres_actifs.append(f"types={self.types}")
        if self.evolution:
            criteres_actifs.append(f"evolution={self.evolution}")
        if self.total_minimum:
            criteres_actifs.append(f"total_min={self.total_minimum}")
        if self.total_maximum:
            criteres_actifs.append(f"total_max={self.total_maximum}")
        if self.critere_tri:
            criteres_actifs.append(f"tri={self.critere_tri}")
        if self.ordre_tri:
            criteres_actifs.append(f"ordre={self.ordre_tri}")

        if not criteres_actifs:
            return "Critères: aucun"

        return f"Critères: {', '.join(criteres_actifs)}"