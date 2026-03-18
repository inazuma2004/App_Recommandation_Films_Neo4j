from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from films.models import Film, Genre, Acteur, Favori, Preference
from django.utils.html import format_html


# ============ GESTION UTILISATEURS ============

class UserAdminCustom(BaseUserAdmin):
    """Admin personnalisé pour les utilisateurs"""
    list_display = ('id', 'username', 'email', 'first_name', 'last_name', 'is_staff', 'date_joined', 'actions_user')
    search_fields = ('username', 'email', 'first_name')
    list_filter = ('is_staff', 'is_superuser', 'date_joined')
    fieldsets = (
        ('Informations', {
            'fields': ('username', 'email', 'first_name', 'last_name', 'password')
        }),
        ('Permissions', {
            'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions'),
            'classes': ('collapse',)
        }),
        ('Dates', {
            'fields': ('last_login', 'date_joined'),
            'classes': ('collapse',)
        }),
    )
    readonly_fields = ('date_joined', 'last_login')
    
    def actions_user(self, obj):
        """Affiche des boutons d'action"""
        return format_html(
            '<a class="button" href="/admin/auth/user/{}/change/">Éditer</a>&nbsp;',
            obj.id
        )
    actions_user.short_description = 'Actions'


# Désenregistrer l'admin par défaut et enregistrer le nôtre
admin.site.unregister(User)
admin.site.register(User, UserAdminCustom)


# ============ GESTION GENRES ============

@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ('id', 'nom', 'films_count', 'created_at')
    search_fields = ('nom',)
    list_filter = ('created_at',)
    readonly_fields = ('created_at',)
    
    def films_count(self, obj):
        """Nombre de films associés"""
        count = obj.films.count()
        return format_html(
            '<span class="badge bg-info">{}</span>',
            count
        )
    films_count.short_description = 'Films'


# ============ GESTION ACTEURS ============

@admin.register(Acteur)
class ActeurAdmin(admin.ModelAdmin):
    list_display = ('id', 'nom', 'date_naissance', 'films_count', 'photo_preview', 'created_at')
    search_fields = ('nom',)
    list_filter = ('date_naissance', 'created_at')
    readonly_fields = ('created_at', 'photo_preview_large')
    fieldsets = (
        ('Informations personnelles', {
            'fields': ('nom', 'date_naissance', 'photo', 'photo_preview_large')
        }),
        ('Biographie', {
            'fields': ('biographie',)
        }),
        ('Dates', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    def photo_preview(self, obj):
        """Affiche une petite miniature de la photo"""
        if obj.photo:
            return format_html(
                '<img src="{}" width="40" height="60" style="border-radius: 4px; object-fit: cover;">',
                obj.photo.url
            )
        return '-'
    photo_preview.short_description = 'Photo'
    
    def photo_preview_large(self, obj):
        """Affiche une grande prévisualisation de la photo"""
        if obj.photo:
            return format_html(
                '<img src="{}" width="150" height="200" style="border-radius: 8px; object-fit: cover;">',
                obj.photo.url
            )
        return 'Aucune photo'
    photo_preview_large.short_description = 'Aperçu de la photo'
    
    def films_count(self, obj):
        """Nombre de films"""
        count = obj.films.count()
        return format_html(
            '<span class="badge bg-secondary">{}</span>',
            count
        )
    films_count.short_description = 'Films'


# ============ GESTION FILMS ============

@admin.register(Film)
class FilmAdmin(admin.ModelAdmin):
    list_display = ('id', 'titre', 'date_sortie', 'note_imdb', 'duree_minutes', 'genres_list', 'acteurs_count', 'affiche_preview', 'created_at')
    search_fields = ('titre', 'description')
    list_filter = ('date_sortie', 'note_imdb', 'genres', 'created_at')
    filter_horizontal = ('genres', 'acteurs')
    readonly_fields = ('created_at', 'updated_at', 'affiche_preview_large')
    
    fieldsets = (
        ('Informations principales', {
            'fields': ('titre', 'description', 'date_sortie', 'duree_minutes')
        }),
        ('Contenu multimédia', {
            'fields': ('affiche', 'affiche_preview_large', 'lien_imdb')
        }),
        ('Évaluation', {
            'fields': ('note_imdb',)
        }),
        ('Relations', {
            'fields': ('genres', 'acteurs')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def affiche_preview(self, obj):
        """Affiche une miniature de l'affiche"""
        if obj.affiche:
            return format_html(
                '<img src="{}" width="50" height="75" style="border-radius: 4px; object-fit: cover;">',
                obj.affiche.url
            )
        return '-'
    affiche_preview.short_description = 'Affiche'
    
    def affiche_preview_large(self, obj):
        """Affiche une grande prévisualisation de l'affiche"""
        if obj.affiche:
            return format_html(
                '<img src="{}" width="150" height="225" style="border-radius: 8px; object-fit: cover;">',
                obj.affiche.url
            )
        return 'Aucune affiche'
    affiche_preview_large.short_description = 'Aperçu de l\'affiche'
    
    def genres_list(self, obj):
        """Affiche les genres"""
        genres = obj.genres.all()
        if genres:
            return format_html(
                ' '.join([f'<span class="badge bg-info">{g.nom}</span>' for g in genres])
            )
        return '-'
    genres_list.short_description = 'Genres'
    
    def acteurs_count(self, obj):
        """Nombre d'acteurs"""
        count = obj.acteurs.count()
        return format_html(
            '<span class="badge bg-secondary">{}</span>',
            count
        )
    acteurs_count.short_description = 'Acteurs'


# ============ GESTION FAVORIS ============

@admin.register(Favori)
class FavoriAdmin(admin.ModelAdmin):
    list_display = ('id', 'utilisateur', 'film', 'date_ajout', 'actions_favori')
    search_fields = ('utilisateur__username', 'film__titre')
    list_filter = ('date_ajout', 'utilisateur')
    readonly_fields = ('date_ajout',)
    
    def actions_favori(self, obj):
        """Actions sur les favoris"""
        return format_html(
            '<a class="button" href="/admin/films/favori/{}/delete/">Supprimer</a>',
            obj.id
        )
    actions_favori.short_description = 'Actions'


# ============ GESTION PRÉFÉRENCES ============

@admin.register(Preference)
class PreferenceAdmin(admin.ModelAdmin):
    list_display = ('id', 'utilisateur', 'nb_recommendations', 'activer_notifications', 'created_at')
    search_fields = ('utilisateur__username',)
    list_filter = ('activer_notifications', 'created_at')
    filter_horizontal = ('genres_preferes',)
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('utilisateur',)
        }),
        ('Préférences', {
            'fields': ('genres_preferes', 'nb_recommendations', 'activer_notifications')
        }),
        ('Dates', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


# Personnaliser le site admin
admin.site.site_header = "🎬 CineMatch Admin"
admin.site.site_title = "CineMatch"
admin.site.index_title = "Bienvenue à l'administration CineMatch"