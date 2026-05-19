# Audit IA des algorithmes publics

Projet éducatif open source pour auditer des systèmes algorithmiques utilisés dans des services publics : logement, bourses, garderie, aide alimentaire.

Le projet contient des **données fictives réalistes**, un moteur d'audit Python, une application Streamlit et un notebook Colab.

## Objectifs progressistes

- Détecter des disparités de traitement entre groupes.
- Renforcer la transparence des algorithmes publics.
- Soutenir le droit au recours humain.
- Documenter les risques de biais dans l'accès aux droits essentiels.
- Offrir un outil simple pour citoyens, chercheurs, journalistes, juristes et associations.

## Structure

```text
audit_ia_algorithmes_publics/
├── app/
│   └── streamlit_app.py
├── data/
│   ├── decisions_publiques_fictives.csv
│   └── registre_algorithmes_publics_fictifs.csv
├── docs/
│   └── fiche_ethique.md
├── notebooks/
│   └── Audit_IA_Algorithmes_Publics_Colab.ipynb
├── src/
│   └── audit.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Lancer sur Colab

1. Ouvrir `notebooks/Audit_IA_Algorithmes_Publics_Colab.ipynb` dans Google Colab.
2. Exécuter les cellules dans l'ordre.
3. Modifier les données fictives ou importer votre propre CSV.

## Lancer localement

```bash
pip install -r requirements.txt
streamlit run app/streamlit_app.py
```

## Colonnes attendues pour un CSV personnalisé

```text
id, service_public, age, revenu_annuel, quartier, genre, statut_migratoire,
handicap, score_algorithme, decision_humaine, decision_algorithme,
recours_depose, resultat_recours
```

Les décisions doivent idéalement utiliser les valeurs `Accepte` ou `Refuse`.

## Fonctionnalités

- Taux d'acceptation algorithmique par groupe.
- Comparaison décision humaine / décision algorithmique.
- Taux de recours.
- Rapport de disparités.
- Score de risque éthique.
- Recommandations de gouvernance.

## Limites importantes

Ce projet est un démonstrateur pédagogique. Il ne remplace pas :

- un audit juridique complet ;
- une étude statistique robuste ;
- une analyse sociologique ;
- une consultation des personnes concernées ;
- une évaluation de conformité officielle.

Un vrai audit d'algorithme public doit inclure des données complètes, des experts indépendants, des représentants des communautés touchées, des juristes, des statisticiens et des spécialistes de l'IA responsable.

## Licence suggérée

MIT pour le code. Pour les données, CC BY 4.0 si elles restent fictives.
