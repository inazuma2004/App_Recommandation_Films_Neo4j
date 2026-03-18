from django.db import models
from django.contrib.auth.models import User
from films.neo4j_utils import Neo4jConnection
import logging

logger = logging.getLogger(__name__)


class Genre(models.Model):
    """Modèle Genre"""
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['nom']
        verbose_name_plural = "Genres"
    
    def __str__(self):
        return self.nom
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        try:
            Neo4jConnection.create_genre(self.id, self.nom)
            logger.info(f"✅ Genre {self.nom} synchronisé avec Neo4j")
        except Exception as e:
            logger.error(f"❌ Erreur sync genre: {e}")


class Acteur(models.Model):
    """Modèle Acteur"""
    nom = models.CharField(max_length=200)
    biographie = models.TextField(blank=True, null=True)
    date_naissance = models.DateField(blank=True, null=True)
    photo = models.ImageField(upload_to='acteurs/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['nom']
    
    def __str__(self):
        return self.nom
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        try:
            Neo4jConnection.create_acteur(self.id, self.nom)
            logger.info(f"✅ Acteur {self.nom} synchronisé avec Neo4j")
        except Exception as e:
            logger.error(f"❌ Erreur sync acteur: {e}")


class Film(models.Model):
    """Modèle Film"""
    titre = models.CharField(max_length=300)
    description = models.TextField()
    date_sortie = models.DateField()
    duree_minutes = models.IntegerField(default=120)
    affiche = models.ImageField(upload_to='affiches/', blank=True, null=True)
    lien_imdb = models.URLField(blank=True, null=True)
    note_imdb = models.FloatField(default=0)
    genres = models.ManyToManyField(Genre, related_name='films')
    acteurs = models.ManyToManyField(Acteur, related_name='films')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date_sortie']
    
    def __str__(self):
        return self.titre
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        try:
            Neo4jConnection.create_film(
                self.id,
                self.titre,
                self.description,
                str(self.date_sortie)
            )
            logger.info(f"✅ Film {self.titre} synchronisé avec Neo4j (nœud)")
        except Exception as e:
            logger.error(f"❌ Erreur sync film: {e}")
    
    def save_m2m(self):
        """
        🔑 IMPORTANT : Synchronise les relations many-to-many avec Neo4j
        Cette méthode est appelée APRÈS que le formulaire a défini les genres/acteurs
        """
        # 1️⃣ SYNCHRONISER LES GENRES
        for genre in self.genres.all():
            try:
                Neo4jConnection.link_film_genre(self.id, genre.id)
                logger.info(f"✅ Relation créée: {self.titre} APPARTIENT_A {genre.nom}")
            except Exception as e:
                logger.error(f"❌ Erreur lien film-genre: {e}")
        
        # 2️⃣ SYNCHRONISER LES ACTEURS
        for acteur in self.acteurs.all():
            try:
                Neo4jConnection.link_film_acteur(self.id, acteur.id)
                logger.info(f"✅ Relation créée: {self.titre} A_JOUE {acteur.nom}")
            except Exception as e:
                logger.error(f"❌ Erreur lien film-acteur: {e}")


class Favori(models.Model):
    """Modèle pour stocker les favoris"""
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favoris')
    film = models.ForeignKey(Film, on_delete=models.CASCADE, related_name='favoris_users')
    date_ajout = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('utilisateur', 'film')
        ordering = ['-date_ajout']
    
    def __str__(self):
        return f"{self.utilisateur.username} aime {self.film.titre}"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        try:
            # 3️⃣ CRÉER LA RELATION UTILISATEUR → FILM (AIME)
            Neo4jConnection.add_favorite(self.utilisateur.id, self.film.id)
            logger.info(f"✅ Relation créée: {self.utilisateur.username} AIME {self.film.titre}")
        except Exception as e:
            logger.error(f"❌ Erreur ajout favori Neo4j: {e}")
    
    def delete(self, *args, **kwargs):
        try:
            Neo4jConnection.remove_favorite(self.utilisateur.id, self.film.id)
            logger.info(f"✅ Relation supprimée: {self.utilisateur.username} n'aime plus {self.film.titre}")
        except Exception as e:
            logger.error(f"❌ Erreur suppression favori Neo4j: {e}")
        super().delete(*args, **kwargs)


class Preference(models.Model):
    """Modèle pour les préférences utilisateur"""
    utilisateur = models.OneToOneField(User, on_delete=models.CASCADE, related_name='preference')
    genres_preferes = models.ManyToManyField(Genre, blank=True, related_name='utilisateurs')
    nb_recommendations = models.IntegerField(default=5)
    activer_notifications = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Préférences de {self.utilisateur.username}"
    
    class Meta:
        verbose_name_plural = "Préférences"