from django.urls import path
from films import views

app_name = 'films'

urlpatterns = [
    # Authentification
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Films
    path('', views.FilmListView.as_view(), name='index'),
    path('film/<int:pk>/', views.FilmDetailView.as_view(), name='film_detail'),
    
    # Favoris
    path('favoris/', views.favorites_view, name='favorites'),
    path('favoris/ajouter/<int:film_id>/', views.add_favorite_view, name='add_favorite'),
    path('favoris/retirer/<int:film_id>/', views.remove_favorite_view, name='remove_favorite'),
    
    # Recommandations
    path('recommandations/', views.recommendations_view, name='recommendations'),
    
    # Profil et Préférences
    path('profil/', views.profile_view, name='profile'),
    path('profil/editer/', views.edit_profile_view, name='edit_profile'),
    path('preferences/', views.preferences_view, name='preferences'),
    
    # GESTION (Dashboard Admin) - Genres
    path('gestion/genres/', views.admin_genres_view, name='admin_genres'),
    path('gestion/genres/creer/', views.create_genre_view, name='create_genre'),
    path('gestion/genres/editer/<int:genre_id>/', views.edit_genre_view, name='edit_genre'),
    path('gestion/genres/supprimer/<int:genre_id>/', views.delete_genre_view, name='delete_genre'),
    
    # GESTION (Dashboard Admin) - Acteurs
    path('gestion/acteurs/', views.admin_acteurs_view, name='admin_acteurs'),
    path('gestion/acteurs/creer/', views.create_acteur_view, name='create_acteur'),
    path('gestion/acteurs/editer/<int:acteur_id>/', views.edit_acteur_view, name='edit_acteur'),
    path('gestion/acteurs/supprimer/<int:acteur_id>/', views.delete_acteur_view, name='delete_acteur'),
    
    # GESTION (Dashboard Admin) - Films
    path('gestion/films/', views.admin_films_view, name='admin_films'),
    path('gestion/films/creer/', views.create_film_view, name='create_film'),
    path('gestion/films/editer/<int:film_id>/', views.edit_film_view, name='edit_film'),
    path('gestion/films/supprimer/<int:film_id>/', views.delete_film_view, name='delete_film'),
    
    # API JSON
    path('api/films/', views.api_films_json, name='api_films'),
    path('api/recommendations/', views.api_recommendations_json, name='api_recommendations'),
]