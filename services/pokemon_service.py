# Service principal pour la gestion des Pokémons
# Ce service orchestre tous les autres services et implémente la logique métier

from typing import List, Optional
from interfaces.pokemon_service_interface import PokemonServiceInterface
from interfaces.pokemon_repository_interface import PokemonRepositoryInterface
from models.pokemon import Pokemon
from models.criteres_recherche import CriteresRecherche
from services.filtrage_service import FiltrageService
from services.tri_service import TriService
from services.conversion_service import ConversionService

class PokemonService(PokemonServiceInterface):
    """
    Service principal gérant toute la logique métier des Pokémons.

    Ce service implémente l'interface PokemonServiceInterface et coordonne :
    - Le repository pour l'accès aux données
    - Le service de filtrage pour appliquer les critères
    - Le service de tri pour organiser les résultats
    - Le service de conversion pour transformer les données

    Responsabilités :
    - Orchestrer les différents services spécialisés
    - Implémenter la logique métier de haut niveau
    - Valider les entrées utilisateur
    - Gérer les exceptions et erreurs
    - Fournir une API simple aux contrôleurs

    Analogie : C'est le chef d'orchestre qui dirige tous les musiciens.
    Il ne joue pas tous les instruments, mais coordonne l'ensemble.

    Architecture Clean Code respectée :
    - Inversion de dépendance : dépend des interfaces, pas des implémentations
    - Responsabilité unique : ne fait que la logique métier
    - Ouvert/fermé : extensible sans modification
    """

    def __init__(self, pokemon_repository: PokemonRepositoryInterface):
        """
        Initialise le service avec injection de dépendance.

        Args:
            pokemon_repository (PokemonRepositoryInterface): Repository pour l'accès aux données

        Pattern d'injection de dépendance :
        - Le service reçoit ses dépendances par le constructeur
        - Il dépend de l'interface, pas de l'implémentation concrète
        - Facilite les tests unitaires (mock des dépendances)
        - Permet de changer d'implémentation sans modification
        """
        # Stockage du repository (accès aux données)
        self.pokemon_repository = pokemon_repository

        # Création des services spécialisés
        # Ces services n'ont pas d'état, donc on peut les créer une fois
        self.filtrage_service = FiltrageService()
        self.tri_service = TriService()
        self.conversion_service = ConversionService()

        print("✅ PokemonService initialisé avec succès")

    def obtenir_tous_pokemons(self) -> List[Pokemon]:
        """
        Récupère tous les Pokémons et les convertit en objets métier.

        Cette méthode orchestre :
        1. Récupération des données brutes via le repository
        2. Conversion en objets Pokemon via le service de conversion
        3. Retour des objets prêts à être utilisés

        Returns:
            List[Pokemon]: Liste de tous les Pokémons

        Exemple d'utilisation :
            tous_les_pokemons = service.obtenir_tous_pokemons()
            print(f"Il y a {len(tous_les_pokemons)} Pokémons disponibles")
        """
        print("📋 Récupération de tous les Pokémons")

        try:
            # Étape 1 : Récupération des données brutes
            donnees_brutes = self.pokemon_repository.obtenir_tous_pokemons()

            # Étape 2 : Conversion en objets métier
            pokemons = self.conversion_service.convertir_en_objets_pokemon(donnees_brutes)

            print(f"✅ {len(pokemons)} Pokémons récupérés avec succès")
            return pokemons

        except Exception as e:
            print(f"❌ Erreur lors de la récupération de tous les Pokémons: {e}")
            # En cas d'erreur, retourner une liste vide plutôt que de faire planter l'app
            return []

    def obtenir_pokemon_par_id(self, pokemon_id: int) -> Optional[Pokemon]:
        """
        Récupère un Pokémon spécifique par son ID.

        Args:
            pokemon_id (int): Identifiant du Pokémon recherché

        Returns:
            Optional[Pokemon]: L'objet Pokemon trouvé, ou None si non trouvé

        Cette méthode ajoute de la validation métier :
        - Vérification que l'ID est valide
        - Gestion des erreurs de récupération
        - Conversion automatique en objet métier
        """
        print(f"🔍 Recherche du Pokémon ID {pokemon_id}")

        # Validation de l'ID
        if not isinstance(pokemon_id, int) or pokemon_id < 1:
            print(f"❌ ID invalide: {pokemon_id}")
            return None

        try:
            # Récupération des données brutes
            donnees_brutes = self.pokemon_repository.obtenir_pokemon_par_id(pokemon_id)

            if not donnees_brutes:
                print(f"❌ Pokémon ID {pokemon_id} non trouvé")
                return None

            # Conversion en objet métier
            pokemon = self.conversion_service.convertir_dict_en_pokemon(donnees_brutes)

            print(f"✅ Pokémon '{pokemon.name}' trouvé")
            return pokemon

        except Exception as e:
            print(f"❌ Erreur lors de la récupération du Pokémon {pokemon_id}: {e}")
            return None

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

        Cette méthode est le cœur de la logique de recherche.
        Elle orchestre toutes les étapes :
        1. Validation des critères
        2. Récupération des données
        3. Application des filtres
        4. Application du tri
        5. Conversion en objets métier

        Args:
            types (Optional[str]): Types recherchés (ex: "Fire,Water")
            evolution (Optional[str]): Filtre d'évolution ("true" ou "false")
            total_min (Optional[int]): Total minimum des statistiques
            total_max (Optional[int]): Total maximum des statistiques
            tri (Optional[str]): Critère de tri ("name", "total", "id")
            ordre (Optional[str]): Ordre du tri ("asc" ou "desc")

        Returns:
            List[Pokemon]: Liste des Pokémons correspondant aux critères

        Exemple d'utilisation :
            # Pokémons de type Feu avec un total > 500, triés par puissance
            pokemons_feu = service.rechercher_pokemons(
                types="Fire",
                total_min=500,
                tri="total",
                ordre="desc"
            )
        """
        print("🔍 Début de la recherche de Pokémons")

        try:
            # Étape 1 : Création et validation des critères
            criteres = CriteresRecherche(
                types=types,
                evolution=evolution,
                total_minimum=total_min,
                total_maximum=total_max,
                critere_tri=tri,
                ordre_tri=ordre
            )

            # Validation des critères
            erreurs = criteres.valider()
            if erreurs:
                print(f"❌ Critères invalides: {', '.join(erreurs)}")
                return []

            print(f"📝 Critères de recherche: {criteres}")

            # Étape 2 : Récupération des données de base
            donnees_brutes = self.pokemon_repository.obtenir_tous_pokemons()

            if not donnees_brutes:
                print("❌ Aucune donnée disponible")
                return []

            # Étape 3 : Application des filtres
            donnees_filtrees = donnees_brutes
            if criteres.a_des_filtres():
                donnees_filtrees = self.filtrage_service.appliquer_filtres(donnees_brutes, criteres)

            # Étape 4 : Application du tri
            donnees_triees = donnees_filtrees
            if criteres.a_un_tri():
                donnees_triees = self.tri_service.trier_si_demande(donnees_filtrees, criteres)

            # Étape 5 : Conversion en objets métier
            pokemons_resultats = self.conversion_service.convertir_en_objets_pokemon(donnees_triees)

            print(f"✅ Recherche terminée: {len(pokemons_resultats)} Pokémons trouvés")
            return pokemons_resultats

        except Exception as e:
            print(f"❌ Erreur lors de la recherche: {e}")
            return []

    def creer_pokemon(self, donnees_pokemon: dict) -> Pokemon:
        """
        Crée un nouveau Pokémon avec validation métier complète.

        Cette méthode applique toute la logique de création :
        1. Validation des données d'entrée
        2. Vérifications métier (nom unique, etc.)
        3. Nettoyage et normalisation
        4. Sauvegarde via le repository
        5. Retour de l'objet créé

        Args:
            donnees_pokemon (dict): Données du Pokémon à créer

        Returns:
            Pokemon: L'objet Pokemon créé avec son ID généré

        Raises:
            ValueError: Si les données sont invalides ou en conflit

        Exemple d'utilisation :
            nouveau_pokemon = {
                "name": "Mew",
                "types": ["Psychic"],
                "total": 600,
                "hp": 100,
                "attack": 100,
                "defense": 100,
                "attack_special": 100,
                "defense_special": 100,
                "speed": 100
            }
            mew = service.creer_pokemon(nouveau_pokemon)
        """
        print(f"➕ Création d'un nouveau Pokémon")

        try:
            # Étape 1 : Validation préliminaire
            if not isinstance(donnees_pokemon, dict):
                raise ValueError("Les données doivent être un dictionnaire")

            nom = donnees_pokemon.get("name", "")
            print(f"   Nom: {nom}")

            # Étape 2 : Validation métier (nom unique)
            if self._nom_pokemon_existe(nom):
                raise ValueError(f"Un Pokémon nommé '{nom}' existe déjà")

            # Étape 3 : Validation et nettoyage via le service de conversion
            # (La validation est intégrée dans le service de conversion)
            pokemon_temporaire = self.conversion_service.convertir_dict_en_pokemon(donnees_pokemon)

            # Étape 4 : Sauvegarde via le repository
            donnees_sauvegardees = self.pokemon_repository.sauvegarder_pokemon(donnees_pokemon)

            # Étape 5 : Conversion de l'objet sauvegardé
            pokemon_cree = self.conversion_service.convertir_dict_en_pokemon(donnees_sauvegardees)

            print(f"✅ Pokémon '{pokemon_cree.name}' créé avec l'ID {pokemon_cree.id}")
            return pokemon_cree

        except Exception as e:
            print(f"❌ Erreur lors de la création: {e}")
            raise ValueError(f"Impossible de créer le Pokémon: {e}")

    def mettre_a_jour_pokemon(self, pokemon_id: int, donnees_pokemon: dict) -> Optional[Pokemon]:
        """
        Met à jour un Pokémon existant avec validation métier.

        Args:
            pokemon_id (int): ID du Pokémon à mettre à jour
            donnees_pokemon (dict): Nouvelles données

        Returns:
            Optional[Pokemon]: Pokémon mis à jour, ou None si non trouvé
        """
        print(f"📝 Mise à jour du Pokémon ID {pokemon_id}")

        try:
            # Validation de l'existence
            if not self.pokemon_repository.obtenir_pokemon_par_id(pokemon_id):
                print(f"❌ Pokémon ID {pokemon_id} non trouvé")
                return None

            # Validation des nouvelles données
            pokemon_temporaire = self.conversion_service.convertir_dict_en_pokemon(donnees_pokemon)

            # Mise à jour via le repository
            donnees_mises_a_jour = self.pokemon_repository.mettre_a_jour_pokemon(pokemon_id, donnees_pokemon)

            if donnees_mises_a_jour:
                pokemon_mis_a_jour = self.conversion_service.convertir_dict_en_pokemon(donnees_mises_a_jour)
                print(f"✅ Pokémon '{pokemon_mis_a_jour.name}' mis à jour")
                return pokemon_mis_a_jour

            return None

        except Exception as e:
            print(f"❌ Erreur lors de la mise à jour: {e}")
            return None

    def supprimer_pokemon(self, pokemon_id: int) -> bool:
        """
        Supprime un Pokémon avec vérifications métier.

        Args:
            pokemon_id (int): ID du Pokémon à supprimer

        Returns:
            bool: True si supprimé avec succès, False sinon
        """
        print(f"🗑️  Suppression du Pokémon ID {pokemon_id}")

        try:
            # Vérifications métier avant suppression
            pokemon_existant = self.pokemon_repository.obtenir_pokemon_par_id(pokemon_id)
            if not pokemon_existant:
                print(f"❌ Pokémon ID {pokemon_id} non trouvé")
                return False

            # Suppression via le repository
            succes = self.pokemon_repository.supprimer_pokemon(pokemon_id)

            if succes:
                print(f"✅ Pokémon '{pokemon_existant['name']}' supprimé")
            else:
                print(f"❌ Échec de la suppression du Pokémon {pokemon_id}")

            return succes

        except Exception as e:
            print(f"❌ Erreur lors de la suppression: {e}")
            return False

    def obtenir_types_disponibles(self) -> List[str]:
        """
        Récupère la liste de tous les types de Pokémons disponibles.

        Returns:
            List[str]: Liste triée des types uniques

        Cette méthode analyse tous les Pokémons pour extraire
        la liste complète des types existants.
        """
        print("📊 Récupération des types disponibles")

        try:
            # Récupération de tous les Pokémons
            donnees_brutes = self.pokemon_repository.obtenir_tous_pokemons()

            # Extraction des types uniques
            types_uniques = set()
            for pokemon_data in donnees_brutes:
                types_pokemon = pokemon_data.get("types", [])
                types_uniques.update(types_pokemon)

            # Tri alphabétique
            types_tries = sorted(list(types_uniques))

            print(f"✅ {len(types_tries)} types disponibles")
            return types_tries

        except Exception as e:
            print(f"❌ Erreur lors de la récupération des types: {e}")
            return []

    def _nom_pokemon_existe(self, nom: str) -> bool:
        """
        Vérifie si un Pokémon avec ce nom existe déjà (méthode privée).

        Args:
            nom (str): Nom à vérifier

        Returns:
            bool: True si le nom existe, False sinon

        Cette méthode est privée (préfixe _) car elle n'est utilisée
        que par les autres méthodes de cette classe.
        """
        if not nom or not nom.strip():
            return False

        try:
            # Récupération de tous les Pokémons pour vérification
            donnees_brutes = self.pokemon_repository.obtenir_tous_pokemons()

            # Comparaison insensible à la casse
            nom_normalise = nom.strip().lower()

            for pokemon_data in donnees_brutes:
                nom_existant = pokemon_data.get("name", "").strip().lower()
                if nom_existant == nom_normalise:
                    return True

            return False

        except Exception:
            # En cas d'erreur, considérer que le nom n'existe pas
            return False

    def obtenir_statistiques_globales(self) -> dict:
        """
        Fournit des statistiques globales sur la collection de Pokémons (méthode bonus).

        Returns:
            dict: Statistiques complètes

        Exemple de retour :
        {
            "total_pokemons": 151,
            "types_disponibles": 18,
            "pokemons_qui_evoluent": 78,
            "total_moyen": 435.5,
            "pokemon_plus_puissant": {"name": "Mewtwo", "total": 680}
        }
        """
        print("📊 Calcul des statistiques globales")

        try:
            # Récupération de tous les Pokémons
            pokemons = self.obtenir_tous_pokemons()

            if not pokemons:
                return {"erreur": "Aucun Pokémon disponible"}

            # Calculs statistiques
            total_pokemons = len(pokemons)
            types_uniques = self.obtenir_types_disponibles()
            pokemons_qui_evoluent = sum(1 for p in pokemons if p.peut_evoluer())
            totaux = [p.total for p in pokemons]
            total_moyen = sum(totaux) / len(totaux)
            pokemon_plus_puissant = max(pokemons, key=lambda p: p.total)

            statistiques = {
                "total_pokemons": total_pokemons,
                "types_disponibles": len(types_uniques),
                "liste_types": types_uniques,
                "pokemons_qui_evoluent": pokemons_qui_evoluent,
                "pokemons_forme_finale": total_pokemons - pokemons_qui_evoluent,
                "total_moyen": round(total_moyen, 1),
                "total_minimum": min(totaux),
                "total_maximum": max(totaux),
                "pokemon_plus_puissant": {
                    "name": pokemon_plus_puissant.name,
                    "total": pokemon_plus_puissant.total,
                    "types": pokemon_plus_puissant.types
                }
            }

            print("✅ Statistiques calculées avec succès")
            return statistiques

        except Exception as e:
            print(f"❌ Erreur lors du calcul des statistiques: {e}")
            return {"erreur": f"Impossible de calculer les statistiques: {e}"}