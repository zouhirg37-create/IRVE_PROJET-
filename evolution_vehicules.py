"""Préparation et agrégation annuelle du parc de véhicules rechargeables (IRVE).

Étapes principales :
1. Chargement robuste du fichier CSV AAA OpenData (gestion des encodages).
2. Normalisation des codes géographiques INSEE (5 caractères, y compris la Corse 2A/2B)
   et extraction de l'année à partir de la date d'arrêté.
3. Conversion des comptages de véhicules en valeurs numériques et calcul du total rechargeable.
4. Déduplication pour conserver le dernier arrêté connu par commune et par année.
5. Agrégation annuelle, calcul de la croissance en % et export CSV vers `sorties_powerbi`.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Répertoire de travail courant et chemin vers le fichier source AAA OpenData
BASE_DIR = Path.cwd()
FICHIER_VEHICULES = (
    BASE_DIR / "Poste de recharge" / "AAA_OPENDATA_RECHARGEABLE_2026-09-30.csv"
)

# Dossier de sortie pour les exports destinés à Power BI (créé s'il n'existe pas encore)
OUT_DIR = BASE_DIR / "sorties_powerbi"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _norm_insee(s: pd.Series) -> pd.Series:
    """Normalise une série de codes INSEE au format officiel sur 5 caractères.

    - Supprime les espaces, passe en majuscules et retire un éventuel suffixe `.0`
      (fréquent quand un code numérique a été lu comme flottant).
    - Complète avec des zéros à gauche (`zfill(5)`) les codes numériques de 1 à 4 chiffres.
    - Conserve uniquement les codes valides (5 chiffres ou `2A`/`2B` + 3 chiffres) et
      remplace les autres valeurs par `pd.NA`.
    """
    out = (
        s.astype("string")
        .str.strip()
        .str.upper()
        .str.replace(r"\.0$", "", regex=True)
    )
    court = out.notna() & out.str.fullmatch(r"\d{1,4}")
    out = out.where(~court, out.str.zfill(5))
    valide = out.notna() & out.str.fullmatch(r"(?:\d{5}|2[AB]\d{3})")
    return out.where(valide, pd.NA)


# Lecture du CSV en texte (`dtype=str`) en testant plusieurs encodages courants
# pour éviter les erreurs `UnicodeDecodeError` sur les caractères accentués
for enc in ("utf-8-sig", "utf-8", "cp1252", "latin1"):
    try:
        veh_raw = pd.read_csv(FICHIER_VEHICULES, dtype=str, encoding=enc, low_memory=False)
        break
    except UnicodeDecodeError:
        continue

# Gestion de la casse du nom de colonne de date selon la version du fichier source
col_date = "date_arrete" if "date_arrete" in veh_raw.columns else "DATE_ARRETE"

# Copie de travail pour préserver les données brutes d'origine
veh = veh_raw.copy()
veh["code_insee_clean"] = _norm_insee(veh["CODGEO"])

# Conversion de la date d'arrêté en format datetime (`NaT` si format invalide) puis extraction de l'année
veh["date_arrete_dt"] = pd.to_datetime(veh[col_date], errors="coerce")
veh["annee"] = veh["date_arrete_dt"].dt.year

# Nettoyage et conversion en numérique des colonnes de véhicules :
# suppression des espaces (séparateurs de milliers) et remplacement de la virgule décimale par un point
for col_src, col_dst in [
    ("NB_VP_RECHARGEABLES_EL", "nb_veh_el"),
    ("NB_VP_RECHARGEABLES_GAZ", "nb_veh_gaz"),
    ("NB_VP", "parc_total"),
]:
    veh[col_dst] = pd.to_numeric(
        veh[col_src]
        .astype(str)
        .str.replace(" ", "", regex=False)
        .str.replace(",", ".", regex=False),
        errors="coerce",
    )

# Imputation à 0 des valeurs manquantes sur les sous-catégories électriques et gaz
# avant de calculer le total des véhicules rechargeables
veh["nb_veh_el"] = veh["nb_veh_el"].fillna(0)
veh["nb_veh_gaz"] = veh["nb_veh_gaz"].fillna(0)
veh["nb_veh_rechargeables"] = veh["nb_veh_el"] + veh["nb_veh_gaz"]

# Filtrage des lignes exploitables (code INSEE valide et date exploitable),
# tri chronologique, puis déduplication pour garder le dernier arrêté (`keep="last"`)
# par couple (commune, année) afin d'éviter de sommer plusieurs arrêtés d'une même année
veh_propre = (
    veh[veh["code_insee_clean"].notna() & veh["date_arrete_dt"].notna()]
    .sort_values("date_arrete_dt")
    .drop_duplicates(subset=["code_insee_clean", "annee"], keep="last")
)

# Agrégation annuelle sur l'ensemble du périmètre couvert par les données
serie_annuelle = (
    veh_propre.groupby("annee", as_index=False)
    .agg(
        nb_veh_rechargeables=("nb_veh_rechargeables", "sum"),
        nb_veh_el=("nb_veh_el", "sum"),
        nb_veh_gaz=("nb_veh_gaz", "sum"),
        parc_total=("parc_total", "sum"),
        nb_communes=("code_insee_clean", "nunique"),
    )
    .sort_values("annee")
)

# Évolution annuelle en pourcentage du parc de véhicules rechargeables par rapport à l'année précédente
serie_annuelle["croissance_annuelle_pct"] = (
    serie_annuelle["nb_veh_rechargeables"].pct_change() * 100
)

# Export du tableau annuel au format CSV (UTF-8 avec BOM pour une ouverture directe dans Excel/Power BI)
serie_annuelle.to_csv(
    OUT_DIR / "evolution_vehicules_temps.csv", index=False, encoding="utf-8-sig"
)

# Affichage console complet pour vérification rapide
print(serie_annuelle.to_string(index=False))