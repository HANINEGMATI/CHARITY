"""
Classification Site Web - CatBoost Form
========================================

Django form for the CatBoost publication web model input.
"""

from django import forms

from django_select2.forms import Select2Widget


class CatBoostPublicationWebForm(forms.Form):
    Age_Association = forms.FloatField(
        label="Âge de l'association (années)",
        min_value=0,
        initial=10,
        widget=forms.NumberInput(
            attrs={
                "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-beige-400 focus:border-transparent",
                "placeholder": "Ex: 10",
            }
        ),
    )

    DEPARTMENT_CHOICES = [
        (1, "Ain"),
        (2, "Aisne"),
        (3, "Allier"),
        (4, "Alpes-de-Haute-Provence"),
        (5, "Hautes-Alpes"),
        (6, "Alpes-Maritimes"),
        (7, "Ardèche"),
        (8, "Ardennes"),
        (9, "Ariège"),
        (10, "Aube"),
        (11, "Aude"),
        (12, "Aveyron"),
        (13, "Bouches-du-Rhône"),
        (14, "Calvados"),
        (15, "Cantal"),
        (16, "Charente"),
        (17, "Charente-Maritime"),
        (18, "Cher"),
        (19, "Corrèze"),
        (21, "Côte-d'Or"),
        (22, "Côtes-d'Armor"),
        (23, "Creuse"),
        (24, "Dordogne"),
        (25, "Doubs"),
        (26, "Drôme"),
        (27, "Eure"),
        (28, "Eure-et-Loir"),
        (29, "Finistère"),
        (30, "Gard"),
        (31, "Haute-Garonne"),
        (32, "Gers"),
        (33, "Gironde"),
        (34, "Hérault"),
        (35, "Ille-et-Vilaine"),
        (36, "Indre"),
        (37, "Indre-et-Loire"),
        (38, "Isère"),
        (39, "Jura"),
        (40, "Landes"),
        (41, "Loir-et-Cher"),
        (42, "Loire"),
        (43, "Haute-Loire"),
        (44, "Loire-Atlantique"),
        (45, "Loiret"),
        (46, "Lot"),
        (47, "Lot-et-Garonne"),
        (48, "Lozère"),
        (49, "Maine-et-Loire"),
        (50, "Manche"),
        (51, "Marne"),
        (52, "Haute-Marne"),
        (53, "Mayenne"),
        (54, "Meurthe-et-Moselle"),
        (55, "Meuse"),
        (56, "Morbihan"),
        (57, "Moselle"),
        (58, "Nièvre"),
        (59, "Nord"),
        (60, "Oise"),
        (61, "Orne"),
        (62, "Pas-de-Calais"),
        (63, "Puy-de-Dôme"),
        (64, "Pyrénées-Atlantiques"),
        (65, "Hautes-Pyrénées"),
        (66, "Pyrénées-Orientales"),
        (67, "Bas-Rhin"),
        (68, "Haut-Rhin"),
        (69, "Rhône"),
        (70, "Haute-Saône"),
        (71, "Saône-et-Loire"),
        (72, "Sarthe"),
        (73, "Savoie"),
        (74, "Haute-Savoie"),
        (75, "Paris"),
        (76, "Seine-Maritime"),
        (77, "Seine-et-Marne"),
        (78, "Yvelines"),
        (79, "Deux-Sèvres"),
        (80, "Somme"),
        (81, "Tarn"),
        (82, "Tarn-et-Garonne"),
        (83, "Var"),
        (84, "Vaucluse"),
        (85, "Vendée"),
        (86, "Vienne"),
        (87, "Haute-Vienne"),
        (88, "Vosges"),
        (89, "Yonne"),
        (90, "Territoire de Belfort"),
        (91, "Essonne"),
        (92, "Hauts-de-Seine"),
        (93, "Seine-Saint-Denis"),
        (94, "Val-de-Marne"),
        (95, "Val-d'Oise"),
        (971, "Guadeloupe"),
        (972, "Martinique"),
        (973, "Guyane"),
        (974, "La Réunion"),
        (976, "Mayotte"),
    ]

    dep_code_numeric = forms.ChoiceField(
        choices=DEPARTMENT_CHOICES,
        label="Département",
        widget=Select2Widget(
            attrs={
                "class": "w-full px-4 py-2 border border-gray-300 rounded-lg",
                "data-placeholder": "Choisissez ou tapez le département...",
            }
        ),
    )

    REGION_CHOICES = [
        (1, "Guadeloupe"),
        (11, "Île-de-France"),
        (2, "Martinique"),
        (24, "Centre-Val de Loire"),
        (27, "Bourgogne-Franche-Comté"),
        (28, "Normandie"),
        (32, "Hauts-de-France"),
        (3, "Guyane"),
        (4, "La Réunion"),
        (44, "Grand Est"),
        (52, "Pays de la Loire"),
        (53, "Bretagne"),
        (6, "Mayotte"),
        (75, "Nouvelle-Aquitaine"),
        (76, "Occitanie"),
        (84, "Auvergne-Rhône-Alpes"),
        (93, "Provence-Alpes-Côte d'Azur"),
        (94, "Corse"),
    ]
    reg_code_numeric = forms.ChoiceField(
        choices=REGION_CHOICES,
        label="Région",
        widget=Select2Widget(
            attrs={
                "class": "w-full px-4 py-2 border border-gray-300 rounded-lg",
                "data-placeholder": "Choisissez ou tapez la région...",
            }
        ),
    )

    code_objet_parent_numeric = forms.IntegerField(
        label="Code secteur (numérique)",
        min_value=1,
        widget=forms.NumberInput(
            attrs={
                "class": "w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-beige-400 focus:border-transparent",
                "placeholder": "Ex: 101",
            }
        ),
    )

    NOM_OBJET_SOCIAL_CHOICES = [
        ("Autre", "Autre"),
        (
            "CULTURE, PRATIQUES D'ACTIVITÉS ARTISTIQUES, PRATIQUES CULTURELLES",
            "Culture/Arts",
        ),
        ("chant choral, musique", "Chant/Musique"),
        ("SPORTS, ACTIVITÉS DE PLEIN AIR", "Sports extérieurs"),
        ("CLUBS DE LOISIRS, RELATIONS", "Clubs loisirs"),
        (
            "AMICALES, GROUPEMENTS AFFINITAIRES, GROUPEMENTS D'ENTRAIDE (HORS DÉFENSE DE DROITS FONDAMENTAUX)",
            "Amicales/Entraide",
        ),
        ("promotion de l'art et des artistes", "Promotion Art"),
        ("sports mécaniques  (sport automobile, moto, trial)", "Sports mécaniques"),
        ("chasse", "Chasse"),
        (
            "ASSOCIATIONS CARITATIVES, HUMANITAIRES, AIDE AU DÉVELOPPEMENT, DÉVELOPPEMENT DU BÉNÉVOLAT",
            "Caritatif/Humanitaire",
        ),
        ("groupements d'entraide et de solidarité", "Solidarité"),
        ("théâtre, marionnettes, cirque, spectacles de variété", "Spectacles vivants"),
        ("ÉDUCATION  FORMATION", "Éducation/Formation"),
        ("parents d'élèves", "Parents d'élèves"),
        ("ACTION SOCIOCULTURELLE", "Socioculturel"),
        ("associations d'étudiants, d'élèves", "Étudiants/Élèves"),
        ("comités des fêtes", "Comités fêtes"),
        (
            "ACTIVITÉS RELIGIEUSES, SPIRITUELLES OU PHILOSOPHIQUES",
            "Religieux/Spirituel",
        ),
        ("danse", "Danse"),
        ("DOMAINES DIVERS, DOMAINES DE NOMENCLATURE SITADELE À RECLASSER", "Divers"),
        ("football  (football, futsal)", "Football"),
        ("SANTÉ", "Santé"),
        (
            "gymnastique  (gymnastique, gymnastique d.entretien, éducation physique, yoga), aérobic",
            "Gym/Yoga/Aérobic",
        ),
        ("ENVIRONNEMENT,  CADRE DE VIE", "Environnement"),
    ]

    nom_objet_social = forms.ChoiceField(
        choices=NOM_OBJET_SOCIAL_CHOICES,
        label="Objet social",
        widget=Select2Widget(
            attrs={
                "class": "w-full px-4 py-2 border border-gray-300 rounded-lg",
                "data-placeholder": "Choisissez ou tapez l'objet social...",
            }
        ),
    )
