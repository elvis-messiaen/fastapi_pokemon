# Configuration de l'injection de dépendances
# Ce fichier configure comment FastAPI crée et injecte les dépendances

from fastapi import Depends
from datetime import datetime
from interfaces.pokemon_repository_interface import PokemonRepositoryInterface
from repositories.pokemon_json_repository import PokemonJsonRepository
from interfaces.pokemon_service_interface import PokemonServiceInterface
from services.pokemon_service import PokemonService

def get_pokemon_repository() -> PokemonRepositoryInterface:
    """
    Factory pour créer et configurer le repository des Pokémons.

    Cette fonction est une "factory" (usine) qui :
    1. Crée une instance du repository approprié
    2. Le configure avec les paramètres nécessaires
    3. Retourne l'interface (pas l'implémentation concrète)

    **Avantages de cette approche :**
    - **Découplage** : Le code dépend de l'interface, pas de l'implémentation
    - **Flexibilité** : Facile de changer d'implémentation (JSON -> PostgreSQL)
    - **Testabilité** : Facile de mocker pour les tests unitaires
    - **Configuration centralisée** : Tous les paramètres sont ici

    **Pattern Dependency Injection :**
    - Cette fonction définit COMMENT créer le repository
    - FastAPI l'appellera automatiquement quand nécessaire
    - Chaque appel peut retourner la même instance (singleton) ou une nouvelle

    Returns:
        PokemonRepositoryInterface: Repository configuré prêt à l'emploi

    **Comment changer d'implémentation :**
    Pour passer de JSON à PostgreSQL, il suffit de changer cette ligne :
    ```python
    # Au lieu de :
    return PokemonJsonRepository("pokemons.json")

    # Utiliser :
    return PokemonPostgreSQLRepository(db_session)
    ```
    Le reste du code n'a pas besoin de changer !

    **Exemple d'utilisation automatique par FastAPI :**
    ```python
    @app.get("/pokemons")
    def get_pokemons(repo: PokemonRepositoryInterface = Depends(get_pokemon_repository)):
        # FastAPI appelle automatiquement get_pokemon_repository()
        # et injecte le résultat dans le paramètre 'repo'
        return repo.obtenir_tous_pokemons()
    ```
    """
    # Configuration du chemin vers le fichier JSON
    # Dans un vrai projet, ceci viendrait de variables d'environnement
    chemin_fichier_json = "pokemons.json"

    # Création et retour de l'instance configurée
    # On retourne l'interface, pas la classe concrète
    repository = PokemonJsonRepository(chemin_fichier_json)

    print("🏭 Repository Pokemon (JSON) créé et configuré")
    return repository

def get_pokemon_service(
    pokemon_repository: PokemonRepositoryInterface = Depends(get_pokemon_repository)
) -> PokemonServiceInterface:
    """
    Factory pour créer et configurer le service principal des Pokémons.

    Cette fonction montre comment injecter des dépendances en cascade :
    1. FastAPI appelle get_pokemon_repository() pour créer le repository
    2. Le repository créé est injecté ici comme paramètre
    3. On crée le service en lui passant le repository
    4. On retourne le service configuré

    **Chaîne de dépendances :**
    ```
    Controller -> Service -> Repository -> Data Source
                   ↑           ↑           ↑
                FastAPI    FastAPI    JSON File
               injections  injections
    ```

    **Avantages de cette chaîne :**
    - **Séparation des responsabilités** : Chaque couche a son rôle
    - **Inversion de dépendance** : Les couches hautes ne connaissent pas les détails des couches basses
    - **Facilité de test** : On peut mocker n'importe quelle couche
    - **Flexibilité** : On peut changer une couche sans affecter les autres

    Args:
        pokemon_repository: Repository injecté automatiquement par FastAPI

    Returns:
        PokemonServiceInterface: Service configuré avec toutes ses dépendances

    **Exemple d'extension :**
    Si on avait besoin d'autres services (ex: cache, logging), on les injecterait ici :
    ```python
    def get_pokemon_service(
        pokemon_repository: PokemonRepositoryInterface = Depends(get_pokemon_repository),
        cache_service: CacheServiceInterface = Depends(get_cache_service),
        logger: LoggerInterface = Depends(get_logger)
    ) -> PokemonServiceInterface:
        return PokemonService(pokemon_repository, cache_service, logger)
    ```
    """
    # Création du service avec injection de sa dépendance
    service = PokemonService(pokemon_repository)

    print("🏭 Service Pokemon créé avec dépendances injectées")
    return service

# Configuration alternative pour différents environnements
def get_pokemon_repository_for_environment(environment: str = "development") -> PokemonRepositoryInterface:
    """
    Factory alternative qui choisit le repository selon l'environnement.

    Cette fonction montre comment adapter l'injection selon le contexte :
    - Development : Fichier JSON local
    - Testing : Repository en mémoire
    - Production : Base de données PostgreSQL

    Args:
        environment: Type d'environnement ("development", "testing", "production")

    Returns:
        PokemonRepositoryInterface: Repository adapté à l'environnement

    **Utilisation avec variables d'environnement :**
    ```python
    import os

    def get_pokemon_repository() -> PokemonRepositoryInterface:
        env = os.getenv("ENVIRONMENT", "development")
        return get_pokemon_repository_for_environment(env)
    ```

    **Pattern Strategy appliqué :**
    Cette fonction implémente le pattern Strategy pour choisir
    l'algorithme (repository) approprié selon le contexte.
    """
    if environment == "development":
        print("🔧 Mode développement : Repository JSON")
        return PokemonJsonRepository("pokemons.json")

    elif environment == "testing":
        print("🧪 Mode test : Repository en mémoire")
        # Pour les tests, on pourrait utiliser un repository en mémoire
        # return PokemonInMemoryRepository()
        # Pour l'instant, on utilise JSON avec des données de test
        return PokemonJsonRepository("pokemons_test.json")

    elif environment == "production":
        print("🚀 Mode production : Repository PostgreSQL")
        # En production, on utiliserait PostgreSQL
        # return PokemonPostgreSQLRepository(get_database_session())
        # Pour l'instant, on utilise JSON (à remplacer plus tard)
        return PokemonJsonRepository("pokemons.json")

    else:
        print(f"⚠️  Environnement inconnu '{environment}', utilisation du mode développement")
        return PokemonJsonRepository("pokemons.json")

# Fonctions utilitaires pour la gestion des dépendances

def validate_dependencies():
    """
    Valide que toutes les dépendances peuvent être créées correctement.

    Cette fonction est utile :
    - Au démarrage de l'application pour vérifier la configuration
    - Dans les tests d'intégration
    - Pour le debugging des problèmes de configuration

    **Utilisation au démarrage :**
    ```python
    # Dans main.py
    @app.on_event("startup")
    async def startup_event():
        validate_dependencies()
        print("✅ Toutes les dépendances sont correctement configurées")
    ```

    Raises:
        Exception: Si une dépendance ne peut pas être créée
    """
    try:
        print("🔍 Validation des dépendances...")

        # Test de création du repository
        repository = get_pokemon_repository()
        print(f"   ✅ Repository: {type(repository).__name__}")

        # Test de création du service
        service = get_pokemon_service(repository)
        print(f"   ✅ Service: {type(service).__name__}")

        # Test d'une opération basique
        types_disponibles = service.obtenir_types_disponibles()
        print(f"   ✅ Opération test: {len(types_disponibles)} types trouvés")

        print("✅ Validation des dépendances réussie")

    except Exception as e:
        print(f"❌ Erreur de validation des dépendances: {e}")
        raise

def get_dependency_info() -> dict:
    """
    Retourne des informations sur la configuration actuelle des dépendances.

    Returns:
        dict: Informations de configuration

    **Utilité :**
    - Debugging des problèmes de configuration
    - Documentation de l'environnement actuel
    - Monitoring et logging

    **Exemple de retour :**
    ```json
    {
        "repository_type": "PokemonJsonRepository",
        "service_type": "PokemonService",
        "data_source": "pokemons.json",
        "status": "active"
    }
    ```
    """
    try:
        repository = get_pokemon_repository()
        service = get_pokemon_service(repository)

        return {
            "repository_type": type(repository).__name__,
            "service_type": type(service).__name__,
            "data_source": getattr(repository, 'fichier_json', 'Unknown'),
            "status": "active",
            "timestamp": str(datetime.now()) if 'datetime' in globals() else "N/A"
        }

    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "timestamp": str(datetime.now()) if 'datetime' in globals() else "N/A"
        }

# Endpoint de santé pour vérifier les dépendances (optionnel)
def create_health_check_endpoint():
    """
    Crée un endpoint de santé pour vérifier que les dépendances fonctionnent.

    **Utilisation dans main.py :**
    ```python
    from dependencies import create_health_check_endpoint

    @app.get("/health")
    def health_check():
        return create_health_check_endpoint()
    ```

    Returns:
        dict: Status de santé de l'application
    """
    try:
        # Validation rapide des dépendances
        repository = get_pokemon_repository()
        service = get_pokemon_service(repository)

        # Test d'une opération simple
        stats = service.obtenir_statistiques_globales()

        return {
            "status": "healthy",
            "dependencies": "OK",
            "data_available": stats.get("total_pokemons", 0) > 0,
            "message": "Toutes les dépendances fonctionnent correctement"
        }

    except Exception as e:
        return {
            "status": "unhealthy",
            "dependencies": "ERROR",
            "error": str(e),
            "message": "Problème avec les dépendances"
        }