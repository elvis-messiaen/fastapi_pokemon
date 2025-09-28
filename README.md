# API Pokémon - Architecture Clean Code

## 🎯 Vue d'ensemble

Cette API REST a été **transformée** d'un code monolithique vers une **architecture Clean Code** complète. Le projet démontre les bonnes pratiques de développement avec FastAPI et Python.

### 🔄 Transformation réalisée

**AVANT :** Code monolithique avec toute la logique dans `main.py`
**APRÈS :** Architecture en couches avec séparation claire des responsabilités

## 🏗️ Architecture Clean Code

```
📁 Projet
├── 📄 main.py                    # Point d'entrée et configuration FastAPI
├── 📄 dependencies.py            # Configuration injection de dépendances
├── 📄 pokemons.json              # Données source (150 Pokémons)
├── 📄 exemple.md                 # Tutorial complet Clean Code + PostgreSQL
│
├── 📁 interfaces/                # 🔗 Contrats et abstractions
│   ├── pokemon_repository_interface.py
│   └── pokemon_service_interface.py
│
├── 📁 models/                    # 🎭 Entités métier
│   ├── pokemon.py                # Modèle principal avec logique business
│   └── criteres_recherche.py     # Encapsulation des critères de recherche
│
├── 📁 repositories/              # 💾 Couche d'accès aux données
│   └── pokemon_json_repository.py # Implémentation JSON (prêt pour PostgreSQL)
│
├── 📁 services/                  # ⚙️ Logique métier
│   ├── pokemon_service.py        # Service principal d'orchestration
│   ├── filtrage_service.py       # Service spécialisé de filtrage
│   ├── tri_service.py            # Service spécialisé de tri
│   └── conversion_service.py     # Service de conversion de données
│
└── 📁 controllers/               # 🌐 Couche HTTP
    ├── __init__.py
    └── pokemon_controller.py     # Endpoints FastAPI
```

## 🚀 Démarrage rapide

### Prérequis
- Python 3.8+
- FastAPI et Uvicorn installés

### Installation et lancement
```bash
# Installer les dépendances
pip install fastapi uvicorn

# Lancer l'application
python main.py

# Ou avec uvicorn directement
uvicorn main:app --reload
```

### URLs importantes
- **API** : http://localhost:8000/api/v1/pokemons
- **Documentation** : http://localhost:8000/docs
- **ReDoc** : http://localhost:8000/redoc
- **Santé** : http://localhost:8000/health
- **Info système** : http://localhost:8000/system/info

## 📚 Endpoints disponibles

### 🔍 Consultation

| Méthode | URL | Description |
|---------|-----|-------------|
| `GET` | `/api/v1/pokemons/` | Liste tous les Pokémons |
| `GET` | `/api/v1/pokemons/{id}` | Récupère un Pokémon par ID |
| `GET` | `/api/v1/pokemons/search/` | Recherche avancée avec filtres |
| `GET` | `/api/v1/pokemons/types/` | Liste tous les types disponibles |
| `GET` | `/api/v1/pokemons/statistiques/` | Statistiques globales |

### ✏️ Modification

| Méthode | URL | Description |
|---------|-----|-------------|
| `POST` | `/api/v1/pokemons/` | Crée un nouveau Pokémon (ID auto) |
| `PUT` | `/api/v1/pokemons/{id}` | Met à jour un Pokémon existant |
| `DELETE` | `/api/v1/pokemons/{id}` | Supprime un Pokémon |

### 🔧 Système

| Méthode | URL | Description |
|---------|-----|-------------|
| `GET` | `/health` | Vérification de santé |
| `GET` | `/system/info` | Informations architecture |

## 🔎 Exemples d'utilisation

### Recherche basique
```bash
curl http://localhost:8000/api/v1/pokemons/1
```

### Recherche avancée
```bash
# Pokémons de type Electric
curl "http://localhost:8000/api/v1/pokemons/search/?types=Electric"

# Pokémons puissants (total > 500) triés par nom
curl "http://localhost:8000/api/v1/pokemons/search/?totalgt=500&sortby=name&order=asc"

# Pokémons qui évoluent, de type Grass ou Poison
curl "http://localhost:8000/api/v1/pokemons/search/?types=Grass,Poison&evo=true"
```

### Création d'un Pokémon
```bash
curl -X POST http://localhost:8000/api/v1/pokemons/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "MonPokemon",
    "types": ["Normal"],
    "total": 400,
    "hp": 80,
    "attack": 70,
    "defense": 60,
    "attack_special": 65,
    "defense_special": 55,
    "speed": 70
  }'
```

## 🏛️ Patterns appliqués

### 🔄 Repository Pattern
- **Interface** : `PokemonRepositoryInterface`
- **Implémentation** : `PokemonJsonRepository`
- **Avantage** : Facilite le changement vers PostgreSQL

### 💉 Dependency Injection
- **Configuration** : `dependencies.py`
- **Utilisation** : FastAPI `Depends()`
- **Avantage** : Découplage et testabilité

### 🎯 Service Layer
- **Orchestration** : `PokemonService`
- **Spécialisés** : `FiltrageService`, `TriService`, `ConversionService`
- **Avantage** : Logique métier centralisée

### 🔌 Interface Segregation
- **Contrats** : Interfaces abstraites
- **Implémentations** : Classes concrètes
- **Avantage** : Flexibilité et évolutivité

## 📖 Fonctionnalités métier

### 🎮 Modèle Pokémon
- **Attributs** : nom, types, statistiques, évolution
- **Méthodes business** : `est_puissant()`, `peut_evoluer()`, `obtenir_type_principal()`
- **Validation** : Contrôles de cohérence intégrés

### 🔍 Recherche avancée
- **Filtres** : par types, évolution, statistiques
- **Tri** : par ID, nom, total (asc/desc)
- **Combinaisons** : Filtres multiples possibles

### 📊 Statistiques
- Nombre total de Pokémons
- Types disponibles
- Répartition par évolution
- Moyennes des statistiques

## 🛠️ Développement

### Structure du code
```python
# Exemple d'ajout d'une nouvelle fonctionnalité

# 1. Modifier l'interface si nécessaire
class PokemonServiceInterface:
    @abstractmethod
    def nouvelle_fonction(self) -> dict:
        pass

# 2. Implémenter dans le service
class PokemonService:
    def nouvelle_fonction(self) -> dict:
        # Logique métier
        return {"result": "success"}

# 3. Ajouter l'endpoint dans le controller
@router.get("/nouvelle-route")
def nouvelle_route(service: PokemonServiceInterface = Depends(get_pokemon_service)):
    return service.nouvelle_fonction()
```

### Tests recommandés
```python
# Tests unitaires par couche
def test_pokemon_model():
    # Test des méthodes métier

def test_repository():
    # Test d'accès aux données

def test_service():
    # Test de logique métier

def test_controller():
    # Test des endpoints HTTP
```

## 🚀 Évolution vers PostgreSQL

Le projet inclut un **tutorial complet** dans `exemple.md` pour migrer vers PostgreSQL sur Azure.

### Migration simple
```python
# 1. Créer PokemonPostgreSQLRepository
class PokemonPostgreSQLRepository(PokemonRepositoryInterface):
    # Implémentation PostgreSQL

# 2. Modifier dependencies.py
def get_pokemon_repository():
    return PokemonPostgreSQLRepository(db_session)

# 3. Le reste du code reste inchangé !
```

## 📋 Bonnes pratiques appliquées

### ✅ Clean Code
- **Une fonction = une responsabilité**
- **Noms explicites et significatifs**
- **Commentaires exhaustifs en français**
- **Code auto-documenté**

### ✅ SOLID Principles
- **S** : Single Responsibility (services spécialisés)
- **O** : Open/Closed (extensible via interfaces)
- **L** : Liskov Substitution (implémentations interchangeables)
- **I** : Interface Segregation (interfaces spécifiques)
- **D** : Dependency Inversion (dépend des abstractions)

### ✅ Architecture hexagonale
- **Couche métier** : Models et Services
- **Couche application** : Controllers
- **Couche infrastructure** : Repository
- **Adapters** : Interfaces

## 🔧 Configuration

### Variables d'environnement
```bash
# Fichier .env (recommandé)
ENVIRONMENT=development  # development, testing, production
DATABASE_URL=postgresql://...  # Pour migration PostgreSQL
LOG_LEVEL=info
```

### Environments
- **Development** : Repository JSON local
- **Testing** : Repository en mémoire
- **Production** : Repository PostgreSQL

## 📚 Apprentissage

Ce projet a été conçu comme **outil pédagogique** avec :

- 📝 **Commentaires détaillés** en français sur chaque fonction
- 🏗️ **Architecture progressive** du simple vers le complexe
- 📖 **Documentation exhaustive** des patterns utilisés
- 🔍 **Exemples concrets** d'utilisation
- 🚀 **Guide de migration** vers des technologies avancées

### Ordre d'étude recommandé
1. 📄 `main.py` - Point d'entrée et configuration
2. 🎭 `models/pokemon.py` - Entités métier
3. 🔗 `interfaces/` - Contrats et abstractions
4. 💾 `repositories/` - Accès aux données
5. ⚙️ `services/` - Logique métier
6. 🌐 `controllers/` - Couche HTTP
7. 💉 `dependencies.py` - Injection de dépendances

## 🎯 Résultat final

**Transformation réussie** d'un code monolithique vers une architecture **professionnelle**, **maintenable** et **évolutive**, prête pour la production avec des fonctionnalités avancées comme :

- ✅ **API REST complète** avec documentation automatique
- ✅ **Architecture découplée** et testable
- ✅ **Gestion d'erreurs** robuste
- ✅ **Validation automatique** des données
- ✅ **Monitoring** avec endpoints de santé
- ✅ **Extensibilité** via injection de dépendances
- ✅ **Migration facile** vers base de données

Cette implémentation respecte les **standards industriels** et peut servir de **base solide** pour des projets plus complexes.

---

## 🚀 Commandes de lancement

```bash
# Lancement standard
python main.py

# Ou avec uvicorn directement
uvicorn main:app --reload

# Documentation disponible sur
http://127.0.0.1:8000/docs
```