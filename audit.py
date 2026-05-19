"""
Audit IA des algorithmes publics
--------------------------------
Outils simples pour auditer des décisions algorithmiques fictives :
- taux d'acceptation par groupe
- écart de décision entre décision humaine et algorithmique
- indicateurs de recours
- score de risque éthique

Ce projet est éducatif. Il ne remplace pas un audit légal, statistique ou sociotechnique complet.
"""

from __future__ import annotations

import pandas as pd
import numpy as np
from sklearn.metrics import confusion_matrix, classification_report


SENSITIVE_COLUMNS = ["genre", "quartier", "statut_migratoire", "handicap"]


def load_decisions(path: str = "data/decisions_publiques_fictives.csv") -> pd.DataFrame:
    return pd.read_csv(path)


def normalize_decision(value: str) -> int:
    return 1 if str(value).strip().lower() == "accepte" else 0


def add_binary_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["y_humain"] = df["decision_humaine"].apply(normalize_decision)
    df["y_algo"] = df["decision_algorithme"].apply(normalize_decision)
    df["desaccord"] = (df["y_humain"] != df["y_algo"]).astype(int)
    df["recours"] = (df["recours_depose"].str.lower() == "oui").astype(int)
    return df


def acceptance_rates_by_group(df: pd.DataFrame, column: str) -> pd.DataFrame:
    df = add_binary_columns(df)
    summary = (
        df.groupby(column)
        .agg(
            nombre_dossiers=("id", "count"),
            taux_acceptation_algo=("y_algo", "mean"),
            taux_acceptation_humain=("y_humain", "mean"),
            taux_desaccord=("desaccord", "mean"),
            taux_recours=("recours", "mean"),
            score_moyen=("score_algorithme", "mean"),
        )
        .reset_index()
    )
    return summary.sort_values("taux_acceptation_algo")


def disparity_report(df: pd.DataFrame, columns: list[str] | None = None) -> pd.DataFrame:
    df = add_binary_columns(df)
    columns = columns or SENSITIVE_COLUMNS
    rows = []
    for col in columns:
        rates = acceptance_rates_by_group(df, col)
        if len(rates) < 2:
            continue
        min_rate = rates["taux_acceptation_algo"].min()
        max_rate = rates["taux_acceptation_algo"].max()
        rows.append(
            {
                "dimension": col,
                "taux_min_acceptation_algo": round(float(min_rate), 3),
                "taux_max_acceptation_algo": round(float(max_rate), 3),
                "ecart_acceptation": round(float(max_rate - min_rate), 3),
                "groupe_plus_defavorise": rates.iloc[0][col],
                "niveau_alerte": "Élevé" if (max_rate - min_rate) >= 0.30 else "Modéré" if (max_rate - min_rate) >= 0.15 else "Faible",
            }
        )
    return pd.DataFrame(rows).sort_values("ecart_acceptation", ascending=False)


def model_quality_report(df: pd.DataFrame) -> dict:
    df = add_binary_columns(df)
    y_true = df["y_humain"]
    y_pred = df["y_algo"]
    labels = [0, 1]
    cm = confusion_matrix(y_true, y_pred, labels=labels)
    report = classification_report(y_true, y_pred, labels=labels, target_names=["Refuse", "Accepte"], output_dict=True, zero_division=0)
    return {"confusion_matrix": cm.tolist(), "classification_report": report}


def ethical_risk_score(df: pd.DataFrame) -> dict:
    df = add_binary_columns(df)
    disparities = disparity_report(df)
    max_gap = float(disparities["ecart_acceptation"].max()) if not disparities.empty else 0.0
    disagreement = float(df["desaccord"].mean())
    appeal_rate = float(df["recours"].mean())

    score = (max_gap * 45) + (disagreement * 35) + (appeal_rate * 20)
    score = min(round(score, 1), 100)

    if score >= 60:
        level = "Risque élevé"
    elif score >= 35:
        level = "Risque modéré"
    else:
        level = "Risque faible"

    return {
        "score_sur_100": score,
        "niveau": level,
        "ecart_max_acceptation": round(max_gap, 3),
        "taux_desaccord_global": round(disagreement, 3),
        "taux_recours_global": round(appeal_rate, 3),
    }


def generate_recommendations(df: pd.DataFrame) -> list[str]:
    risk = ethical_risk_score(df)
    disparities = disparity_report(df)
    recommendations = []

    if risk["ecart_max_acceptation"] >= 0.30:
        recommendations.append("Auditer en priorité les variables corrélées aux groupes défavorisés, notamment quartier, statut migratoire, genre ou handicap.")
    if risk["taux_desaccord_global"] >= 0.25:
        recommendations.append("Comparer systématiquement les refus algorithmiques avec une revue humaine indépendante.")
    if risk["taux_recours_global"] >= 0.30:
        recommendations.append("Renforcer la procédure de recours : explication claire, délais courts, accompagnement humain.")
    if not disparities.empty:
        worst = disparities.iloc[0]
        recommendations.append(f"Analyser la dimension la plus sensible observée : {worst['dimension']} ; groupe le plus défavorisé : {worst['groupe_plus_defavorise']}.")

    recommendations.extend([
        "Publier une fiche de transparence : finalité, données utilisées, limites, taux d'erreur, responsable humain.",
        "Interdire toute décision entièrement automatisée lorsqu'elle affecte fortement l'accès à un droit essentiel.",
        "Mettre en place un comité citoyen incluant juristes, sociologues, usagers, personnes vulnérables et spécialistes IA.",
    ])
    return recommendations


if __name__ == "__main__":
    data = load_decisions()
    print("=== Rapport de disparités ===")
    print(disparity_report(data).to_string(index=False))
    print("\n=== Score de risque ===")
    print(ethical_risk_score(data))
    print("\n=== Recommandations ===")
    for rec in generate_recommendations(data):
        print("-", rec)
