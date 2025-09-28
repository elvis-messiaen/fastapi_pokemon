# Point d'entrée principal de l'application FastAPI
# Ce fichier configure et démarre l'application en utilisant l'architecture Clean Code

from fastapi import FastAPI
from controllers.pokemon_controller import router as pokemon_router
from dependencies import validate_dependencies, get_dependency_info
import uvicorn

# Création de l'instance principale de l'application FastAPI
app = FastAPI(
    title="API Pokémon - Architecture Clean Code",
    description="""
    API REST pour la gestion des Pokémons utilisant une architecture Clean Code.

    **Fonctionnalités principales :**
    - Consultation de tous les Pokémons
    - Recherche par ID spécifique
    - Recherche avancée avec filtres multiples
    - Création de nouveaux Pokémons (avec ID auto-généré)
    - Modification de Pokémons existants
    - Suppression de Pokémons

    **Architecture :**
    - **Controllers** : Gestion des requêtes HTTP et validation
    - **Services** : Logique métier et orchestration
    - **Repository** : Accès aux données (actuellement JSON)
    - **Models** : Entités métier avec validation
    - **Interfaces** : Contrats pour l'inversion de dépendance

    **Patterns appliqués :**
    - Repository Pattern pour l'abstraction des données
    - Dependency Injection pour le découplage
    - Service Layer pour la logique métier
    - Interface Segregation pour la flexibilité
    """,
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Inclusion du routeur des Pokémons avec préfixe et tags
app.include_router(
    pokemon_router,
    prefix="/api/v1",  # Préfixe pour versioning de l'API
    tags=["Pokémons"],  # Groupement dans la documentation
    responses={
        404: {"description": "Pokémon non trouvé"},
        422: {"description": "Erreur de validation des données"},
        500: {"description": "Erreur interne du serveur"}
    }
)

# Endpoint de santé pour vérifier le bon fonctionnement de l'application
@app.get("/health", tags=["Système"])
def health_check():
    """
    Endpoint de santé pour vérifier que l'application fonctionne correctement.

    Vérifie :
    - Le bon fonctionnement des dépendances
    - La disponibilité des données
    - L'état général de l'application

    Returns:
        dict: Status de santé avec informations détaillées

    Exemple de réponse :
    ```json
    {
        "status": "healthy",
        "dependencies": "OK",
        "data_available": true,
        "message": "Toutes les dépendances fonctionnent correctement"
    }
    ```

    **Utilité :**
    - Monitoring automatique de l'application
    - Vérification avant déploiement
    - Diagnostic rapide des problèmes
    """
    try:
        # Import local pour éviter les dépendances circulaires
        from dependencies import create_health_check_endpoint
        return create_health_check_endpoint()

    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e),
            "message": "Erreur lors de la vérification de santé"
        }

# Endpoint d'information sur l'architecture et les dépendances
@app.get("/system/info", tags=["Système"])
def system_info():
    """
    Fournit des informations détaillées sur la configuration système.

    Returns:
        dict: Informations sur l'architecture et les dépendances

    **Informations retournées :**
    - Type de repository utilisé
    - Type de service principal
    - Source de données actuelle
    - Status des dépendances
    - Timestamp de la vérification

    **Utilité :**
    - Debugging des problèmes de configuration
    - Documentation de l'environnement actuel
    - Audit de l'architecture utilisée
    """
    try:
        info = get_dependency_info()
        info["architecture"] = "Clean Code"
        info["api_version"] = "2.0.0"
        info["patterns"] = [
            "Repository Pattern",
            "Dependency Injection",
            "Service Layer",
            "Interface Segregation"
        ]
        return info

    except Exception as e:
        return {
            "status": "error",
            "error": str(e),
            "message": "Impossible de récupérer les informations système"
        }

# Endpoint de compatibilité avec l'ancienne API (redirection vers nouvelle structure)
@app.get("/pokemons", include_in_schema=False)
def redirect_old_pokemons():
    """
    Endpoint de compatibilité pour rediriger l'ancienne route vers la nouvelle.

    Cette route est conservée pour la rétrocompatibilité mais redirige vers
    la nouvelle structure d'API avec préfixe /api/v1.

    Returns:
        dict: Message de redirection avec nouvelle URL
    """
    return {
        "message": "Cette route a été déplacée",
        "nouvelle_url": "/api/v1/pokemons",
        "documentation": "/docs",
        "note": "Veuillez utiliser la nouvelle structure d'API"
    }

# Event handlers pour le cycle de vie de l'application
@app.on_event("startup")
async def startup_event():
    """
    Gestionnaire d'événement au démarrage de l'application.

    Actions effectuées :
    1. Validation de toutes les dépendances
    2. Vérification de la disponibilité des données
    3. Initialisation des services
    4. Affichage des informations de démarrage

    **Importance :**
    - Détection précoce des problèmes de configuration
    - Validation de l'environnement avant acceptation des requêtes
    - Information sur l'état de l'application au démarrage
    """
    print("🚀 Démarrage de l'API Pokémon - Architecture Clean Code")
    print("=" * 60)

    try:
        # Validation complète des dépendances
        print("🔍 Validation des dépendances...")
        validate_dependencies()

        # Affichage des informations de configuration
        info = get_dependency_info()
        print(f"📦 Repository: {info.get('repository_type', 'Unknown')}")
        print(f"⚙️  Service: {info.get('service_type', 'Unknown')}")
        print(f"📄 Source de données: {info.get('data_source', 'Unknown')}")

        print("✅ Application démarrée avec succès")
        print("📖 Documentation disponible sur : http://localhost:8000/docs")
        print("🏥 Endpoint de santé : http://localhost:8000/health")
        print("=" * 60)

    except Exception as e:
        print(f"❌ Erreur critique au démarrage: {e}")
        print("🛑 L'application ne peut pas démarrer correctement")
        raise  # Arrête le démarrage si les dépendances ne fonctionnent pas

@app.on_event("shutdown")
async def shutdown_event():
    """
    Gestionnaire d'événement à l'arrêt de l'application.

    Actions effectuées :
    1. Nettoyage des ressources
    2. Fermeture des connexions
    3. Sauvegarde si nécessaire
    4. Log de l'arrêt

    **Importance :**
    - Arrêt propre de l'application
    - Préservation de l'intégrité des données
    - Nettoyage des ressources système
    """
    print("🛑 Arrêt de l'API Pokémon")
    print("🧹 Nettoyage des ressources...")

    # Ici on pourrait ajouter :
    # - Sauvegarde des données en cours
    # - Fermeture des connexions base de données
    # - Nettoyage des caches
    # - Notification des services externes

    print("✅ Application arrêtée proprement")

# Configuration pour le développement local
if __name__ == "__main__":
    """
    Point d'entrée pour le lancement en mode développement.

    Configuration de développement :
    - Host: localhost (0.0.0.0 pour accès externe)
    - Port: 8000 (port par défaut FastAPI)
    - Reload: True (rechargement automatique en cas de modification)
    - Log level: info (niveau de détail des logs)

    **Commandes pour lancer l'application :**

    1. **Mode développement (depuis ce fichier) :**
    ```bash
    python main.py
    ```

    2. **Mode production avec uvicorn :**
    ```bash
    uvicorn main:app --host 0.0.0.0 --port 8000
    ```

    3. **Mode développement avec uvicorn :**
    ```bash
    uvicorn main:app --reload --port 8000
    ```

    **URLs importantes une fois lancé :**
    - API: http://localhost:8000/api/v1/pokemons
    - Documentation: http://localhost:8000/docs
    - ReDoc: http://localhost:8000/redoc
    - Santé: http://localhost:8000/health
    """
    print("🔧 Lancement en mode développement...")
    uvicorn.run(
        "main:app",           # Application à lancer
        host="127.0.0.1",     # Accès local uniquement
        port=8000,            # Port standard FastAPI
        reload=True,          # Rechargement automatique
        log_level="info"      # Niveau de log détaillé
    )

# Documentation supplémentaire pour les développeurs
"""
🏗️  ARCHITECTURE DE L'APPLICATION

Cette application utilise une architecture Clean Code avec les couches suivantes :

┌─────────────────────────────────────────────────────────────┐
│                     MAIN.PY (Point d'entrée)                │
├─────────────────────────────────────────────────────────────┤
│                    CONTROLLERS (HTTP)                       │
│  - pokemon_controller.py : Routes et validation HTTP        │
├─────────────────────────────────────────────────────────────┤
│                    SERVICES (Logique métier)                │
│  - pokemon_service.py : Orchestration principale            │
│  - filtrage_service.py : Logique de filtrage                │
│  - tri_service.py : Logique de tri                          │
│  - conversion_service.py : Conversion de données            │
├─────────────────────────────────────────────────────────────┤
│                   REPOSITORY (Accès données)                │
│  - pokemon_json_repository.py : Persistence JSON            │
├─────────────────────────────────────────────────────────────┤
│                     MODELS (Entités)                        │
│  - pokemon.py : Modèle métier principal                     │
│  - criteres_recherche.py : Encapsulation des critères       │
├─────────────────────────────────────────────────────────────┤
│                   INTERFACES (Contrats)                     │
│  - pokemon_repository_interface.py : Contrat repository     │
│  - pokemon_service_interface.py : Contrat service           │
├─────────────────────────────────────────────────────────────┤
│                  DEPENDENCIES (Injection)                   │
│  - dependencies.py : Configuration des dépendances         │
└─────────────────────────────────────────────────────────────┘

🔄 FLUX DE REQUÊTE :

1. Client HTTP → main.py (FastAPI)
2. main.py → pokemon_controller.py (routage)
3. Controller → pokemon_service.py (via injection)
4. Service → repository + autres services (via injection)
5. Repository → Fichier JSON (données)
6. Réponse dans le sens inverse avec transformations

✨ AVANTAGES DE CETTE ARCHITECTURE :

- **Séparation des responsabilités** : Chaque couche a un rôle précis
- **Testabilité** : Chaque composant peut être testé isolément
- **Flexibilité** : Facile de changer d'implémentation (JSON → PostgreSQL)
- **Maintenabilité** : Code organisé et facile à comprendre
- **Extensibilité** : Ajout de fonctionnalités sans casser l'existant

🛠️  POUR AJOUTER UNE NOUVELLE FONCTIONNALITÉ :

1. Modifier l'interface si nécessaire
2. Implémenter dans le service approprié
3. Ajouter la route dans le controller
4. Tester chaque couche indépendamment

📝 EXEMPLE DE MIGRATION VERS POSTGRESQL :

Pour migrer vers PostgreSQL, il suffit de :
1. Créer PokemonPostgreSQLRepository qui implémente PokemonRepositoryInterface
2. Modifier dependencies.py pour utiliser le nouveau repository
3. Le reste du code reste inchangé !
"""