from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from films.models import Film, Genre, Acteur, Preference


class RegisterForm(UserCreationForm):
    """Formulaire d'inscription"""
    nom = forms.CharField(max_length=150, label="Nom complet", required=True)
    email = forms.EmailField(label="Email", required=True)
    
    class Meta:
        model = User
        fields = ('nom', 'email', 'password1', 'password2')
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['nom'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Nom complet'})
        self.fields['email'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Email'})
        self.fields['password1'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Mot de passe'})
        self.fields['password2'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Confirmer mot de passe'})
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Cet email est déjà utilisé.")
        return email
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.username = self.cleaned_data.get('email')
        user.first_name = self.cleaned_data.get('nom')
        if commit:
            user.save()
        return user


class LoginForm(AuthenticationForm):
    """Formulaire de connexion"""
    username = forms.CharField(label="Email ou nom d'utilisateur", max_length=254)
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Email ou nom d\'utilisateur'})
        self.fields['password'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Mot de passe'})


class FilmForm(forms.ModelForm):
    """Formulaire pour créer/éditer un film"""
    genres = forms.ModelMultipleChoiceField(
        queryset=Genre.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        label="Genres"
    )
    acteurs = forms.ModelMultipleChoiceField(
        queryset=Acteur.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        label="Acteurs",
        required=False
    )
    
    class Meta:
        model = Film
        fields = ['titre', 'description', 'date_sortie', 'duree_minutes', 'affiche', 'lien_imdb', 'note_imdb', 'genres', 'acteurs']
        widgets = {
            'date_sortie': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['titre'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Titre du film'})
        self.fields['description'].widget.attrs.update({'class': 'form-control', 'rows': 4, 'placeholder': 'Description'})
        # date_sortie handled in widgets
        self.fields['duree_minutes'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Durée en minutes'})
        self.fields['affiche'].widget.attrs.update({'class': 'form-control'})
        self.fields['lien_imdb'].widget.attrs.update({'class': 'form-control', 'placeholder': 'URL IMDB'})
        self.fields['note_imdb'].widget.attrs.update({'class': 'form-control', 'step': '0.1', 'min': '0', 'max': '10'})
        
        # Rendre l'affiche obligatoire uniquement à la création (si pas d'instance ou instance nouvelle)
        if self.instance.pk is None:
            self.fields['affiche'].required = True


class GenreForm(forms.ModelForm):
    """Formulaire pour créer/éditer un genre"""
    class Meta:
        model = Genre
        fields = ['nom', 'description']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['nom'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Nom du genre'})
        self.fields['description'].widget.attrs.update({'class': 'form-control', 'rows': 3, 'placeholder': 'Description'})


class ActeurForm(forms.ModelForm):
    """Formulaire pour créer/éditer un acteur"""
    class Meta:
        model = Acteur
        fields = ['nom', 'biographie', 'date_naissance', 'photo']
        widgets = {
            'date_naissance': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['nom'].widget.attrs.update({'class': 'form-control', 'placeholder': 'Nom de l\'acteur'})
        self.fields['biographie'].widget.attrs.update({'class': 'form-control', 'rows': 3, 'placeholder': 'Biographie'})
        # date_naissance handled in widgets
        self.fields['photo'].widget.attrs.update({'class': 'form-control'})


class PreferenceForm(forms.ModelForm):
    """Formulaire pour gérer les préférences"""
    genres_preferes = forms.ModelMultipleChoiceField(
        queryset=Genre.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        label="Genres préférés",
        required=False
    )
    
    class Meta:
        model = Preference
        fields = ['genres_preferes', 'nb_recommendations', 'activer_notifications']
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['nb_recommendations'].widget.attrs.update({'class': 'form-control', 'min': '1', 'max': '20'})
        self.fields['activer_notifications'].widget.attrs.update({'class': 'form-check-input'})