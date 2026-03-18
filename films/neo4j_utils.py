"""
Utilitaires pour la connexion et les opérations Neo4j
"""
from neo4j import GraphDatabase
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

class Neo4jConnection:
    """Classe pour gérer la connexion Neo4j"""
    
    _driver = None
    
    @classmethod
    def get_driver(cls):
        """Retourne le driver Neo4j ou crée une connexion"""
        if cls._driver is None:
            try:
                cls._driver = GraphDatabase.driver(
                    settings.NEO4J_URI,
                    auth=(settings.NEO4J_USERNAME, settings.NEO4J_PASSWORD),
                    encrypted=False
                )
                logger.info("✅ Connexion Neo4j établie")
            except Exception as e:
                logger.error(f"❌ Erreur de connexion Neo4j: {e}")
                raise
        return cls._driver
    
    @classmethod
    def close(cls):
        """Ferme la connexion Neo4j"""
        if cls._driver is not None:
            cls._driver.close()
            cls._driver = None
            logger.info("Connexion Neo4j fermée")
    
    @classmethod
    def execute_query(cls, query, parameters=None):
        """Exécute une requête Cypher"""
        if parameters is None:
            parameters = {}
        
        driver = cls.get_driver()
        with driver.session() as session:
            result = session.run(query, parameters)
            return [record for record in result]
    
    @classmethod
    def create_user(cls, user_id, nom, email):
        """Crée un nœud Utilisateur dans Neo4j"""
        query = """
        MERGE (u:Utilisateur {id: $user_id})
        SET u.nom = $nom, u.email = $email
        RETURN u
        """
        params = {
            'user_id': user_id,
            'nom': nom,
            'email': email
        }
        return cls.execute_query(query, params)
    
    @classmethod
    def create_film(cls, film_id, titre, description, date_sortie):
        """Crée un nœud Film dans Neo4j"""
        query = """
        MERGE (f:Film {id: $film_id})
        SET f.titre = $titre, 
            f.description = $description, 
            f.dateSortie = $date_sortie
        RETURN f
        """
        params = {
            'film_id': film_id,
            'titre': titre,
            'description': description,
            'date_sortie': date_sortie
        }
        return cls.execute_query(query, params)
    
    @classmethod
    def create_genre(cls, genre_id, nom):
        """Crée un nœud Genre dans Neo4j"""
        query = """
        MERGE (g:Genre {id: $genre_id})
        SET g.nom = $nom
        RETURN g
        """
        params = {'genre_id': genre_id, 'nom': nom}
        return cls.execute_query(query, params)
    
    @classmethod
    def create_acteur(cls, acteur_id, nom):
        """Crée un nœud Acteur dans Neo4j"""
        query = """
        MERGE (a:Acteur {id: $acteur_id})
        SET a.nom = $nom
        RETURN a
        """
        params = {'acteur_id': acteur_id, 'nom': nom}
        return cls.execute_query(query, params)
    
    @classmethod
    def add_favorite(cls, user_id, film_id):
        """Crée une relation AIME entre Utilisateur et Film"""
        query = """
        MATCH (u:Utilisateur {id: $user_id})
        MATCH (f:Film {id: $film_id})
        MERGE (u)-[:AIME]->(f)
        RETURN u, f
        """
        params = {'user_id': user_id, 'film_id': film_id}
        return cls.execute_query(query, params)
    
    @classmethod
    def remove_favorite(cls, user_id, film_id):
        """Supprime la relation AIME"""
        query = """
        MATCH (u:Utilisateur {id: $user_id})-[r:AIME]->(f:Film {id: $film_id})
        DELETE r
        RETURN u, f
        """
        params = {'user_id': user_id, 'film_id': film_id}
        return cls.execute_query(query, params)
    
    @classmethod
    def link_film_genre(cls, film_id, genre_id):
        """Crée une relation APPARTIENT_A entre Film et Genre"""
        query = """
        MATCH (f:Film {id: $film_id})
        MATCH (g:Genre {id: $genre_id})
        MERGE (f)-[:APPARTIENT_A]->(g)
        RETURN f, g
        """
        params = {'film_id': film_id, 'genre_id': genre_id}
        return cls.execute_query(query, params)
    
    @classmethod
    def link_film_acteur(cls, film_id, acteur_id):
        """Crée une relation A_JOUE entre Film et Acteur"""
        query = """
        MATCH (f:Film {id: $film_id})
        MATCH (a:Acteur {id: $acteur_id})
        MERGE (f)-[:A_JOUE]->(a)
        RETURN f, a
        """
        params = {'film_id': film_id, 'acteur_id': acteur_id}
        return cls.execute_query(query, params)
    
    @classmethod
    def get_user_favorites(cls, user_id):
        """Récupère les films favoris d'un utilisateur"""
        query = """
        MATCH (u:Utilisateur {id: $user_id})-[:AIME]->(f:Film)
        RETURN f.id as film_id, f.titre as titre, f.description as description
        """
        params = {'user_id': user_id}
        return cls.execute_query(query, params)
    
    @classmethod
    def get_recommendations(cls, user_id, limit=5):
        """Récupère les recommandations basées sur les films aimés"""
        query = """
        MATCH (u:Utilisateur {id: $user_id})-[:AIME]->(f:Film)-[:APPARTIENT_A]->(g:Genre)
        MATCH (g)<-[:APPARTIENT_A]-(recommended:Film)
        WHERE NOT (u)-[:AIME]->(recommended)
        RETURN DISTINCT recommended.id as film_id, 
                        recommended.titre as titre, 
                        recommended.description as description
        LIMIT $limit
        """
        params = {'user_id': user_id, 'limit': limit}
        return cls.execute_query(query, params)
    
    @classmethod
    def get_film_details(cls, film_id):
        """Récupère tous les détails d'un film"""
        query = """
        MATCH (f:Film {id: $film_id})
        OPTIONAL MATCH (f)-[:APPARTIENT_A]->(g:Genre)
        OPTIONAL MATCH (f)-[:A_JOUE]->(a:Acteur)
        RETURN f.id as film_id, 
               f.titre as titre, 
               f.description as description,
               f.dateSortie as date_sortie,
               COLLECT(DISTINCT g.nom) as genres,
               COLLECT(DISTINCT a.nom) as acteurs
        """
        params = {'film_id': film_id}
        result = cls.execute_query(query, params)
        return result[0] if result else None
    
    # ============ PRÉFÉRENCES UTILISATEUR (Cold Start) ============
    
    @classmethod
    def add_user_preference(cls, user_id, genre_id):
        """Crée une relation PREFERE entre Utilisateur et Genre"""
        query = """
        MATCH (u:Utilisateur {id: $user_id})
        MATCH (g:Genre {id: $genre_id})
        MERGE (u)-[:PREFERE]->(g)
        RETURN u, g
        """
        params = {'user_id': user_id, 'genre_id': genre_id}
        return cls.execute_query(query, params)
    
    @classmethod
    def remove_user_preference(cls, user_id, genre_id):
        """Supprime une relation PREFERE"""
        query = """
        MATCH (u:Utilisateur {id: $user_id})-[r:PREFERE]->(g:Genre {id: $genre_id})
        DELETE r
        RETURN u, g
        """
        params = {'user_id': user_id, 'genre_id': genre_id}
        return cls.execute_query(query, params)
    
    @classmethod
    def clear_user_preferences(cls, user_id):
        """Supprime toutes les préférences d'un utilisateur"""
        query = """
        MATCH (u:Utilisateur {id: $user_id})-[r:PREFERE]->(:Genre)
        DELETE r
        """
        params = {'user_id': user_id}
        return cls.execute_query(query, params)
    
    @classmethod
    def user_has_favorites(cls, user_id):
        """Vérifie si l'utilisateur a des favoris"""
        query = """
        MATCH (u:Utilisateur {id: $user_id})-[:AIME]->(:Film)
        RETURN count(*) > 0 as has_favorites
        """
        params = {'user_id': user_id}
        result = cls.execute_query(query, params)
        return result[0]['has_favorites'] if result else False
    
    @classmethod
    def get_recommendations_by_preferences(cls, user_id, limit=5):
        """
        Recommandations basées sur les genres préférés (Cold Start)
        Utilisé uniquement quand l'utilisateur n'a pas encore de favoris
        """
        query = """
        MATCH (u:Utilisateur {id: $user_id})-[:PREFERE]->(g:Genre)<-[:APPARTIENT_A]-(f:Film)
        WHERE NOT (u)-[:AIME]->(f)
        RETURN DISTINCT f.id as film_id, 
                        f.titre as titre, 
                        f.description as description,
                        count(g) as score
        ORDER BY score DESC
        LIMIT $limit
        """
        params = {'user_id': user_id, 'limit': limit}
        return cls.execute_query(query, params)