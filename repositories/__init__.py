# Fichier __init__.py pour le package repositories
# Ce package contient toutes les classes qui gèrent l'accès aux données

"""
Package contenant tous les repositories (accès aux données) de l'application.

Un repository s'occupe de :
- Récupérer les données depuis une source (fichier, base de données, API...)
- Sauvegarder les données
- Faire la conversion entre les formats de stockage et les objets métier

Analogie : Un repository est comme un entrepôt.
Il sait où sont stockées les marchandises et comment les récupérer.

Types de repositories possibles :
- PokemonJsonRepository : données stockées dans un fichier JSON
- PokemonPostgreSQLRepository : données stockées dans PostgreSQL
- PokemonRedisRepository : données en cache Redis
- PokemonAPIRepository : données depuis une API externe

Tous respectent la même interface (PokemonRepositoryInterface).
"""