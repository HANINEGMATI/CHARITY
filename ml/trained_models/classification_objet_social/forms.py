"""
Classification Objet Social - Forms
====================================

Django forms for the SVM classification model input.
"""

from django import forms


class PredictionForm(forms.Form):
    """Form for SVM model predictions"""
    
    # Text fields
    titre_clean = forms.CharField(
        max_length=500,
        label="Titre de l'association",
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-beige-400 focus:border-transparent',
            'placeholder': 'Ex: Association caritative pour enfants'
        })
    )
    
    # Categorical fields with choices
    NATURE_CHOICES = [
        ('A', 'A - Association déclarée'),
        ('B', 'B - Association reconnue d\'utilité publique'),
        ('D', 'D - Association de droit local'),
        ('G', 'G - Groupement d\'intérêt économique'),
        ('I', 'I - Association d\'insertion'),
        ('R', 'R - Réseau associatif'),
        ('S', 'S - Syndicat professionnel'),
        ('U', 'U - Union d\'associations'),
    ]
    nature = forms.ChoiceField(
        choices=NATURE_CHOICES,
        label="Nature",
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-beige-400 focus:border-transparent'
        })
    )
    
    GROUPEMENT_CHOICES = [
        ('F', 'F - Fédération'),
        ('S', 'S - Simple'),
        ('U', 'U - Union'),
    ]
    groupement = forms.ChoiceField(
        choices=GROUPEMENT_CHOICES,
        label="Groupement",
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-beige-400 focus:border-transparent'
        })
    )
    
    POSITION_CHOICES = [
        ('A', 'A - Autre'),
        ('D', 'D - Déclaration'),
        ('S', 'S - Siège'),
    ]
    position = forms.ChoiceField(
        choices=POSITION_CHOICES,
        label="Position",
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-beige-400 focus:border-transparent'
        })
    )
    
    type_voie = forms.CharField(
        max_length=100,
        label="Type de voie",
        initial="Rue",
        widget=forms.TextInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-beige-400 focus:border-transparent',
            'placeholder': 'Ex: Rue, Avenue, Boulevard'
        })
    )
    
    STATUT_COMMUNE_CHOICES = [
        ('B', 'B - Banlieue'),
        ('C', 'C - Centre'),
        ('H', 'H - Hors unité urbaine'),
        ('I', 'I - Isolée'),
    ]
    statut_commune_unite_urbaine = forms.ChoiceField(
        choices=STATUT_COMMUNE_CHOICES,
        label="Statut commune",
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-beige-400 focus:border-transparent'
        })
    )
    
    # Taille unité urbaine as choice field (categorical values from model)
    TAILLE_UNITE_URBAINE_CHOICES = [
        ('0.0', '0 - Hors unité urbaine'),
        ('1.0', '1 - Moins de 5 000 habitants'),
        ('2.0', '2 - 5 000 à 9 999 habitants'),
        ('3.0', '3 - 10 000 à 19 999 habitants'),
        ('4.0', '4 - 20 000 à 49 999 habitants'),
        ('5.0', '5 - 50 000 à 99 999 habitants'),
        ('6.0', '6 - 100 000 à 199 999 habitants'),
        ('7.0', '7 - 200 000 à 1 999 999 habitants'),
        ('8.0', '8 - Paris'),
    ]
    taille_unite_urbaine = forms.ChoiceField(
        choices=TAILLE_UNITE_URBAINE_CHOICES,
        label="Taille unité urbaine",
        initial='5.0',
        widget=forms.Select(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-beige-400 focus:border-transparent'
        })
    )
    
    age = forms.IntegerField(
        label="Âge de l'association (années)",
        min_value=0,
        initial=10,
        widget=forms.NumberInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-beige-400 focus:border-transparent',
            'placeholder': '10'
        })
    )
    
    days_to_publication = forms.IntegerField(
        label="Jours jusqu'à publication",
        min_value=0,
        initial=3,
        widget=forms.NumberInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-beige-400 focus:border-transparent',
            'placeholder': '3'
        })
    )
    
    titre_length = forms.IntegerField(
        label="Longueur du titre",
        min_value=0,
        required=False,  # Can be calculated automatically
        widget=forms.NumberInput(attrs={
            'class': 'w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-beige-400 focus:border-transparent',
            'placeholder': 'Calculé automatiquement'
        })
    )
    
    def clean(self):
        cleaned_data = super().clean()
        
        # Auto-calculate titre_length if not provided
        titre_clean = cleaned_data.get('titre_clean')
        titre_length = cleaned_data.get('titre_length')
        
        if titre_clean and not titre_length:
            cleaned_data['titre_length'] = len(titre_clean)
        
        return cleaned_data
