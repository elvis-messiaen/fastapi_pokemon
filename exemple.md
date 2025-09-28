# Tutoriel : Architecture Clean Code

## Qu'est-ce que le Clean Code ?

Le Clean Code est une approche de développement qui vise à créer du code **lisible**, **maintenable** et **testable**. Il se base sur des principes fondamentaux qui organisent le code en couches bien distinctes.

## Principe fondamental : Séparation des responsabilités

Imaginez une pizzeria :
- **Le serveur** prend les commandes (Contrôleur)
- **Le chef** prépare les pizzas (Service)
- **L'aide-cuisinier** va chercher les ingrédients (Repository)
- **La recette** définit comment faire une pizza (Interface)

Chaque personne a **UN SEUL** rôle et ne fait **QU'UNE SEULE** chose.

## Les couches de l'architecture Clean Code

```
┌─────────────────────────────────────┐
│           CONTRÔLEURS               │  ← Reçoit les requêtes HTTP
│         (Point d'entrée)            │
└─────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────┐
│            SERVICES                 │  ← Contient la logique métier
│         (Logique métier)            │
└─────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────┐
│          REPOSITORIES               │  ← Accède aux données
│        (Accès aux données)          │
└─────────────────────────────────────┘
                    ↓
┌─────────────────────────────────────┐
│            DONNÉES                  │  ← Base de données, fichiers...
│       (JSON, DB, API...)            │
└─────────────────────────────────────┘
```

## 1. Qu'est-ce qu'une INTERFACE ?

**Définition simple :** Une interface est comme un **contrat** ou une **promesse**. Elle dit "voici ce que tu DOIS faire" sans dire "voici COMMENT le faire".

**Analogie :**
- Interface = Menu d'un restaurant (liste des plats disponibles)
- Implémentation = Recette du chef (comment faire chaque plat)

**Pourquoi utiliser des interfaces ?**
- **Flexibilité** : Peut changer la façon de faire sans casser le reste
- **Testabilité** : Peut simuler des comportements facilement
- **Clarté** : Définit clairement ce qu'une classe doit faire

## 2. Qu'est-ce qu'une CLASSE ?

**Définition simple :** Une classe est un **modèle** ou un **plan** pour créer des objets.

**Analogie :**
- Classe = Plan d'une maison
- Objet = Maison construite à partir du plan

**Types de classes en Clean Code :**

### 📋 **Classes Modèles (Models)**
- **Rôle** : Représentent les "choses" de votre application
- **Contenu** : Données + comportements liés à ces données
- **Exemple** : Classe Pokemon avec ses caractéristiques

### 🏪 **Classes Repository**
- **Rôle** : S'occupent de récupérer/sauvegarder les données
- **Contenu** : Méthodes pour accéder aux fichiers, bases de données...
- **Exemple** : PokemonRepository qui lit un fichier JSON

### ⚙️ **Classes Service**
- **Rôle** : Contiennent la logique métier (les règles de votre application)
- **Contenu** : Traitements complexes, calculs, orchestration
- **Exemple** : PokemonService qui gère la recherche de Pokémons

### 🌐 **Classes Controller**
- **Rôle** : Reçoivent les demandes et renvoient les réponses
- **Contenu** : Endpoints HTTP, validation des entrées
- **Exemple** : PokemonController qui expose l'API REST

## 3. Qu'est-ce qu'un SERVICE ?

**Définition simple :** Un service est une classe qui contient la **logique métier** de votre application.

**Analogie :**
- Service = Chef cuisinier dans un restaurant
- Il connaît toutes les recettes (logique métier)
- Il orchestre la préparation des plats

**Caractéristiques d'un bon service :**
- **Une responsabilité claire** (ex: gestion des Pokémons)
- **Pas de détails techniques** (pas de SQL, pas de HTTP)
- **Réutilisable** dans différents contextes

## 4. EXEMPLES CONCRETS

### Interface (Contrat)

Les interfaces définissent les contrats que doivent respecter les classes.

```python
# interfaces/pokemon_repository_interface.py
from abc import ABC, abstractmethod
from typing import List, Optional
from models.pokemon import Pokemon

class PokemonRepositoryInterface(ABC):
    """
    Interface définissant les opérations sur les données Pokémon.
    Permet de découpler la logique métier de la source de données.
    """

    @abstractmethod
    def obtenir_tous_pokemons(self) -> List[dict]:
        """Récupère tous les Pokémons depuis la source de données."""
        pass

    @abstractmethod
    def obtenir_pokemon_par_id(self, pokemon_id: int) -> Optional[dict]:
        """Récupère un Pokémon par son ID."""
        pass

    @abstractmethod
    def sauvegarder_pokemon(self, pokemon: dict) -> dict:
        """Sauvegarde un nouveau Pokémon."""
        pass

# interfaces/pokemon_service_interface.py
from abc import ABC, abstractmethod
from typing import List, Optional, Union
from models.pokemon import Pokemon

class PokemonServiceInterface(ABC):
    """
    Interface définissant les services métier pour les Pokémons.
    """

    @abstractmethod
    def rechercher_pokemons(
        self,
        types: Optional[str],
        evolution: Optional[str],
        total_min: Optional[int],
        total_max: Optional[int],
        tri: Optional[str],
        ordre: Optional[str]
    ) -> List[Pokemon]:
        """Recherche des Pokémons selon des critères."""
        pass

    @abstractmethod
    def creer_pokemon(self, donnees_pokemon: dict) -> Pokemon:
        """Crée un nouveau Pokémon avec génération automatique d'ID."""
        pass
```

## 2. Models (Classes métier)

Les modèles représentent les entités métier de l'application.

```python
# models/pokemon.py
from dataclasses import dataclass
from typing import List, Optional

@dataclass
class Pokemon:
    """
    Classe représentant un Pokémon avec toutes ses caractéristiques.

    Cette classe encapsule les données d'un Pokémon et peut contenir
    des méthodes métier spécifiques aux Pokémons.
    """
    name: str
    types: List[str]
    total: int
    hp: int
    attack: int
    defense: int
    attack_special: int
    defense_special: int
    speed: int
    evolution_id: Optional[int] = None
    id: Optional[int] = None

    def peut_evoluer(self) -> bool:
        """Détermine si le Pokémon peut évoluer."""
        return self.evolution_id is not None

    def est_puissant(self, seuil: int = 500) -> bool:
        """Détermine si le Pokémon est considéré comme puissant."""
        return self.total >= seuil

    def obtenir_type_principal(self) -> str:
        """Retourne le type principal (premier type) du Pokémon."""
        return self.types[0] if self.types else "Inconnu"

# models/criteres_recherche.py
from dataclasses import dataclass
from typing import Optional

@dataclass
class CriteresRecherche:
    """
    Classe encapsulant les critères de recherche pour les Pokémons.
    Permet de passer un objet structuré au lieu de multiples paramètres.
    """
    types: Optional[str] = None
    evolution: Optional[str] = None
    total_minimum: Optional[int] = None
    total_maximum: Optional[int] = None
    critere_tri: Optional[str] = None
    ordre_tri: Optional[str] = None

    def a_des_filtres(self) -> bool:
        """Vérifie si des critères de filtrage sont définis."""
        return any([
            self.types,
            self.evolution,
            self.total_minimum,
            self.total_maximum
        ])

    def a_un_tri(self) -> bool:
        """Vérifie si un tri est demandé."""
        return self.critere_tri is not None
```

## 3. Repositories (Accès aux données)

Les repositories gèrent l'accès aux données en implémentant les interfaces.

```python
# repositories/pokemon_json_repository.py
import json
from typing import List, Optional
from interfaces.pokemon_repository_interface import PokemonRepositoryInterface

class PokemonJsonRepository(PokemonRepositoryInterface):
    """
    Implémentation du repository pour les données JSON.
    Gère l'accès aux données stockées dans un fichier JSON.
    """

    def __init__(self, fichier_json: str):
        """
        Initialise le repository avec le chemin du fichier JSON.

        Args:
            fichier_json (str): Chemin vers le fichier JSON contenant les Pokémons
        """
        self.fichier_json = fichier_json
        self._donnees_pokemon = self._charger_donnees()

    def _charger_donnees(self) -> dict:
        """Charge les données depuis le fichier JSON."""
        with open(self.fichier_json, "r") as fichier:
            pokemon_list = json.load(fichier)
        return {k+1: v for k, v in enumerate(pokemon_list)}

    def obtenir_tous_pokemons(self) -> List[dict]:
        """Récupère tous les Pokémons sous forme de liste."""
        return list(self._donnees_pokemon.values())

    def obtenir_pokemon_par_id(self, pokemon_id: int) -> Optional[dict]:
        """Récupère un Pokémon par son ID."""
        return self._donnees_pokemon.get(pokemon_id)

    def sauvegarder_pokemon(self, pokemon: dict) -> dict:
        """
        Sauvegarde un nouveau Pokémon avec génération automatique d'ID.

        Args:
            pokemon (dict): Données du Pokémon à sauvegarder

        Returns:
            dict: Pokémon sauvegardé avec son ID généré
        """
        # Génère le nouvel ID
        nouvel_id = max(self._donnees_pokemon.keys()) + 1 if self._donnees_pokemon else 1
        pokemon['id'] = nouvel_id

        # Sauvegarde en mémoire
        self._donnees_pokemon[nouvel_id] = pokemon

        return pokemon

# repositories/pokemon_database_repository.py
# Exemple d'implémentation pour une base de données
from typing import List, Optional
from interfaces.pokemon_repository_interface import PokemonRepositoryInterface

class PokemonDatabaseRepository(PokemonRepositoryInterface):
    """
    Implémentation du repository pour une base de données.
    Montre comment on peut changer de source de données sans impact sur le reste.
    """

    def __init__(self, connexion_db):
        self.db = connexion_db

    def obtenir_tous_pokemons(self) -> List[dict]:
        # Logique de requête SQL
        pass

    def obtenir_pokemon_par_id(self, pokemon_id: int) -> Optional[dict]:
        # Logique de requête SQL avec WHERE
        pass

    def sauvegarder_pokemon(self, pokemon: dict) -> dict:
        # Logique d'insertion SQL
        pass
```

## 4. Services (Logique métier)

Les services contiennent la logique métier et orchestrent les opérations.

```python
# services/pokemon_service.py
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
    Service principal gérant la logique métier des Pokémons.
    Orchestre les différents services spécialisés.
    """

    def __init__(self, pokemon_repository: PokemonRepositoryInterface):
        """
        Injection de dépendance du repository.

        Args:
            pokemon_repository: Repository pour l'accès aux données
        """
        self.pokemon_repository = pokemon_repository
        self.filtrage_service = FiltrageService()
        self.tri_service = TriService()
        self.conversion_service = ConversionService()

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
        Recherche des Pokémons selon les critères spécifiés.

        Cette méthode orchestre l'ensemble du processus de recherche
        en déléguant chaque étape à des services spécialisés.
        """
        # Création de l'objet critères
        criteres = CriteresRecherche(
            types=types,
            evolution=evolution,
            total_minimum=total_min,
            total_maximum=total_max,
            critere_tri=tri,
            ordre_tri=ordre
        )

        # Récupération des données
        tous_pokemons = self.pokemon_repository.obtenir_tous_pokemons()

        # Application des filtres
        pokemons_filtres = self.filtrage_service.appliquer_filtres(tous_pokemons, criteres)

        # Application du tri
        pokemons_tries = self.tri_service.trier_si_demande(pokemons_filtres, criteres)

        # Conversion en objets métier
        return self.conversion_service.convertir_en_objets_pokemon(pokemons_tries)

    def creer_pokemon(self, donnees_pokemon: dict) -> Pokemon:
        """
        Crée un nouveau Pokémon en déléguant au repository.

        Args:
            donnees_pokemon (dict): Données du Pokémon à créer

        Returns:
            Pokemon: Objet Pokémon créé avec son ID généré
        """
        # Sauvegarde via le repository
        pokemon_sauvegarde = self.pokemon_repository.sauvegarder_pokemon(donnees_pokemon)

        # Conversion en objet métier
        return self.conversion_service.convertir_dict_en_pokemon(pokemon_sauvegarde)

# services/filtrage_service.py
from typing import List
from models.criteres_recherche import CriteresRecherche

class FiltrageService:
    """
    Service spécialisé dans le filtrage des Pokémons.
    Encapsule toute la logique de filtrage.
    """

    def appliquer_filtres(self, pokemons: List[dict], criteres: CriteresRecherche) -> List[dict]:
        """
        Applique tous les filtres de recherche sur la liste de Pokémons.

        Args:
            pokemons (List[dict]): Liste des Pokémons à filtrer
            criteres (CriteresRecherche): Critères de filtrage

        Returns:
            List[dict]: Liste filtrée
        """
        resultats = pokemons.copy()

        if criteres.types:
            resultats = self._filtrer_par_types(resultats, criteres.types)

        if criteres.evolution:
            resultats = self._filtrer_par_evolution(resultats, criteres.evolution)

        if criteres.total_minimum:
            resultats = self._filtrer_par_total_minimum(resultats, criteres.total_minimum)

        if criteres.total_maximum:
            resultats = self._filtrer_par_total_maximum(resultats, criteres.total_maximum)

        return resultats

    def _filtrer_par_types(self, pokemons: List[dict], types_recherches: str) -> List[dict]:
        """Filtre les Pokémons par leurs types."""
        ensemble_types = set(types_recherches.split(","))
        return [p for p in pokemons if ensemble_types.issubset(p["types"])]

    def _filtrer_par_evolution(self, pokemons: List[dict], evolution: str) -> List[dict]:
        """Filtre les Pokémons selon leur capacité d'évolution."""
        if evolution == "true":
            return [p for p in pokemons if "evolution_id" in p]
        elif evolution == "false":
            return [p for p in pokemons if "evolution_id" not in p]
        return pokemons

    def _filtrer_par_total_minimum(self, pokemons: List[dict], minimum: int) -> List[dict]:
        """Filtre les Pokémons par total minimum."""
        return [p for p in pokemons if p["total"] > minimum]

    def _filtrer_par_total_maximum(self, pokemons: List[dict], maximum: int) -> List[dict]:
        """Filtre les Pokémons par total maximum."""
        return [p for p in pokemons if p["total"] < maximum]

# services/tri_service.py
from typing import List
from models.criteres_recherche import CriteresRecherche

class TriService:
    """
    Service spécialisé dans le tri des Pokémons.
    Encapsule toute la logique de tri.
    """

    def trier_si_demande(self, pokemons: List[dict], criteres: CriteresRecherche) -> List[dict]:
        """
        Trie la liste de Pokémons si un tri est demandé.

        Args:
            pokemons (List[dict]): Liste des Pokémons à trier
            criteres (CriteresRecherche): Critères de tri

        Returns:
            List[dict]: Liste triée ou non modifiée
        """
        if not criteres.a_un_tri():
            return pokemons

        if criteres.critere_tri not in ["id", "name", "total"]:
            return pokemons

        ordre_decroissant = criteres.ordre_tri == "desc"

        return sorted(
            pokemons,
            key=lambda p: p[criteres.critere_tri],
            reverse=ordre_decroissant
        )

# services/conversion_service.py
from typing import List
from models.pokemon import Pokemon

class ConversionService:
    """
    Service spécialisé dans la conversion de données.
    Encapsule toute la logique de conversion.
    """

    def convertir_en_objets_pokemon(self, donnees_pokemon: List[dict]) -> List[Pokemon]:
        """
        Convertit une liste de dictionnaires en objets Pokemon.

        Args:
            donnees_pokemon (List[dict]): Données des Pokémons

        Returns:
            List[Pokemon]: Liste d'objets Pokemon
        """
        return [self.convertir_dict_en_pokemon(data) for data in donnees_pokemon]

    def convertir_dict_en_pokemon(self, donnees: dict) -> Pokemon:
        """
        Convertit un dictionnaire en objet Pokemon.

        Args:
            donnees (dict): Données d'un Pokémon

        Returns:
            Pokemon: Objet Pokemon
        """
        return Pokemon(**donnees)
```

## 5. Controllers (Points d'entrée API)

Les controllers gèrent les requêtes HTTP et délèguent aux services.

```python
# controllers/pokemon_controller.py
from typing import List, Optional, Union
from fastapi import APIRouter, HTTPException, Depends
from models.pokemon import Pokemon
from services.pokemon_service import PokemonService
from dependencies import get_pokemon_service

router = APIRouter(prefix="/pokemons", tags=["Pokémons"])

class PokemonController:
    """
    Contrôleur gérant les endpoints liés aux Pokémons.
    Fait le lien entre les requêtes HTTP et les services métier.
    """

    @router.get("/search/")
    def rechercher_pokemons(
        types: Optional[str] = None,
        evo: Optional[str] = None,
        totalgt: Optional[int] = None,
        totallt: Optional[int] = None,
        sortby: Optional[str] = None,
        order: Optional[str] = None,
        pokemon_service: PokemonService = Depends(get_pokemon_service)
    ) -> List[Pokemon]:
        """
        Endpoint de recherche de Pokémons.

        Ce contrôleur se contente de recevoir les paramètres HTTP
        et de les transmettre au service métier approprié.
        """
        try:
            return pokemon_service.rechercher_pokemons(
                types=types,
                evolution=evo,
                total_min=totalgt,
                total_max=totallt,
                tri=sortby,
                ordre=order
            )
        except Exception as e:
            raise HTTPException(
                status_code=404,
                detail="Aucun Pokémon ne répond aux critères de recherche"
            )

    @router.post("/")
    def creer_pokemon(
        donnees_pokemon: dict,
        pokemon_service: PokemonService = Depends(get_pokemon_service)
    ) -> Pokemon:
        """
        Endpoint de création d'un Pokémon.
        """
        try:
            return pokemon_service.creer_pokemon(donnees_pokemon)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
```

## 6. Dependency Injection

Gestion des dépendances pour découpler les composants.

```python
# dependencies.py
from interfaces.pokemon_repository_interface import PokemonRepositoryInterface
from repositories.pokemon_json_repository import PokemonJsonRepository
from services.pokemon_service import PokemonService

# Configuration des dépendances
def get_pokemon_repository() -> PokemonRepositoryInterface:
    """
    Factory pour créer le repository des Pokémons.
    Permet de changer facilement d'implémentation.
    """
    return PokemonJsonRepository("pokemons.json")

def get_pokemon_service() -> PokemonService:
    """
    Factory pour créer le service des Pokémons.
    Injecte automatiquement le repository.
    """
    repository = get_pokemon_repository()
    return PokemonService(repository)
```

## 7. Structure finale du projet

```
📁 pokemon_api/
├── 📁 interfaces/
│   ├── pokemon_repository_interface.py
│   └── pokemon_service_interface.py
├── 📁 models/
│   ├── pokemon.py
│   └── criteres_recherche.py
├── 📁 repositories/
│   ├── pokemon_json_repository.py
│   └── pokemon_database_repository.py
├── 📁 services/
│   ├── pokemon_service.py
│   ├── filtrage_service.py
│   ├── tri_service.py
│   └── conversion_service.py
├── 📁 controllers/
│   └── pokemon_controller.py
├── dependencies.py
├── main.py
└── pokemons.json
```

## 8. Avantages de cette architecture

### ✅ **Séparation des responsabilités**
- Chaque couche a un rôle bien défini
- Facilite la maintenance et les tests

### ✅ **Inversion de dépendances**
- Les services dépendent des interfaces, pas des implémentations
- Permet de changer facilement de source de données

### ✅ **Testabilité**
- Chaque composant peut être testé indépendamment
- Possibilité de mocker les dépendances

### ✅ **Extensibilité**
- Ajout facile de nouvelles fonctionnalités
- Respect du principe Open/Closed

### ✅ **Réutilisabilité**
- Les services peuvent être réutilisés dans d'autres contextes
- Code modulaire et découplé

## 9. Exemple d'utilisation

```python
# main.py
from fastapi import FastAPI
from controllers.pokemon_controller import router as pokemon_router

app = FastAPI(title="API Pokémon Clean Architecture")

# Enregistrement des routes
app.include_router(pokemon_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
```

Cette architecture respecte les principes SOLID et permet une maintenance facile, des tests efficaces et une évolutivité optimale du code.

## 10. Intégration avec PostgreSQL sur Azure

### Pourquoi utiliser PostgreSQL sur Azure ?

**PostgreSQL** est une base de données relationnelle robuste et **Azure** offre un service géré qui simplifie l'hébergement et la maintenance.

**Avantages :**
- **Gestion automatisée** : Azure s'occupe des sauvegardes, mises à jour, sécurité
- **Scalabilité** : Peut monter en charge selon les besoins
- **Haute disponibilité** : Redondance automatique
- **Sécurité** : Chiffrement et contrôles d'accès intégrés

### Configuration d'Azure Database for PostgreSQL

#### Étapes de création sur Azure :

1. **Créer la ressource PostgreSQL**
```bash
# Via Azure CLI
az postgres server create \
  --resource-group mon-groupe-ressources \
  --name mon-serveur-pokemon \
  --location "France Central" \
  --admin-user admin_pokemon \
  --admin-password MonMotDePasse123! \
  --sku-name B_Gen5_1 \
  --version 13
```

2. **Configurer le pare-feu**
```bash
# Autoriser les connexions depuis votre IP
az postgres server firewall-rule create \
  --resource-group mon-groupe-ressources \
  --server mon-serveur-pokemon \
  --name AllowMyIP \
  --start-ip-address VOTRE_IP \
  --end-ip-address VOTRE_IP
```

3. **Créer la base de données**
```bash
# Créer la base de données des Pokémons
az postgres db create \
  --resource-group mon-groupe-ressources \
  --server-name mon-serveur-pokemon \
  --name pokemon_db
```

### Adaptation du code pour PostgreSQL

#### 1. Installation des dépendances

```bash
# Ajouter dans requirements.txt
psycopg2-binary==2.9.7
sqlalchemy==2.0.23
alembic==1.12.1
```

#### 2. Configuration de la connexion

```python
# config/database.py
import os
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# Configuration de la base de données Azure PostgreSQL
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://admin_pokemon:MonMotDePasse123!@mon-serveur-pokemon.postgres.database.azure.com:5432/pokemon_db?sslmode=require"
)

# Création du moteur SQLAlchemy
engine = create_engine(DATABASE_URL, echo=True)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base pour les modèles
Base = declarative_base()

def get_database_session():
    """
    Générateur de session de base de données.
    Assure la fermeture automatique de la session.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
```

#### 3. Modèle SQLAlchemy pour Pokemon

```python
# models/pokemon_db_model.py
from sqlalchemy import Column, Integer, String, JSON
from config.database import Base

class PokemonDB(Base):
    """
    Modèle SQLAlchemy pour la table des Pokémons.
    Représente la structure de données en base.
    """
    __tablename__ = "pokemons"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False, index=True)
    types = Column(JSON, nullable=False)  # Stockage JSON pour la liste des types
    total = Column(Integer, nullable=False)
    hp = Column(Integer, nullable=False)
    attack = Column(Integer, nullable=False)
    defense = Column(Integer, nullable=False)
    attack_special = Column(Integer, nullable=False)
    defense_special = Column(Integer, nullable=False)
    speed = Column(Integer, nullable=False)
    evolution_id = Column(Integer, nullable=True)

    def to_dict(self) -> dict:
        """
        Convertit l'objet SQLAlchemy en dictionnaire.
        Facilite la conversion vers le modèle métier.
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
```

#### 4. Repository PostgreSQL

```python
# repositories/pokemon_postgresql_repository.py
from typing import List, Optional
from sqlalchemy.orm import Session
from interfaces.pokemon_repository_interface import PokemonRepositoryInterface
from models.pokemon_db_model import PokemonDB
from config.database import get_database_session

class PokemonPostgreSQLRepository(PokemonRepositoryInterface):
    """
    Implémentation du repository pour PostgreSQL sur Azure.
    Gère l'accès aux données via SQLAlchemy.
    """

    def __init__(self, db_session: Session):
        """
        Initialise le repository avec une session de base de données.

        Args:
            db_session (Session): Session SQLAlchemy pour les opérations DB
        """
        self.db = db_session

    def obtenir_tous_pokemons(self) -> List[dict]:
        """
        Récupère tous les Pokémons depuis PostgreSQL.

        Returns:
            List[dict]: Liste de tous les Pokémons sous forme de dictionnaires
        """
        pokemons_db = self.db.query(PokemonDB).all()
        return [pokemon.to_dict() for pokemon in pokemons_db]

    def obtenir_pokemon_par_id(self, pokemon_id: int) -> Optional[dict]:
        """
        Récupère un Pokémon par son ID depuis PostgreSQL.

        Args:
            pokemon_id (int): ID du Pokémon recherché

        Returns:
            Optional[dict]: Dictionnaire du Pokémon trouvé ou None
        """
        pokemon_db = self.db.query(PokemonDB).filter(PokemonDB.id == pokemon_id).first()
        return pokemon_db.to_dict() if pokemon_db else None

    def sauvegarder_pokemon(self, pokemon: dict) -> dict:
        """
        Sauvegarde un nouveau Pokémon dans PostgreSQL.

        Args:
            pokemon (dict): Données du Pokémon à sauvegarder

        Returns:
            dict: Pokémon sauvegardé avec son ID généré
        """
        # Création de l'objet SQLAlchemy
        pokemon_db = PokemonDB(
            name=pokemon["name"],
            types=pokemon["types"],
            total=pokemon["total"],
            hp=pokemon["hp"],
            attack=pokemon["attack"],
            defense=pokemon["defense"],
            attack_special=pokemon["attack_special"],
            defense_special=pokemon["defense_special"],
            speed=pokemon["speed"],
            evolution_id=pokemon.get("evolution_id")
        )

        # Sauvegarde en base
        self.db.add(pokemon_db)
        self.db.commit()
        self.db.refresh(pokemon_db)

        return pokemon_db.to_dict()

    def rechercher_par_types(self, types: List[str]) -> List[dict]:
        """
        Recherche des Pokémons par leurs types (méthode spécifique PostgreSQL).

        Args:
            types (List[str]): Liste des types recherchés

        Returns:
            List[dict]: Pokémons correspondant aux types
        """
        # Utilisation des capacités JSON de PostgreSQL
        pokemons_db = self.db.query(PokemonDB).filter(
            PokemonDB.types.contains(types)
        ).all()

        return [pokemon.to_dict() for pokemon in pokemons_db]

    def rechercher_par_total_range(self, total_min: int, total_max: int) -> List[dict]:
        """
        Recherche des Pokémons dans une fourchette de total (optimisé SQL).

        Args:
            total_min (int): Total minimum
            total_max (int): Total maximum

        Returns:
            List[dict]: Pokémons dans la fourchette
        """
        pokemons_db = self.db.query(PokemonDB).filter(
            PokemonDB.total.between(total_min, total_max)
        ).all()

        return [pokemon.to_dict() for pokemon in pokemons_db]
```

#### 5. Migration avec Alembic

```python
# alembic/versions/001_create_pokemon_table.py
"""Création de la table pokemons

Revision ID: 001
Revises:
Create Date: 2024-01-01 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers
revision = '001'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    """
    Crée la table pokemons avec tous les champs nécessaires.
    """
    op.create_table(
        'pokemons',
        sa.Column('id', sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('types', sa.JSON(), nullable=False),
        sa.Column('total', sa.Integer(), nullable=False),
        sa.Column('hp', sa.Integer(), nullable=False),
        sa.Column('attack', sa.Integer(), nullable=False),
        sa.Column('defense', sa.Integer(), nullable=False),
        sa.Column('attack_special', sa.Integer(), nullable=False),
        sa.Column('defense_special', sa.Integer(), nullable=False),
        sa.Column('speed', sa.Integer(), nullable=False),
        sa.Column('evolution_id', sa.Integer(), nullable=True),
    )

    # Création des index pour optimiser les recherches
    op.create_index('idx_pokemon_name', 'pokemons', ['name'])
    op.create_index('idx_pokemon_total', 'pokemons', ['total'])

def downgrade():
    """
    Supprime la table pokemons.
    """
    op.drop_table('pokemons')
```

#### 6. Mise à jour des dépendances

```python
# dependencies.py
from sqlalchemy.orm import Session
from interfaces.pokemon_repository_interface import PokemonRepositoryInterface
from repositories.pokemon_postgresql_repository import PokemonPostgreSQLRepository
from services.pokemon_service import PokemonService
from config.database import get_database_session

def get_pokemon_repository(db: Session = Depends(get_database_session)) -> PokemonRepositoryInterface:
    """
    Factory pour créer le repository PostgreSQL.
    Injecte automatiquement la session de base de données.

    Args:
        db (Session): Session de base de données injectée par FastAPI

    Returns:
        PokemonRepositoryInterface: Repository configuré pour PostgreSQL
    """
    return PokemonPostgreSQLRepository(db)

def get_pokemon_service(
    repository: PokemonRepositoryInterface = Depends(get_pokemon_repository)
) -> PokemonService:
    """
    Factory pour créer le service des Pokémons.
    Injecte automatiquement le repository PostgreSQL.

    Args:
        repository: Repository injecté par la dépendance

    Returns:
        PokemonService: Service configuré avec PostgreSQL
    """
    return PokemonService(repository)
```

#### 7. Script de migration des données

```python
# scripts/migrate_json_to_postgres.py
import json
from sqlalchemy.orm import sessionmaker
from config.database import engine
from models.pokemon_db_model import PokemonDB

def migrer_donnees_json_vers_postgres(fichier_json: str):
    """
    Migre les données depuis le fichier JSON vers PostgreSQL.

    Args:
        fichier_json (str): Chemin vers le fichier JSON source
    """
    # Création de la session
    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        # Lecture du fichier JSON
        with open(fichier_json, 'r') as f:
            pokemons_data = json.load(f)

        # Migration de chaque Pokémon
        for pokemon_data in pokemons_data:
            pokemon_db = PokemonDB(
                name=pokemon_data["name"],
                types=pokemon_data["types"],
                total=pokemon_data["total"],
                hp=pokemon_data["hp"],
                attack=pokemon_data["attack"],
                defense=pokemon_data["defense"],
                attack_special=pokemon_data["attack_special"],
                defense_special=pokemon_data["defense_special"],
                speed=pokemon_data["speed"],
                evolution_id=pokemon_data.get("evolution_id")
            )
            session.add(pokemon_db)

        # Validation de la transaction
        session.commit()
        print(f"✅ Migration réussie : {len(pokemons_data)} Pokémons migrés")

    except Exception as e:
        session.rollback()
        print(f"❌ Erreur lors de la migration : {e}")
    finally:
        session.close()

if __name__ == "__main__":
    migrer_donnees_json_vers_postgres("pokemons.json")
```

### Variables d'environnement pour la production

```bash
# .env
DATABASE_URL=postgresql://admin_pokemon:MonMotDePasse123!@mon-serveur-pokemon.postgres.database.azure.com:5432/pokemon_db?sslmode=require
ENVIRONMENT=production
DEBUG=false
```

### Avantages de cette migration

#### ✅ **Performance améliorée**
- **Requêtes SQL optimisées** au lieu de filtrage en mémoire
- **Index sur les colonnes** fréquemment recherchées (name, total)
- **Capacités JSON natives** de PostgreSQL pour les types

#### ✅ **Scalabilité**
- **Gestion de volumes importants** de données
- **Requêtes complexes** avec jointures et agrégations
- **Pagination efficace** pour les grandes listes

#### ✅ **Fiabilité**
- **Transactions ACID** garantissent la cohérence
- **Sauvegardes automatiques** via Azure
- **Haute disponibilité** avec réplication

#### ✅ **Flexibilité architecturale**
- **Même interface** (PokemonRepositoryInterface) conservée
- **Changement transparent** pour les services et contrôleurs
- **Possibilité de basculer** entre JSON et PostgreSQL selon l'environnement

Cette migration vers PostgreSQL sur Azure maintient parfaitement l'architecture Clean Code tout en apportant la robustesse d'une base de données relationnelle gérée.