# Fichier __init__.py pour le package services
# Ce package contient tous les services métier de l'application

"""
Package contenant tous les services métier de l'application.

Les services métier contiennent :
- La logique de l'application (règles de gestion)
- L'orchestration des différentes opérations
- Les traitements complexes
- La coordination entre repositories et autres services

Analogie : Les services sont comme les chefs cuisiniers.
Ils savent comment préparer chaque plat (logique métier),
coordonnent les différents ingrédients (repositories),
et appliquent les recettes (règles de gestion).

Types de services dans ce package :
- PokemonService : Service principal pour la gestion des Pokémons
- FiltrageService : Service spécialisé dans le filtrage
- TriService : Service spécialisé dans le tri
- ConversionService : Service spécialisé dans les conversions
- ValidationService : Service spécialisé dans la validation

Principe Clean Code appliqué :
Chaque service a UNE responsabilité claire et bien définie.
"""