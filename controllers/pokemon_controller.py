# Contrôleur pour les endpoints liés aux Pokémons
# Ce contrôleur fait le lien entre les requêtes HTTP et les services métier

from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends, Query, Path
from models.pokemon import Pokemon
from interfaces.pokemon_service_interface import PokemonServiceInterface
from dependencies import get_pokemon_service

# Création du router FastAPI pour grouper les routes Pokémon
router = APIRouter(
    prefix="/pokemons",  # Tous les endpoints commenceront par /pokemons
    tags=["Pokémons"],   # Groupe dans la documentation Swagger
    responses={404: {"description": "Pokémon non trouvé"}}  # Réponse commune
)

class PokemonController:
    """
    Contrôleur gérant tous les endpoints liés aux Pokémons.

    Responsabilités du contrôleur :
    - Recevoir et valider les paramètres HTTP
    - Appeler les services métier appropriés
    - Transformer les réponses en format HTTP
    - Gérer les erreurs et codes de statut
    - Documentation API (via les annotations FastAPI)

    Ce que le contrôleur NE fait PAS :
    - Logique métier (délégué aux services)
    - Accès direct aux données (délégué au repository via les services)
    - Calculs complexes (délégué aux services spécialisés)

    Analogie : Le contrôleur est comme un serveur dans un restaurant.
    Il prend la commande, la transmet en cuisine, et rapporte le plat.
    Il ne cuisine pas lui-même.

    Architecture Clean Code :
    - Dépend de l'interface PokemonServiceInterface (inversion de dépendance)
    - Chaque méthode a une responsabilité unique (un endpoint = une action)
    - Code réutilisable et testable
    """

    @staticmethod
    @router.get("/", response_model=List[Pokemon])
    def obtenir_tous_pokemons(
        pokemon_service: PokemonServiceInterface = Depends(get_pokemon_service)  # Injection automatique par FastAPI
    ) -> List[Pokemon]:
        """
        Récupère la liste complète des Pokémons.

        **Endpoint:** GET /pokemons/

        **Fonctionnalité:**
        - Retourne tous les Pokémons disponibles
        - Conversion automatique en objets métier
        - Tri par ID croissant par défaut

        **Réponses possibles:**
        - 200: Liste des Pokémons (peut être vide)
        - 500: Erreur interne du serveur

        **Exemple d'utilisation:**
        ```
        GET /pokemons/
        ```

        **Exemple de réponse:**
        ```json
        [
            {
                "id": 1,
                "name": "Bulbasaur",
                "types": ["Grass", "Poison"],
                "total": 318,
                "hp": 45,
                ...
            }
        ]
        ```

        Args:
            pokemon_service: Service métier injecté automatiquement

        Returns:
            List[Pokemon]: Liste de tous les Pokémons

        Note: Cette méthode ne peut pas échouer côté utilisateur.
        Si aucun Pokémon n'existe, elle retourne une liste vide.
        """
        try:
            # Délégation complète au service métier
            pokemons = pokemon_service.obtenir_tous_pokemons()

            # Le contrôleur ne fait que transmettre la réponse
            return pokemons

        except Exception as e:
            # En cas d'erreur inattendue, lever une exception HTTP
            raise HTTPException(
                status_code=500,
                detail=f"Erreur interne lors de la récupération des Pokémons: {str(e)}"
            )

    @staticmethod
    @router.get("/{pokemon_id}", response_model=Pokemon)
    def obtenir_pokemon_par_id(
        pokemon_id: int = Path(..., ge=1, description="ID du Pokémon (doit être positif)"),
        pokemon_service: PokemonServiceInterface = Depends(get_pokemon_service)
    ) -> Pokemon:
        """
        Récupère un Pokémon spécifique par son ID.

        **Endpoint:** GET /pokemons/{pokemon_id}

        **Paramètres:**
        - pokemon_id: Identifiant unique du Pokémon (entier positif)

        **Validations automatiques:**
        - pokemon_id doit être un entier >= 1

        **Réponses possibles:**
        - 200: Pokémon trouvé
        - 404: Pokémon non trouvé
        - 422: ID invalide (négatif ou non entier)

        **Exemple d'utilisation:**
        ```
        GET /pokemons/25  # Récupère Pikachu
        ```

        **Exemple de réponse (succès):**
        ```json
        {
            "id": 25,
            "name": "Pikachu",
            "types": ["Electric"],
            "total": 320,
            "hp": 35,
            ...
        }
        ```

        **Exemple de réponse (erreur):**
        ```json
        {
            "detail": "Pokémon avec l'ID 999 non trouvé"
        }
        ```

        Args:
            pokemon_id: ID du Pokémon à récupérer
            pokemon_service: Service métier injecté

        Returns:
            Pokemon: Objet Pokémon trouvé

        Raises:
            HTTPException: 404 si le Pokémon n'existe pas
        """
        try:
            # Délégation au service métier
            pokemon = pokemon_service.obtenir_pokemon_par_id(pokemon_id)

            # Vérification du résultat et gestion des erreurs
            if pokemon is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Pokémon avec l'ID {pokemon_id} non trouvé"
                )

            return pokemon

        except HTTPException:
            # Re-lever les exceptions HTTP (comme le 404 ci-dessus)
            raise

        except Exception as e:
            # Gérer les erreurs inattendues
            raise HTTPException(
                status_code=500,
                detail=f"Erreur lors de la récupération du Pokémon {pokemon_id}: {str(e)}"
            )

    @staticmethod
    @router.get("/search/", response_model=List[Pokemon])
    def rechercher_pokemons(
        types: Optional[str] = Query(None, description="Types recherchés séparés par virgules (ex: Fire,Water)"),
        evo: Optional[str] = Query(None, regex="^(true|false)$", description="Filtre d'évolution: 'true' ou 'false'"),
        totalgt: Optional[int] = Query(None, ge=0, description="Total minimum des statistiques"),
        totallt: Optional[int] = Query(None, ge=0, description="Total maximum des statistiques"),
        sortby: Optional[str] = Query(None, regex="^(id|name|total)$", description="Critère de tri: 'id', 'name', ou 'total'"),
        order: Optional[str] = Query("asc", regex="^(asc|desc)$", description="Ordre du tri: 'asc' ou 'desc'"),
        pokemon_service: PokemonServiceInterface = Depends(get_pokemon_service)
    ) -> List[Pokemon]:
        """
        Recherche des Pokémons selon des critères multiples.

        **Endpoint:** GET /pokemons/search/

        **Paramètres de recherche (tous optionnels):**
        - **types**: Types recherchés séparés par virgules (ex: "Fire,Water")
        - **evo**: Filtre d'évolution ("true" pour ceux qui évoluent, "false" pour les formes finales)
        - **totalgt**: Total minimum des statistiques (>= 0)
        - **totallt**: Total maximum des statistiques (>= 0)
        - **sortby**: Critère de tri ("id", "name", "total")
        - **order**: Ordre du tri ("asc" ou "desc", défaut: "asc")

        **Validations automatiques:**
        - evo: Uniquement "true" ou "false"
        - totalgt/totallt: Nombres positifs uniquement
        - sortby: Uniquement "id", "name", ou "total"
        - order: Uniquement "asc" ou "desc"

        **Logique de filtrage:**
        - Les filtres sont cumulatifs (ET logique)
        - Si aucun critère, retourne tous les Pokémons
        - Le tri est appliqué après le filtrage

        **Exemples d'utilisation:**

        Pokémons de type Feu:
        ```
        GET /pokemons/search/?types=Fire
        ```

        Pokémons puissants de type Eau ou Feu:
        ```
        GET /pokemons/search/?types=Water,Fire&totalgt=500&sortby=total&order=desc
        ```

        Formes finales (qui n'évoluent plus):
        ```
        GET /pokemons/search/?evo=false&sortby=name
        ```

        **Réponses:**
        - 200: Liste des Pokémons correspondants (peut être vide)
        - 422: Paramètres invalides
        - 400: Critères incohérents (ex: totalgt > totallt)

        Args:
            types: Types recherchés (chaîne séparée par virgules)
            evo: Filtre d'évolution ("true"/"false")
            totalgt: Total minimum
            totallt: Total maximum
            sortby: Critère de tri
            order: Ordre du tri
            pokemon_service: Service métier injecté

        Returns:
            List[Pokemon]: Pokémons correspondant aux critères

        Raises:
            HTTPException: 400 si les critères sont incohérents
        """
        try:
            # Validation métier des critères (cohérence)
            if totalgt is not None and totallt is not None and totalgt >= totallt:
                raise HTTPException(
                    status_code=400,
                    detail="Le total minimum ne peut pas être supérieur ou égal au total maximum"
                )

            # Délégation complète au service métier
            # Le service se charge de toute la logique de recherche
            pokemons = pokemon_service.rechercher_pokemons(
                types=types,
                evolution=evo,
                total_min=totalgt,
                total_max=totallt,
                tri=sortby,
                ordre=order
            )

            # Retour direct des résultats
            # Si aucun résultat, retourne une liste vide (pas d'erreur 404)
            return pokemons

        except HTTPException:
            # Re-lever les exceptions HTTP intentionnelles
            raise

        except Exception as e:
            # Gérer les erreurs inattendues
            raise HTTPException(
                status_code=500,
                detail=f"Erreur lors de la recherche: {str(e)}"
            )

    @staticmethod
    @router.post("/", response_model=Pokemon, status_code=201)
    def creer_pokemon(
        donnees_pokemon: dict,
        pokemon_service: PokemonServiceInterface = Depends(get_pokemon_service)
    ) -> Pokemon:
        """
        Crée un nouveau Pokémon.

        **Endpoint:** POST /pokemons/

        **Corps de la requête:**
        ```json
        {
            "name": "Nom du Pokémon",
            "types": ["Type1", "Type2"],
            "total": 500,
            "hp": 100,
            "attack": 100,
            "defense": 100,
            "attack_special": 100,
            "defense_special": 100,
            "speed": 100,
            "evolution_id": null
        }
        ```

        **Champs obligatoires:**
        - name: Nom du Pokémon (chaîne non vide)
        - types: Liste des types (au moins un)
        - total, hp, attack, defense, attack_special, defense_special, speed: Statistiques (entiers positifs)

        **Champs optionnels:**
        - evolution_id: ID du Pokémon d'évolution (null si forme finale)
        - id: Sera généré automatiquement (ignoré si fourni)

        **Validations:**
        - Nom unique (pas de doublons)
        - Statistiques cohérentes
        - Types valides
        - Données complètes

        **Réponses:**
        - 201: Pokémon créé avec succès
        - 400: Données invalides ou incomplètes
        - 409: Nom déjà existant

        **Exemple de réponse (succès):**
        ```json
        {
            "id": 152,
            "name": "Mew",
            "types": ["Psychic"],
            "total": 600,
            ...
        }
        ```

        Args:
            donnees_pokemon: Données du Pokémon à créer
            pokemon_service: Service métier injecté

        Returns:
            Pokemon: Pokémon créé avec ID généré

        Raises:
            HTTPException: 400/409 selon le type d'erreur
        """
        try:
            # Délégation complète au service métier
            # Le service gère toute la validation et logique de création
            pokemon_cree = pokemon_service.creer_pokemon(donnees_pokemon)

            # Retour du Pokémon créé avec code 201 (Created)
            return pokemon_cree

        except ValueError as e:
            # Erreurs de validation métier -> 400 Bad Request
            error_message = str(e)

            # Distinction entre erreur de validation et conflit de nom
            if "existe déjà" in error_message:
                raise HTTPException(status_code=409, detail=error_message)
            else:
                raise HTTPException(status_code=400, detail=error_message)

        except Exception as e:
            # Erreurs inattendues -> 500 Internal Server Error
            raise HTTPException(
                status_code=500,
                detail=f"Erreur lors de la création du Pokémon: {str(e)}"
            )

    @staticmethod
    @router.put("/{pokemon_id}", response_model=Pokemon)
    def mettre_a_jour_pokemon(
        pokemon_id: int = Path(..., ge=1, description="ID du Pokémon à mettre à jour"),
        donnees_pokemon: dict = ...,
        pokemon_service: PokemonServiceInterface = Depends(get_pokemon_service)
    ) -> Pokemon:
        """
        Met à jour un Pokémon existant.

        **Endpoint:** PUT /pokemons/{pokemon_id}

        Args:
            pokemon_id: ID du Pokémon à mettre à jour
            donnees_pokemon: Nouvelles données complètes
            pokemon_service: Service métier injecté

        Returns:
            Pokemon: Pokémon mis à jour

        Raises:
            HTTPException: 404 si non trouvé, 400 si données invalides
        """
        try:
            pokemon_mis_a_jour = pokemon_service.mettre_a_jour_pokemon(pokemon_id, donnees_pokemon)

            if pokemon_mis_a_jour is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Pokémon avec l'ID {pokemon_id} non trouvé"
                )

            return pokemon_mis_a_jour

        except HTTPException:
            raise

        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Erreur lors de la mise à jour: {str(e)}"
            )

    @staticmethod
    @router.delete("/{pokemon_id}", status_code=204)
    def supprimer_pokemon(
        pokemon_id: int = Path(..., ge=1, description="ID du Pokémon à supprimer"),
        pokemon_service: PokemonServiceInterface = Depends(get_pokemon_service)
    ):
        """
        Supprime un Pokémon.

        **Endpoint:** DELETE /pokemons/{pokemon_id}

        Args:
            pokemon_id: ID du Pokémon à supprimer
            pokemon_service: Service métier injecté

        Returns:
            None (status 204 No Content)

        Raises:
            HTTPException: 404 si le Pokémon n'existe pas
        """
        try:
            succes = pokemon_service.supprimer_pokemon(pokemon_id)

            if not succes:
                raise HTTPException(
                    status_code=404,
                    detail=f"Pokémon avec l'ID {pokemon_id} non trouvé"
                )

            # Retour vide avec code 204 (No Content)
            return

        except HTTPException:
            raise

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Erreur lors de la suppression: {str(e)}"
            )

    @staticmethod
    @router.get("/stats/types", response_model=List[str])
    def obtenir_types_disponibles(
        pokemon_service: PokemonServiceInterface = Depends(get_pokemon_service)
    ) -> List[str]:
        """
        Récupère la liste de tous les types de Pokémons disponibles.

        **Endpoint:** GET /pokemons/stats/types

        **Fonctionnalité:**
        - Analyse tous les Pokémons existants
        - Extrait les types uniques
        - Retourne une liste triée alphabétiquement

        **Utilité:**
        - Auto-complétion pour les formulaires
        - Validation côté client
        - Statistiques et analyses

        **Exemple de réponse:**
        ```json
        [
            "Bug", "Dark", "Dragon", "Electric", "Fairy",
            "Fighting", "Fire", "Flying", "Ghost", "Grass",
            "Ground", "Ice", "Normal", "Poison", "Psychic",
            "Rock", "Steel", "Water"
        ]
        ```

        Args:
            pokemon_service: Service métier injecté

        Returns:
            List[str]: Liste triée des types disponibles
        """
        try:
            types = pokemon_service.obtenir_types_disponibles()
            return types

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Erreur lors de la récupération des types: {str(e)}"
            )

    @staticmethod
    @router.get("/stats/globales")
    def obtenir_statistiques_globales(
        pokemon_service: PokemonServiceInterface = Depends(get_pokemon_service)
    ) -> dict:
        """
        Fournit des statistiques globales sur la collection de Pokémons.

        **Endpoint:** GET /pokemons/stats/globales

        **Informations fournies:**
        - Nombre total de Pokémons
        - Nombre de types différents
        - Statistiques d'évolution
        - Statistiques de puissance (total)
        - Pokémon le plus puissant

        **Exemple de réponse:**
        ```json
        {
            "total_pokemons": 151,
            "types_disponibles": 18,
            "pokemons_qui_evoluent": 78,
            "pokemons_forme_finale": 73,
            "total_moyen": 435.5,
            "total_minimum": 180,
            "total_maximum": 780,
            "pokemon_plus_puissant": {
                "name": "Mewtwo",
                "total": 680,
                "types": ["Psychic"]
            }
        }
        ```

        Args:
            pokemon_service: Service métier injecté

        Returns:
            dict: Statistiques complètes de la collection
        """
        try:
            stats = pokemon_service.obtenir_statistiques_globales()
            return stats

        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Erreur lors du calcul des statistiques: {str(e)}"
            )