from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.views.generic import ListView, DetailView
from django.http import JsonResponse
from films.models import Film, Genre, Acteur, Favori, Preference
from films.forms import RegisterForm, LoginForm, FilmForm, GenreForm, ActeurForm, PreferenceForm
from films.neo4j_utils import Neo4jConnection
import logging

logger = logging.getLogger(__name__)

# Vérifier si l'utilisateur est admin
def is_admin(user):
    return user.is_staff

# ============ AUTHENTIFICATION ============

def register_view(request):
    """Vue d'inscription"""
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Créer les préférences par défaut
            Preference.objects.create(utilisateur=user)
            # Créer l'utilisateur dans Neo4j
            try:
                Neo4jConnection.create_user(user.id, user.first_name, user.email)
                logger.info(f"✅ Utilisateur {user.username} créé dans Neo4j")
            except Exception as e:
                logger.error(f"❌ Erreur création utilisateur Neo4j: {e}")
            
            messages.success(request, "Inscription réussie ! Connectez-vous.")
            return redirect('films:login')
    else:
        form = RegisterForm()
    
    return render(request, 'films/register.html', {'form': form})


def login_view(request):
    """Vue de connexion"""
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f"Bienvenue {user.first_name} !")
                return redirect('films:index')
    else:
        form = LoginForm()
    
    return render(request, 'films/login.html', {'form': form})


def logout_view(request):
    """Vue de déconnexion"""
    logout(request)
    messages.success(request, "Déconnexion réussie !")
    return redirect('films:index')


# ============ FILMS ============

class FilmListView(ListView):
    """Liste de tous les films"""
    model = Film
    template_name = 'films/index.html'
    context_object_name = 'films'
    paginate_by = 12
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['genres'] = Genre.objects.all()
        context['total_films'] = Film.objects.count()
        return context
    
    def get_queryset(self):
        queryset = Film.objects.all()
        genre_id = self.request.GET.get('genre')
        if genre_id:
            queryset = queryset.filter(genres__id=genre_id)
        return queryset


class FilmDetailView(DetailView):
    """Détails d'un film"""
    model = Film
    template_name = 'films/film_detail.html'
    context_object_name = 'film'
    pk_url_kwarg = 'pk'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        film = self.get_object()
        context['genres'] = film.genres.all()
        context['acteurs'] = film.acteurs.all()
        
        if self.request.user.is_authenticated:
            context['is_favorite'] = Favori.objects.filter(
                utilisateur=self.request.user,
                film=film
            ).exists()
        
        return context


@login_required(login_url='films:login')
def add_favorite_view(request, film_id):
    """Ajouter un film aux favoris"""
    film = get_object_or_404(Film, id=film_id)
    
    favori, created = Favori.objects.get_or_create(
        utilisateur=request.user,
        film=film
    )
    
    if created:
        messages.success(request, f"'{film.titre}' ajouté aux favoris !")
    else:
        messages.info(request, f"'{film.titre}' était déjà dans vos favoris.")
    
    return redirect('films:film_detail', pk=film_id)


@login_required(login_url='films:login')
def remove_favorite_view(request, film_id):
    """Retirer un film des favoris"""
    film = get_object_or_404(Film, id=film_id)
    
    Favori.objects.filter(
        utilisateur=request.user,
        film=film
    ).delete()
    
    messages.success(request, f"'{film.titre}' retiré de vos favoris !")
    
    return redirect('films:film_detail', pk=film_id)


@login_required(login_url='films:login')
def favorites_view(request):
    """Liste des films favoris"""
    favoris = Favori.objects.filter(utilisateur=request.user).select_related('film')
    films = [favori.film for favori in favoris]
    
    return render(request, 'films/favorites.html', {
        'films': films,
        'total': len(films)
    })


# ============ RECOMMANDATIONS ============

@login_required(login_url='films:login')
def recommendations_view(request):
    """
    Vue des recommandations avec stratégie Cold Start
    
    Stratégie 1 (Prioritaire): Basée sur les favoris (comportement existant - INCHANGÉ)
    Stratégie 2 (Fallback): Basée sur les préférences de genres (Cold Start)
    """
    try:
        # Vérifier si l'utilisateur a des favoris
        has_favorites = Neo4jConnection.user_has_favorites(request.user.id)
        
        if has_favorites:
            # 🎬 Stratégie 1: Recommandations basées sur les favoris (EXISTANT - NON MODIFIÉ)
            recommendations = Neo4jConnection.get_recommendations(request.user.id, limit=10)
            strategy = "favorites"
            message = "Recommandations basées sur vos films favoris"
        else:
            # 🎯 Stratégie 2: Recommandations basées sur les préférences (Cold Start)
            recommendations = Neo4jConnection.get_recommendations_by_preferences(request.user.id, limit=10)
            strategy = "preferences"
            message = "Recommandations basées sur vos genres préférés"
        
        # Récupérer les objets Film depuis la BD Django
        film_ids = [rec['film_id'] for rec in recommendations]
        films = Film.objects.filter(id__in=film_ids)
        
        context = {
            'films': films,
            'total': len(films),
            'message': message,
            'strategy': strategy,
            'has_favorites': has_favorites
        }
    except Exception as e:
        logger.error(f"❌ Erreur recommandations: {e}")
        context = {
            'films': [],
            'total': 0,
            'message': f"Erreur lors du chargement des recommandations: {e}",
            'strategy': 'error',
            'has_favorites': False
        }
    
    return render(request, 'films/recommendations.html', context)


# ============ PROFIL UTILISATEUR ============

@login_required(login_url='films:login')
def profile_view(request):
    """Profil utilisateur"""
    user = request.user
    preference = Preference.objects.get_or_create(utilisateur=user)[0]
    nb_favoris = Favori.objects.filter(utilisateur=user).count()
    
    context = {
        'user': user,
        'preference': preference,
        'nb_favoris': nb_favoris
    }
    return render(request, 'films/profile.html', context)


@login_required(login_url='films:login')
def edit_profile_view(request):
    """Éditer le profil utilisateur"""
    user = request.user
    
    if request.method == 'POST':
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.save()
        
        # Mettre à jour dans Neo4j
        try:
            Neo4jConnection.create_user(user.id, user.first_name, user.email)
            logger.info(f"✅ Profil {user.username} mis à jour dans Neo4j")
        except Exception as e:
            logger.error(f"❌ Erreur mise à jour profil Neo4j: {e}")
        
        messages.success(request, "Profil mis à jour avec succès !")
        return redirect('films:profile')
    
    return render(request, 'films/edit_profile.html', {'user': user})


# ============ PRÉFÉRENCES ============

def sync_user_preferences_to_neo4j(user_id, preference):
    """
    Synchronise les préférences utilisateur avec Neo4j
    Crée les relations PREFERE entre Utilisateur et Genre
    """
    try:
        # Supprimer les anciennes préférences
        Neo4jConnection.clear_user_preferences(user_id)
        
        # Ajouter les nouvelles préférences
        for genre in preference.genres_preferes.all():
            Neo4jConnection.add_user_preference(user_id, genre.id)
        
        logger.info(f"✅ Préférences synchronisées pour user {user_id}")
    except Exception as e:
        logger.error(f"❌ Erreur sync préférences: {e}")


@login_required(login_url='films:login')
def preferences_view(request):
    """Gérer les préférences utilisateur"""
    preference, created = Preference.objects.get_or_create(utilisateur=request.user)
    
    if request.method == 'POST':
        form = PreferenceForm(request.POST, instance=preference)
        if form.is_valid():
            form.save()
            
            # 🔄 Synchroniser avec Neo4j (pour les recommandations Cold Start)
            sync_user_preferences_to_neo4j(request.user.id, preference)
            
            messages.success(request, "Préférences mises à jour !")
            return redirect('films:preferences')
    else:
        form = PreferenceForm(instance=preference)
    
    context = {
        'form': form,
        'preference': preference
    }
    return render(request, 'films/preferences.html', context)


# ============ ADMIN - GESTION DES GENRES ============

@login_required(login_url='films:login')
@user_passes_test(is_admin)
def admin_genres_view(request):
    """Liste des genres (admin)"""
    genres = Genre.objects.all()
    return render(request, 'films/admin_genres.html', {'genres': genres})


@login_required(login_url='films:login')
@user_passes_test(is_admin)
def create_genre_view(request):
    """Créer un genre (admin)"""
    if request.method == 'POST':
        form = GenreForm(request.POST)
        if form.is_valid():
            genre = form.save()
            messages.success(request, f"Genre '{genre.nom}' créé avec succès !")
            return redirect('films:admin_genres')
    else:
        form = GenreForm()
    
    return render(request, 'films/create_genre.html', {'form': form})


@login_required(login_url='films:login')
@user_passes_test(is_admin)
def edit_genre_view(request, genre_id):
    """Éditer un genre (admin)"""
    genre = get_object_or_404(Genre, id=genre_id)
    
    if request.method == 'POST':
        form = GenreForm(request.POST, instance=genre)
        if form.is_valid():
            form.save()
            messages.success(request, f"Genre '{genre.nom}' modifié avec succès !")
            return redirect('films:admin_genres')
    else:
        form = GenreForm(instance=genre)
    
    return render(request, 'films/edit_genre.html', {'form': form, 'genre': genre})


@login_required(login_url='films:login')
@user_passes_test(is_admin)
def delete_genre_view(request, genre_id):
    """Supprimer un genre (admin)"""
    genre = get_object_or_404(Genre, id=genre_id)
    
    if request.method == 'POST':
        nom = genre.nom
        genre.delete()
        messages.success(request, f"Genre '{nom}' supprimé !")
        return redirect('films:admin_genres')
    
    return render(request, 'films/delete_genre.html', {'genre': genre})


# ============ ADMIN - GESTION DES ACTEURS ============

@login_required(login_url='films:login')
@user_passes_test(is_admin)
def admin_acteurs_view(request):
    """Liste des acteurs (admin)"""
    acteurs = Acteur.objects.all()
    return render(request, 'films/admin_acteurs.html', {'acteurs': acteurs})


@login_required(login_url='films:login')
@user_passes_test(is_admin)
def create_acteur_view(request):
    """Créer un acteur (admin)"""
    if request.method == 'POST':
        form = ActeurForm(request.POST, request.FILES)
        if form.is_valid():
            acteur = form.save()
            messages.success(request, f"Acteur '{acteur.nom}' créé avec succès !")
            return redirect('films:admin_acteurs')
    else:
        form = ActeurForm()
    
    return render(request, 'films/create_acteur.html', {'form': form})


@login_required(login_url='films:login')
@user_passes_test(is_admin)
def edit_acteur_view(request, acteur_id):
    """Éditer un acteur (admin)"""
    acteur = get_object_or_404(Acteur, id=acteur_id)
    
    if request.method == 'POST':
        form = ActeurForm(request.POST, request.FILES, instance=acteur)
        if form.is_valid():
            form.save()
            messages.success(request, f"Acteur '{acteur.nom}' modifié avec succès !")
            return redirect('films:admin_acteurs')
    else:
        form = ActeurForm(instance=acteur)
    
    return render(request, 'films/edit_acteur.html', {'form': form, 'acteur': acteur})


@login_required(login_url='films:login')
@user_passes_test(is_admin)
def delete_acteur_view(request, acteur_id):
    """Supprimer un acteur (admin)"""
    acteur = get_object_or_404(Acteur, id=acteur_id)
    
    if request.method == 'POST':
        nom = acteur.nom
        acteur.delete()
        messages.success(request, f"Acteur '{nom}' supprimé !")
        return redirect('films:admin_acteurs')
    
    return render(request, 'films/delete_acteur.html', {'acteur': acteur})


# ============ ADMIN - GESTION DES FILMS ============

@login_required(login_url='films:login')
@user_passes_test(is_admin)
def admin_films_view(request):
    """Liste des films (admin)"""
    films = Film.objects.all()
    return render(request, 'films/admin_films.html', {'films': films})


@login_required(login_url='films:login')
@user_passes_test(is_admin)
def create_film_view(request):
    """Créer un film (admin)"""
    if request.method == 'POST':
        form = FilmForm(request.POST, request.FILES)
        if form.is_valid():
            film = form.save(commit=False)
            film.save()
            
            # 🔑 IMPORTANT : Ajouter les genres et acteurs
            form.save_m2m()
            
            # 🔑 IMPORTANT : Créer les relations Neo4j
            film.save_m2m()
            
            messages.success(request, f"Film '{film.titre}' créé avec succès !")
            return redirect('films:admin_films')
    else:
        form = FilmForm()
    
    return render(request, 'films/create_film.html', {'form': form})


@login_required(login_url='films:login')
@user_passes_test(is_admin)
def edit_film_view(request, film_id):
    """Éditer un film (admin)"""
    film = get_object_or_404(Film, id=film_id)
    
    if request.method == 'POST':
        form = FilmForm(request.POST, request.FILES, instance=film)
        if form.is_valid():
            film = form.save(commit=False)
            film.save()
            
            # 🔑 IMPORTANT : Mettre à jour les genres et acteurs
            form.save_m2m()
            
            # 🔑 IMPORTANT : Mettre à jour les relations Neo4j
            film.save_m2m()
            
            messages.success(request, f"Film '{film.titre}' modifié avec succès !")
            return redirect('films:admin_films')
    else:
        form = FilmForm(instance=film)
    
    return render(request, 'films/edit_film.html', {'form': form, 'film': film})


@login_required(login_url='films:login')
@user_passes_test(is_admin)
def delete_film_view(request, film_id):
    """Supprimer un film (admin)"""
    film = get_object_or_404(Film, id=film_id)
    
    if request.method == 'POST':
        titre = film.titre
        film.delete()
        messages.success(request, f"Film '{titre}' supprimé !")
        return redirect('films:admin_films')
    
    return render(request, 'films/delete_film.html', {'film': film})


# ============ API JSON ============

def api_films_json(request):
    """API : Liste des films en JSON"""
    films = Film.objects.values('id', 'titre', 'description', 'note_imdb')[:20]
    return JsonResponse({'films': list(films)})


@login_required(login_url='films:login')
def api_recommendations_json(request):
    """API : Recommandations en JSON"""
    try:
        recommendations = Neo4jConnection.get_recommendations(request.user.id, limit=10)
        return JsonResponse({'recommendations': recommendations})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)