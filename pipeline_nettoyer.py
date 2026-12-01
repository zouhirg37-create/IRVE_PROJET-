"""Script de contrôle qualité des sorties du pipeline IRVE (avant ou pendant Power BI).

Vérifie :
1. Le rapport d'audit généré par le pipeline ETL.
2. La distribution des indicateurs communaux et l'effet des petites populations.
3. La cohérence des puissances (kW) et modalités d'accès/paiement sur les bornes IRVE.
4. L'absence de doublons exacts ou sur les clés métier après nettoyage.
"""

from pathlib import Path
import pandas as pd

# Répertoire contenant les fichiers CSV générés par le script principal de nettoyage
OUT_DIR = Path.cwd() / "sorties_powerbi"


# ==============================================================================
# PARTIE 1 : AUDIT QUALITÉ, DISTRIBUTIONS ET COHÉRENCE MÉTIER
# ==============================================================================

# 1. Lecture et affichage du journal d'audit produit lors de la préparation des données
audit = pd.read_csv(OUT_DIR / "audit_qualite_donnees.csv")
print("=== 1. AUDIT QUALITÉ ===")
print(audit.to_string(index=False))

# 2. Chargement de la table agrégée par commune (indicateurs IRVE + véhicules + population)
df_com = pd.read_csv(OUT_DIR / "communes_irve_indicateurs.csv")

# Liste des colonnes numériques clés à inspecter pour détecter d'éventuelles valeurs aberrantes
cols_num = [
    "population",
    "nb_veh_rechargeables",
    "nb_points_charge",
    "veh_par_pdc",
    "pdc_pour_1000_hab",
    "veh_pour_1000_hab",
    "croissance_veh_pct",
]
# On filtre uniquement les colonnes réellement présentes dans le CSV
cols_dispos = [c for c in cols_num if c in df_com.columns]

# Calcul des quantiles (min, médiane, p90, p99, max) pour repérer les extrêmes
print("\n=== 2. QUANTILES & MAX (COMMUNES) ===")
print(df_com[cols_dispos].quantile([0.0, 0.5, 0.9, 0.99, 1.0]).round(2))

# Vérification des communes avec le plus fort ratio de bornes pour 1 000 habitants :
# une population très faible peut gonfler artificiellement ce ratio
print("\n=== TOP 5 RATIOS PDC / 1000 HAB (AVEC POPULATION) ===")
print(
    df_com.sort_values("pdc_pour_1000_hab", ascending=False)[
        ["code_insee_clean", "nom_commune", "population", "nb_points_charge", "pdc_pour_1000_hab"]
    ]
    .head(5)
    .to_string(index=False)
)

# 3. Chargement de la table des points de charge (PDC) IRVE nettoyée et dédupliquée
df_irve = pd.read_csv(OUT_DIR / "irve_points_charge_propres.csv", low_memory=False)
print("\n=== 3. PUISSANCE (kW) IRVE ===")

# Détection des puissances nulles/négatives ou anormalement élevées (> 500 kW)
puissances_aberrantes = int(((df_irve["puissance_kw"] <= 0) | (df_irve["puissance_kw"] > 500)).sum())
print("Puissances <= 0 ou > 500 kW :", puissances_aberrantes)

# Statistiques descriptives avec percentiles pour évaluer la répartition des puissances
print(df_irve["puissance_kw"].describe(percentiles=[0.1, 0.5, 0.9, 0.99]).round(2))

# Répartition des principales modalités d'accès, de paiement et d'horaires
for col in ["condition_acces", "paiement_acte", "paiement_cb", "gratuit", "horaires"]:
    if col in df_irve.columns:
        print(f"\n--- Top modalités : {col} ---")
        # Remplacement temporaire des valeurs manquantes pour les compter explicitement
        print(df_irve[col].fillna("Non renseigné").value_counts().head(6))


# ==============================================================================
# PARTIE 2 : VÉRIFICATION DES DOUBLONS (EXACTS ET CLÉS MÉTIER)
# ==============================================================================

# Réutilisation / chargement explicite des deux tables propres pour isoler les contrôles d'unicité
irve_dedup = pd.read_csv(OUT_DIR / "irve_points_charge_propres.csv", low_memory=False)
df_communes = pd.read_csv(OUT_DIR / "communes_irve_indicateurs.csv", low_memory=False)

# 1. Contrôle des lignes strictement identiques sur l'ensemble des colonnes
print("\nDoublons exacts IRVE propre :", int(irve_dedup.duplicated().sum()))
print("Doublons exacts Communes propre :", int(df_communes.duplicated().sum()))

# 2. Contrôle de la clé métier communale : on attend exactement 1 ligne par code INSEE nettoyé
print(
    "Doublons code_insee_clean dans df_communes :",
    int(df_communes.duplicated(subset=["code_insee_clean"]).sum()),
)

# 3. Contrôle de l'unicité des identifiants de point de charge (en excluant les valeurs vides/NaN)
for col_id in ["id_pdc_itinerance", "id_pdc_local"]:
    if col_id in irve_dedup.columns:
        non_nuls = irve_dedup[irve_dedup[col_id].notna()]
        nb_doublons_id = int(non_nuls.duplicated(subset=[col_id]).sum())
        print(f"Doublons sur {col_id} (hors vides) : {nb_doublons_id}")

# 4. Contrôle optionnel : nombre de doublons d'identifiant d'itinérance AVANT déduplication
# (utile si ce bloc est exécuté dans le même environnement que le script principal)
if "irve_valide" in globals() and "id_pdc_itinerance" in irve_valide.columns:
    valides_id = irve_valide[irve_valide["id_pdc_itinerance"].notna()]
    print(
        "Doublons id_pdc_itinerance AVANT déduplication :",
        int(valides_id.duplicated(subset=["id_pdc_itinerance"]).sum()),
    )