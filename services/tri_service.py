# Service spécialisé dans le tri des Pokémons
# Ce service encapsule toute la logique de tri pour respecter le principe de responsabilité unique

from typing import List
from models.criteres_recherche import CriteresRecherche

class TriService:
    """
    Service spécialisé dans le tri des Pokémons.

    Responsabilité unique : Ce service ne fait QUE du tri.
    Il ne s'occupe pas de :
    - Filtrer les données (c'est le rôle du FiltrageService)
    - Récupérer les données (c'est le rôle du repository)
    - Convertir en objets métier (c'est le rôle du ConversionService)

    Avantages de cette séparation :
    - Logique de tri centralisée et réutilisable
    - Tests unitaires spécifiques au tri
    - Facilite l'ajout de nouveaux critères de tri
    - Code plus maintenable

    Analogie : C'est comme un employé spécialisé dans le classement.
    Il sait trier par différents critères, mais c'est son seul métier.
    """

    def trier_si_demande(self, pokemons: List[dict], criteres: CriteresRecherche) -> List[dict]:
        """
        Trie la liste de Pokémons si un tri est demandé dans les critères.

        Cette méthode :
        1. Vérifie si un tri est demandé
        2. Valide le critère de tri
        3. Applique le tri avec l'ordre approprié
        4. Retourne la liste triée ou non modifiée

        Args:
            pokemons (List[dict]): Liste des Pokémons à trier
            criteres (CriteresRecherche): Objet contenant les critères de tri

        Returns:
            List[dict]: Liste triée ou non modifiée si pas de tri demandé

        Critères de tri supportés :
        - "id" : Tri par identifiant numérique
        - "name" : Tri alphabétique par nom
        - "total" : Tri par total des statistiques

        Ordres supportés :
        - "asc" : Croissant (A->Z, 1->9, faible->fort)
        - "desc" : Décroissant (Z->A, 9->1, fort->faible)
        """
        # Vérification si un tri est demandé
        if not criteres.a_un_tri():
            print("ℹ️  Aucun tri demandé, liste non modifiée")
            return pokemons

        critere_tri = criteres.critere_tri
        ordre_tri = criteres.ordre_tri or "asc"  # "asc" par défaut

        print(f"🔄 Tri des Pokémons par '{critere_tri}' en ordre '{ordre_tri}'")

        # Validation du critère de tri
        if not self._est_critere_tri_valide(critere_tri):
            print(f"❌ Critère de tri invalide: '{critere_tri}'. Tri ignoré.")
            return pokemons

        # Application du tri
        pokemons_tries = self._trier_par_critere(pokemons, critere_tri, ordre_tri)

        print(f"✅ Tri terminé: {len(pokemons_tries)} Pokémons triés")
        return pokemons_tries

    def _est_critere_tri_valide(self, critere: str) -> bool:
        """
        Valide si le critère de tri est supporté.

        Args:
            critere (str): Le critère de tri à valider

        Returns:
            bool: True si le critère est valide, False sinon

        Critères valides actuels :
        - "id" : Identifiant numérique
        - "name" : Nom alphabétique
        - "total" : Total des statistiques

        Cette méthode facilite l'ajout de nouveaux critères :
        il suffit de les ajouter à la liste et implémenter la logique.
        """
        criteres_valides = ["id", "name", "total"]
        return critere in criteres_valides

    def _trier_par_critere(self, pokemons: List[dict], critere: str, ordre: str) -> List[dict]:
        """
        Effectue le tri selon le critère et l'ordre spécifiés.

        Args:
            pokemons (List[dict]): Liste des Pokémons à trier
            critere (str): Critère de tri ("id", "name", "total")
            ordre (str): Ordre du tri ("asc" ou "desc")

        Returns:
            List[dict]: Liste triée

        Implémentation :
        - Utilise sorted() qui ne modifie pas la liste originale
        - La fonction key= détermine sur quoi trier
        - reverse=True pour l'ordre décroissant
        """
        # Détermination de l'ordre (False = croissant, True = décroissant)
        tri_decroissant = (ordre == "desc")

        # Application du tri selon le critère
        if critere == "id":
            return self._trier_par_id(pokemons, tri_decroissant)
        elif critere == "name":
            return self._trier_par_nom(pokemons, tri_decroissant)
        elif critere == "total":
            return self._trier_par_total(pokemons, tri_decroissant)
        else:
            # Cas de sécurité (ne devrait pas arriver si validation OK)
            print(f"⚠️  Critère de tri non implémenté: {critere}")
            return pokemons

    def _trier_par_id(self, pokemons: List[dict], decroissant: bool = False) -> List[dict]:
        """
        Trie les Pokémons par leur identifiant numérique.

        Args:
            pokemons (List[dict]): Liste à trier
            decroissant (bool): True pour ordre décroissant, False pour croissant

        Returns:
            List[dict]: Liste triée par ID

        Gestion des cas particuliers :
        - ID manquant : considéré comme 0
        - ID non numérique : converti en 0
        """
        def obtenir_id(pokemon):
            """Fonction helper pour extraire l'ID de manière sûre."""
            try:
                return int(pokemon.get("id", 0))
            except (ValueError, TypeError):
                # Si l'ID n'est pas convertible en entier, utiliser 0
                return 0

        return sorted(pokemons, key=obtenir_id, reverse=decroissant)

    def _trier_par_nom(self, pokemons: List[dict], decroissant: bool = False) -> List[dict]:
        """
        Trie les Pokémons par leur nom (ordre alphabétique).

        Args:
            pokemons (List[dict]): Liste à trier
            decroissant (bool): True pour Z->A, False pour A->Z

        Returns:
            List[dict]: Liste triée par nom

        Fonctionnalités :
        - Tri insensible à la casse
        - Gestion des noms manquants
        - Tri naturel (respecte l'ordre alphabétique)
        """
        def obtenir_nom(pokemon):
            """Fonction helper pour extraire le nom de manière sûre."""
            nom = pokemon.get("name", "")
            # Conversion en minuscules pour tri insensible à la casse
            return str(nom).lower()

        return sorted(pokemons, key=obtenir_nom, reverse=decroissant)

    def _trier_par_total(self, pokemons: List[dict], decroissant: bool = False) -> List[dict]:
        """
        Trie les Pokémons par leur total de statistiques.

        Args:
            pokemons (List[dict]): Liste à trier
            decroissant (bool): True pour fort->faible, False pour faible->fort

        Returns:
            List[dict]: Liste triée par total

        Utilité :
        - Ordre croissant : Pokémons les plus faibles en premier
        - Ordre décroissant : Pokémons les plus forts en premier
        """
        def obtenir_total(pokemon):
            """Fonction helper pour extraire le total de manière sûre."""
            try:
                return int(pokemon.get("total", 0))
            except (ValueError, TypeError):
                # Si le total n'est pas convertible en entier, utiliser 0
                return 0

        return sorted(pokemons, key=obtenir_total, reverse=decroissant)

    def trier_par_critere_personnalise(self, pokemons: List[dict], nom_champ: str, ordre: str = "asc") -> List[dict]:
        """
        Trie par n'importe quel champ numérique (méthode bonus flexible).

        Cette méthode permet de trier par des champs non prévus initialement.

        Args:
            pokemons (List[dict]): Liste à trier
            nom_champ (str): Nom du champ sur lequel trier (ex: "hp", "attack")
            ordre (str): "asc" ou "desc"

        Returns:
            List[dict]: Liste triée par le champ spécifié

        Exemple d'utilisation :
            # Trier par HP décroissant
            pokemons_par_hp = service.trier_par_critere_personnalise(
                pokemons, "hp", "desc"
            )
        """
        tri_decroissant = (ordre == "desc")

        def obtenir_valeur_champ(pokemon):
            """Fonction helper pour extraire la valeur du champ."""
            try:
                valeur = pokemon.get(nom_champ, 0)
                # Tentative de conversion en nombre pour tri numérique
                return float(valeur) if valeur is not None else 0
            except (ValueError, TypeError):
                return 0

        print(f"🔄 Tri personnalisé par '{nom_champ}' en ordre '{ordre}'")
        return sorted(pokemons, key=obtenir_valeur_champ, reverse=tri_decroissant)

    def trier_par_multiple_criteres(self, pokemons: List[dict], criteres_priorites: List[tuple]) -> List[dict]:
        """
        Trie par plusieurs critères avec ordre de priorité (méthode bonus avancée).

        Args:
            pokemons (List[dict]): Liste à trier
            criteres_priorites (List[tuple]): Liste de (champ, ordre) par priorité

        Returns:
            List[dict]: Liste triée par critères multiples

        Exemple d'utilisation :
            # Trier d'abord par total (desc), puis par nom (asc)
            criteres = [("total", "desc"), ("name", "asc")]
            pokemons_tries = service.trier_par_multiple_criteres(pokemons, criteres)

        Fonctionnement :
        Python trie de manière stable : si deux éléments sont égaux selon
        le premier critère, l'ordre relatif des critères suivants est préservé.
        """
        if not criteres_priorites:
            return pokemons

        # Trier par critères en ordre inverse de priorité
        # (le dernier tri appliqué devient la priorité principale)
        resultat = pokemons.copy()

        for champ, ordre in reversed(criteres_priorites):
            resultat = self.trier_par_critere_personnalise(resultat, champ, ordre)

        return resultat

    def obtenir_statistiques_tri(self, pokemons: List[dict], critere: str) -> dict:
        """
        Fournit des statistiques sur les valeurs d'un critère de tri.

        Args:
            pokemons (List[dict]): Liste des Pokémons à analyser
            critere (str): Critère à analyser ("id", "name", "total", ou autre)

        Returns:
            dict: Statistiques sur le critère

        Exemple de retour pour critere="total" :
        {
            "minimum": 180,
            "maximum": 780,
            "moyenne": 435.5,
            "mediane": 420,
            "nombre_valeurs": 151
        }
        """
        if not pokemons:
            return {"erreur": "Liste vide"}

        valeurs = []
        for pokemon in pokemons:
            try:
                valeur = pokemon.get(critere)
                if valeur is not None:
                    # Conversion numérique si possible, sinon longueur de chaîne
                    if isinstance(valeur, (int, float)):
                        valeurs.append(float(valeur))
                    elif isinstance(valeur, str):
                        valeurs.append(len(valeur))  # Longueur pour les chaînes
            except (ValueError, TypeError):
                continue

        if not valeurs:
            return {"erreur": f"Aucune valeur numérique trouvée pour '{critere}'"}

        # Calcul des statistiques
        valeurs_triees = sorted(valeurs)
        n = len(valeurs)

        return {
            "critere": critere,
            "nombre_valeurs": n,
            "minimum": min(valeurs),
            "maximum": max(valeurs),
            "moyenne": sum(valeurs) / n,
            "mediane": valeurs_triees[n // 2] if n % 2 == 1 else (valeurs_triees[n // 2 - 1] + valeurs_triees[n // 2]) / 2,
            "ecart_type": self._calculer_ecart_type(valeurs)
        }

    def _calculer_ecart_type(self, valeurs: List[float]) -> float:
        """
        Calcule l'écart-type d'une série de valeurs.

        Args:
            valeurs (List[float]): Liste des valeurs numériques

        Returns:
            float: Écart-type de la série
        """
        if len(valeurs) < 2:
            return 0.0

        moyenne = sum(valeurs) / len(valeurs)
        variance = sum((x - moyenne) ** 2 for x in valeurs) / len(valeurs)
        return variance ** 0.5