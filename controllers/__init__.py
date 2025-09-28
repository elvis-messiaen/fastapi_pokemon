# Fichier __init__.py pour le package controllers
# Ce package contient tous les contrôleurs (points d'entrée API) de l'application

"""
Package contenant tous les contrôleurs de l'application.

Les contrôleurs sont responsables de :
- Recevoir les requêtes HTTP
- Valider les paramètres d'entrée
- Appeler les services métier appropriés
- Formater et retourner les réponses HTTP
- Gérer les codes de statut HTTP
- Gérer les erreurs et exceptions

Analogie : Les contrôleurs sont comme les serveurs dans un restaurant.
Ils prennent les commandes des clients (requêtes HTTP),
les transmettent en cuisine (services métier),
et rapportent les plats (réponses) aux clients.

Principe Clean Code :
Les contrôleurs ne contiennent PAS de logique métier.
Ils ne font que router les appels vers les bons services.
"""