#!/usr/bin/env python
"""
Script de synchronisation des relations Neo4j
Crée toutes les relations entre les nœuds
"""

import os
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from films.models import Film, Genre, Acteur, Favori, User, Preference
from films.neo4j_utils import Neo4jConnection

print("=" * 60)
print("🔄 SYNCHRONISATION DES RELATIONS NEO4J")
print("=" * 60)

# Compteurs
total_genre_links = 0
total_acteur_links = 0
total_favori_links = 0
total_preference_links = 0
errors = 0

# ============ 1️⃣ LIER LES FILMS AUX GENRES ============

print("\n1️⃣ Lien Films ↔ Genres (APPARTIENT_A)")
print("-" * 60)

films = Film.objects.all()
print(f"📊 Films trouvés : {films.count()}\n")

for film in films:
    genres = film.genres.all()
    if genres.count() > 0:
        print(f"📽️  {film.titre}")
        for genre in genres:
            try:
                Neo4jConnection.link_film_genre(film.id, genre.id)
                print(f"   ✅ → {genre.nom}")
                total_genre_links += 1
            except Exception as e:
                print(f"   ❌ ERREUR: {e}")
                errors += 1
    else:
        print(f"⚠️  {film.titre} (AUCUN GENRE)")

# ============ 2️⃣ LIER LES FILMS AUX ACTEURS ============

print("\n2️⃣ Lien Films ↔ Acteurs (A_JOUE)")
print("-" * 60)

print(f"📊 Films trouvés : {films.count()}\n")

for film in films:
    acteurs = film.acteurs.all()
    if acteurs.count() > 0:
        print(f"📽️  {film.titre}")
        for acteur in acteurs:
            try:
                Neo4jConnection.link_film_acteur(film.id, acteur.id)
                print(f"   ✅ → {acteur.nom}")
                total_acteur_links += 1
            except Exception as e:
                print(f"   ❌ ERREUR: {e}")
                errors += 1
    else:
        print(f"⚠️  {film.titre} (AUCUN ACTEUR)")

# ============ 3️⃣ LIER LES UTILISATEURS AUX FILMS (FAVORIS) ============

print("\n3️⃣ Lien Utilisateurs ↔ Films (AIME)")
print("-" * 60)

favoris = Favori.objects.all()
print(f"📊 Favoris trouvés : {favoris.count()}\n")

if favoris.count() == 0:
    print("⚠️  AUCUN FAVORI ! Ajoute des films aux favoris d'abord.")
else:
    for favori in favoris:
        try:
            Neo4jConnection.add_favorite(favori.utilisateur.id, favori.film.id)
            print(f"✅ {favori.utilisateur.username} aime {favori.film.titre}")
            total_favori_links += 1
        except Exception as e:
            print(f"❌ ERREUR: {e}")
            errors += 1

# ============ 4️⃣ LIER LES UTILISATEURS AUX GENRES (PRÉFÉRENCES) ============

print("\n4️⃣ Lien Utilisateurs ↔ Genres (PREFERE) - Cold Start")
print("-" * 60)

preferences = Preference.objects.all()
print(f"📊 Préférences trouvées : {preferences.count()}\n")

if preferences.count() == 0:
    print("⚠️  AUCUNE PRÉFÉRENCE ! Les utilisateurs peuvent définir leurs genres préférés.")
else:
    for pref in preferences:
        genres = pref.genres_preferes.all()
        if genres.count() > 0:
            print(f"👤 {pref.utilisateur.username}")
            for genre in genres:
                try:
                    Neo4jConnection.add_user_preference(pref.utilisateur.id, genre.id)
                    print(f"   ✅ → {genre.nom}")
                    total_preference_links += 1
                except Exception as e:
                    print(f"   ❌ ERREUR: {e}")
                    errors += 1
        else:
            print(f"⚠️  {pref.utilisateur.username} (AUCUNE PRÉFÉRENCE DE GENRE)")

# ============ 📊 RÉSUMÉ ============

print("\n" + "=" * 60)
print("📊 RÉSUMÉ DE LA SYNCHRONISATION")
print("=" * 60)
print(f"✅ Relations Film→Genre (APPARTIENT_A)     : {total_genre_links}")
print(f"✅ Relations Film→Acteur (A_JOUE)          : {total_acteur_links}")
print(f"✅ Relations User→Film (AIME)              : {total_favori_links}")
print(f"✅ Relations User→Genre (PREFERE)          : {total_preference_links}")
print(f"❌ Erreurs rencontrées                      : {errors}")
print("=" * 60)

# ============ 🔍 VÉRIFICATION ============

print("\n🔍 Vérification dans Neo4j...")
print("-" * 60)

try:
    # Compter les relations par type
    result = Neo4jConnection.execute_query(
        "MATCH (n)-[r]->(m) RETURN type(r) as relation, count(*) as count"
    )
    
    if len(result) == 0:
        print("⚠️  AUCUNE RELATION TROUVÉE DANS NEO4J!")
    else:
        print("Relations dans Neo4j :\n")
        for record in result:
            print(f"   {record['relation']}: {record['count']} relations")
    
    # Compter les nœuds
    nodes_result = Neo4jConnection.execute_query(
        "MATCH (n) RETURN labels(n) as type, count(*) as count"
    )
    
    print("\nNœuds dans Neo4j :\n")
    for record in nodes_result:
        print(f"   {record['type']}: {record['count']} nœuds")
        
except Exception as e:
    print(f"❌ ERREUR lors de la vérification: {e}")

print("\n✅ SYNCHRONISATION TERMINÉE!")
print("=" * 60)