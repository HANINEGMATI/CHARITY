# Classification Objet Social Models

This folder contains models for classifying charity organizations by their social objective.

## Available Models

| Model ID              | Algorithm | Accuracy | Status  |
| --------------------- | --------- | -------- | ------- |
| `svm_objet_social_v1` | SVM       | 94.2%    | Default |

## Output Classes

- Action sociale
- Culture
- Éducation
- Environnement
- Santé
- Sport
- Autre

## Input Features

| Feature                        | Type    | Description                                  |
| ------------------------------ | ------- | -------------------------------------------- |
| `titre_clean`                  | string  | Cleaned organization title                   |
| `nature`                       | string  | Legal nature (Association, Fondation, Autre) |
| `groupement`                   | string  | Is it a group? (Oui, Non)                    |
| `position`                     | string  | Geographic scope                             |
| `type_voie`                    | string  | Street type                                  |
| `statut_commune_unite_urbaine` | string  | Urban/Rural status                           |
| `taille_unite_urbaine`         | number  | Urban unit size                              |
| `age`                          | integer | Organization age in years                    |
| `days_to_publication`          | integer | Days until publication                       |
| `titre_length`                 | integer | Title length (auto-calculated)               |

## Adding a New Model

1. Train your model with the same input/output structure
2. Save as `<algorithm>_v<version>.joblib`
3. Add implementation in `ml/models_impl.py`
