# ============================================================
# PROJET : ANALYSE DES INFRASTRUCTURES DE RECHARGE (IRVE)
# Objectif :
# Consolider plusieurs sources de données publiques afin de
# produire des indicateurs exploitables dans Power BI :
# - nombre de bornes de recharge par commune
# - nombre de véhicules rechargeables
# - indicateurs rapportés à la population
# - qualité de couverture des infrastructures
# ============================================================

from pathlib import Path
import numpy as np
import pandas as pd


# ============================================================
# PARAMÈTRES GÉNÉRAUX ET DOSSIERS DE TRAVAIL
# ============================================================

# Répertoire courant du projet
BASE_DIR = Path.cwd()

# Dossier de sortie des données préparées pour Power BI
OUT_DIR = BASE_DIR / "sorties_powerbi"

# Création automatique du dossier si nécessaire
OUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# EMPLACEMENT DES FICHIERS SOURCES
# ============================================================

# Fichier contenant les bornes de recharge IRVE
FICHIER_IRVE = BASE_DIR / "Consolidation TRansport" / "consolidation_transport_irve_statique.csv"

# Fichier contenant les statistiques de véhicules rechargeables
FICHIER_VEHICULES = BASE_DIR / "Poste de recharge" / "AAA_OPENDATA_RECHARGEABLE_2026-09-30.csv"

# Fichier contenant les données démographiques des communes
FICHIER_POPULATION = BASE_DIR / "Données Communes" / "donnees_communes.csv"


# ============================================================
# FONCTION DE LECTURE ROBUSTE DES FICHIERS CSV
# ============================================================

def lire_csv_robuste(chemin: Path, sep: str | None = None) -> tuple[pd.DataFrame, str]:
    """
    Essaie plusieurs encodages afin de pouvoir lire les fichiers
    provenant de différentes sources.

    Certains fichiers publics sont enregistrés en UTF-8,
    d'autres en CP1252 ou Latin1.

    La fonction retourne :
    - le DataFrame chargé
    - l'encodage réellement utilisé
    """

    moteur = "python" if sep is None else "c"

    for enc in ("utf-8-sig", "utf-8", "cp1252", "latin1"):

        try:
            kwargs = {
                "sep": sep,
                "engine": moteur,
                "encoding": enc,
                "dtype": str,
            }

            if moteur == "c":
                kwargs["low_memory"] = False

            df = pd.read_csv(chemin, **kwargs)

            return df, enc

        except UnicodeDecodeError:
            continue

    raise ValueError(
        f"Impossible de lire {chemin} avec les encodages testés."
    )


# ============================================================
# NORMALISATION DES CODES INSEE
# ============================================================

def normaliser_code_insee(serie: pd.Series) -> pd.Series:
    """
    Nettoie les codes INSEE afin de garantir des jointures fiables
    entre les différentes bases de données.

    Les opérations réalisées sont :
    - suppression des espaces inutiles
    - conversion en majuscules
    - suppression des '.0' générés par Excel
    - ajout éventuel de zéros à gauche
    - validation du format du code commune
    """

    s = serie.astype("string").str.strip().str.upper()

    # Exemple : "01001.0" devient "01001"
    s = s.str.replace(r"\.0$", "", regex=True)

    # Remplacement des valeurs vides ou invalides
    s = s.replace({
        "": pd.NA,
        "NAN": pd.NA,
        "NONE": pd.NA,
        "NULL": pd.NA,
    })

    # Complète automatiquement les codes numériques incomplets
    masque_court = s.notna() & s.str.fullmatch(r"\d{1,4}")
    s = s.where(~masque_court, s.str.zfill(5))

    # Vérification du format officiel INSEE
    masque_valide = s.notna() & s.str.fullmatch(
        r"(?:\d{5}|2[AB]\d{3})"
    )

    return s.where(masque_valide, pd.NA)


# ============================================================
# CHARGEMENT DES DONNÉES
# ============================================================

irve_raw, enc_irve = lire_csv_robuste(FICHIER_IRVE)
veh_raw, enc_veh = lire_csv_robuste(FICHIER_VEHICULES)
pop_raw, enc_pop = lire_csv_robuste(FICHIER_POPULATION)

print("Encodage IRVE :", enc_irve)
print("Encodage VEH :", enc_veh)
print("Encodage POP :", enc_pop)


# ==================================