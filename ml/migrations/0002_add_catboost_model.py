from django.db import migrations


def create_catboost_model_config(apps, schema_editor):
    Objective = apps.get_model("ml", "Objective")
    MLModelConfig = apps.get_model("ml", "MLModelConfig")

    objective, _ = Objective.objects.get_or_create(
        slug="classification_site_web",
        defaults={
            "name": "Classification Site Web",
            "description": "Prédire la probabilité qu'une association dispose d'un site web publié en fonction de l'Ancienneté  ,la Localisation géographique et le Domaine d'activité.",
        },
    )

    MLModelConfig.objects.update_or_create(
        model_id="catboost_publication_web_v1",
        defaults={
            "objective": objective,
            "name": "CatBoost Publication Web",
            "model_type": "classification",
            "version": "1.0.0",
            "model_path": "ml/trained_models/classification_site_web/catboost_publication_web.cbm",
            "load_strategy": "lazy",
            "is_active": True,
            "is_default": True,
            "input_schema": {
                "Age_Association": {"type": "float", "required": True},
                "dep_code_numeric": {"type": "int", "required": True},
                "reg_code_numeric": {"type": "int", "required": True},
                "code_objet_parent_numeric": {"type": "int", "required": True},
                "nom_objet_social": {"type": "string", "required": True},
            },
            "output_classes": [0, 1],
            "metrics": {"accuracy": 0.95},
        },
    )


class Migration(migrations.Migration):

    dependencies = [
        ("ml", "0001_initial"),  # replace with the last migration name
    ]

    operations = [
        migrations.RunPython(create_catboost_model_config),
    ]
