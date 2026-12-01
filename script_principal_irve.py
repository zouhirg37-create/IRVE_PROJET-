#============================================================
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

# ==============================================================================
# 1. CHEMINS ET DOSSIERS DE SORTIE
# ==============================================================================
# Path.cwd() est utilisé à la place de __file__ pour rester compatible avec un notebook / exécution interactive
BASE_DIR = Path.cwd()
OUT_DIR = BASE_DIR / "sorties_powerbi"
# Crée le dossier de sortie s'il n'existe pas déjà (sans lever d'erreur s'il existe)
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Fichiers sources du brief IRVE
FICHIER_IRVE = BASE_DIR / "Consolidation TRansport" / "consolidation_transport_irve_statique.csv"
FICHIER_VEHICULES = BASE_DIR / "Poste de recharge" / "AAA_OPENDATA_RECHARGEABLE_2026-09-30.csv"
FICHIER_POPULATION = BASE_DIR / "Données Communes" / "donnees_communes.csv"

# ==============================================================================
# 2. MAPPING DES COLONNES PAR SOURCE
# ==============================================================================
# Colonnes IRVE (bornes / points de charge)
COL_INSEE_IRVE = "code_insee_commune"
COL_ID_PDC = "id_pdc_itinerance"  # Clé d'identification du point de charge pour éviter les doublons
COL_PUISSANCE = "puissance_nominale"
COL_ACCES = "condition_acces"
COL_PAIEMENT = "paiement_acte"
COL_HORAIRES = "horaires"

# Colonnes Véhicules rechargeables (AAA)
COL_INSEE_VEH = "CODGEO"
COL_NB_VEH_EL = "NB_VP_RECHARGEABLES_EL"
COL_NB_VEH_GAZ = "NB_VP_RECHARGEABLES_GAZ"
COL_PARC_TOTAL = "NB_VP"
COL_DATE_VEH = "DATE_ARRETE"

# Colonnes Population / Communes
COL_INSEE_POP = "COM"
COL_NOM_COMMUNE = "Commune"
COL_POP = "PTOT"


# ==============================================================================
# 3. FONCTIONS DE LECTURE ET DE NORMALISATION INSEE
# ==============================================================================
def lire_csv_robuste(chemin: Path, sep: str | None = None) -> tuple[pd.DataFrame, str]:
    """
    Charge un fichier CSV en texte (dtype=str) pour préserver les zéros initiaux
    (ex. codes INSEE) et teste plusieurs encodages courants (UTF-8, CP1252, Latin-1).
    """
    # Le moteur 'python' détecte automatiquement le séparateur quand sep=None,
    # mais ne supporte pas l'option low_memory (réservée au moteur 'c').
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
    raise ValueError(f"Impossible de lire {chemin} avec les encodages testés.")


def normaliser_code_insee(serie: pd.Series) -> pd.Series:
    """
    Standardise les codes communes INSEE :
    - supprime les espaces superflus et un éventuel '.0' ajouté par un tableur
    - normalise en majuscules (important pour les codes corses 2A / 2B)
    - complète à 5 caractères avec des zéros à gauche si nécessaire
    - conserve uniquement les codes conformes, sinon renvoie <NA>
    """
    s = serie.astype("string").str.strip().str.upper()
    s = s.str.replace(r"\.0$", "", regex=True)
    s = s.replace({"": pd.NA, "NAN": pd.NA, "NONE": pd.NA, "NULL": pd.NA})

    # Ajoute les zéros manquants à gauche pour les codes numériques courts (ex. "1001" -> "01001")
    masque_court = s.notna() & s.str.fullmatch(r"\d{1,4}")
    s = s.where(~masque_court, s.str.zfill(5))

    # Vérifie le format INSEE attendu : 5 chiffres ou 2A/2B suivi de 3 chiffres
    masque_valide = s.notna() & s.str.fullmatch(r"(?:\d{5}|2[AB]\d{3})")
    return s.where(masque_valide, pd.NA)


# ==============================================================================
# 4. CHARGEMENT DES FICHIERS SOURCES
# ==============================================================================
irve_raw, enc_irve = lire_csv_robuste(FICHIER_IRVE)
veh_raw, enc_veh = lire_csv_robuste(FICHIER_VEHICULES)
pop_raw, enc_pop = lire_csv_robuste(FICHIER_POPULATION)

print(f"Encodage IRVE : {enc_irve}")
print(f"Encodage VEH  : {enc_veh}")
print(f"Encodage POP  : {enc_pop}")


# ==============================================================================
# 5. NETTOYAGE, DÉDUPLICATION ET AGRÉGATION IRVE
# ==============================================================================
irve = irve_raw.copy()
irve["code_insee_clean"] = normaliser_code_insee(irve[COL_INSEE_IRVE])

# Sépare les lignes sans code INSEE valide pour les documenter dans l'audit qualité
irve_sans_insee = irve[irve["code_insee_clean"].isna()].copy()
irve_valide = irve[irve["code_insee_clean"].notna()].copy()

# Convertit la puissance nominale en flottant (en gérant la virgule décimale)
irve_valide["puissance_kw"] = pd.to_numeric(
    irve_valide[COL_PUISSANCE].astype(str).str.replace(",", ".", regex=False),
    errors="coerce",
)

# Calcule le nombre de champs renseignés par ligne pour garder l'entrée la plus complète en cas de doublon
irve_valide["_completude"] = irve_valide.notna().sum(axis=1)

if COL_ID_PDC in irve_valide.columns:
    irve_dedup = (
        irve_valide.sort_values("_completude", ascending=False)
        .drop_duplicates(subset=[COL_ID_PDC], keep="first")
        .copy()
    )
else:
    irve_dedup = irve_valide.drop_duplicates(keep="first").copy()

# Repère les points de charge rapides / haute puissance (>= 50 kW)
irve_dedup["est_rapide"] = irve_dedup["puissance_kw"] >= 50

# Agrège les indicateurs IRVE à la maille communale
irve_commune = (
    irve_dedup.groupby("code_insee_clean", as_index=False)
    .agg(
        nb_points_charge=(COL_ID_PDC if COL_ID_PDC in irve_dedup.columns else "code_insee_clean", "count"),
        puissance_moy_kw=("puissance_kw", "mean"),
        puissance_med_kw=("puissance_kw", "median"),
        nb_points_rapides=("est_rapide", "sum"),
        part_points_rapides=("est_rapide", "mean"),
    )
)

# ==============================================================================
# 6. PRÉPARATION DES VÉHICULES RECHARGEABLES (PAR ANNÉE / DERNIER RELEVÉ)
# ==============================================================================
veh = veh_raw.copy()
veh["code_insee_clean"] = normaliser_code_insee(veh[COL_INSEE_VEH])

# Nettoyage des effectifs (suppression d'éventuels espaces/virgules et conversion numérique)
veh["nb_veh_el"] = pd.to_numeric(
    veh[COL_NB_VEH_EL].astype(str).str.replace(" ", "", regex=False).str.replace(",", ".", regex=False),
    errors="coerce",
).fillna(0)

veh["nb_veh_gaz"] = pd.to_numeric(
    veh[COL_NB_VEH_GAZ].astype(str).str.replace(" ", "", regex=False).str.replace(",", ".", regex=False),
    errors="coerce",
).fillna(0)

# Somme des véhicules rechargeables électriques et gaz rechargeables
veh["nb_veh_rechargeables"] = veh["nb_veh_el"] + veh["nb_veh_gaz"]

if COL_PARC_TOTAL in veh.columns:
    veh["parc_total_num"] = pd.to_numeric(
        veh[COL_PARC_TOTAL].astype(str).str.replace(" ", "", regex=False).str.replace(",", ".", regex=False),
        errors="coerce",
    )
else:
    veh["parc_total_num"] = np.nan

# Gestion de la date d'arrêté pour éviter de sommer plusieurs relevés d'une même année
date_col = "date_arrete" if "date_arrete" in veh.columns else COL_DATE_VEH

veh_dates = veh.copy()
veh_dates["date_arrete_num"] = pd.to_datetime(veh_dates[date_col], errors="coerce")
veh_dates["annee_num"] = veh_dates["date_arrete_num"].dt.year
veh_dates = veh_dates[
    veh_dates["code_insee_clean"].notna() & veh_dates["date_arrete_num"].notna()
].copy()

# Garde uniquement le relevé le plus récent pour chaque couple (commune, année)
veh_annuel = (
    veh_dates.sort_values("date_arrete_num")
    .drop_duplicates(subset=["code_insee_clean", "annee_num"], keep="last")
)

annees_tries = sorted(veh_annuel["annee_num"].dropna().unique())

if annees_tries:
    annee_max = annees_tries[-1]
    veh_derniere_annee = (
        veh_annuel[veh_annuel["annee_num"] == annee_max][
            ["code_insee_clean", "nb_veh_rechargeables", "parc_total_num"]
        ]
        .rename(columns={"parc_total_num": "parc_total"})
        .copy()
    )
    veh_derniere_annee["annee_reference"] = int(annee_max)

    # Calcule l'évolution par rapport à l'année précédente si au moins deux années sont disponibles
    if len(annees_tries) >= 2:
        annee_prec = annees_tries[-2]
        veh_prec = (
            veh_annuel[veh_annuel["annee_num"] == annee_prec][
                ["code_insee_clean", "nb_veh_rechargeables"]
            ]
            .rename(columns={"nb_veh_rechargeables": "nb_veh_annee_prec"})
        )
        veh_commune = veh_derniere_annee.merge(
            veh_prec, on="code_insee_clean", how="left"
        )
        veh_commune["croissance_veh_pct"] = np.where(
            veh_commune["nb_veh_annee_prec"] > 0,
            (veh_commune["nb_veh_rechargeables"] - veh_commune["nb_veh_annee_prec"])
            / veh_commune["nb_veh_annee_prec"],
            np.nan,
        )
    else:
        veh_commune = veh_derniere_annee.copy()
        veh_commune["nb_veh_annee_prec"] = np.nan
        veh_commune["croissance_veh_pct"] = np.nan
else:
    veh_commune = pd.DataFrame(
        columns=[
            "code_insee_clean",
            "nb_veh_rechargeables",
            "parc_total",
            "annee_reference",
            "nb_veh_annee_prec",
            "croissance_veh_pct",
        ]
    )

# ==============================================================================
# 7. PRÉPARATION DE LA POPULATION COMMUNALE
# ==============================================================================
pop = pop_raw.copy()
pop["code_insee_clean"] = normaliser_code_insee(pop[COL_INSEE_POP])
pop["population"] = pd.to_numeric(
    pop[COL_POP].astype(str).str.replace(" ", "", regex=False).str.replace(",", ".", regex=False),
    errors="coerce",
)

# Déduplique sur le code INSEE nettoyé pour garantir une ligne par commune de référence
pop_commune = (
    pop[pop["code_insee_clean"].notna()]
    .drop_duplicates(subset=["code_insee_clean"], keep="first")[
        ["code_insee_clean", COL_NOM_COMMUNE, "population"]
    ]
    .rename(columns={COL_NOM_COMMUNE: "nom_commune"})
)

# ==============================================================================
# 8. CROISEMENT DES 3 SOURCES ET CALCUL DES RATIOS
# ==============================================================================
# Part de la table communale (left join) afin de conserver toutes les communes de référence
df_communes = (
    pop_commune.merge(veh_commune, on="code_insee_clean", how="left")
    .merge(irve_commune, on="code_insee_clean", how="left")
)

# Remplace par 0 les comptages absents après jointure (commune sans véhicule rechargeable ou sans borne)
df_communes["nb_veh_rechargeables"] = df_communes["nb_veh_rechargeables"].fillna(0)
df_communes["nb_points_charge"] = df_communes["nb_points_charge"].fillna(0)
df_communes["nb_points_rapides"] = df_communes["nb_points_rapides"].fillna(0)
df_communes["part_points_rapides"] = df_communes["part_points_rapides"].fillna(0)

# Ratios d'équipement et de tension (protégés contre la division par zéro via np.where)
df_communes["veh_par_pdc"] = np.where(
    df_communes["nb_points_charge"] > 0,
    df_communes["nb_veh_rechargeables"] / df_communes["nb_points_charge"],
    np.nan,
)
df_communes["pdc_pour_1000_hab"] = np.where(
    df_communes["population"] > 0,
    (df_communes["nb_points_charge"] / df_communes["population"]) * 1000,
    np.nan,
)
df_communes["veh_pour_1000_hab"] = np.where(
    df_communes["population"] > 0,
    (df_communes["nb_veh_rechargeables"] / df_communes["population"]) * 1000,
    np.nan,
)
df_communes["part_rechargeables_parc"] = np.where(
    df_communes["parc_total"] > 0,
    df_communes["nb_veh_rechargeables"] / df_communes["parc_total"],
    np.nan,
)

# ==============================================================================
# 9. TABLE D'AUDIT QUALITÉ ET EXPORT POUR POWER BI
# ==============================================================================
audit_qualite = pd.DataFrame(
    [
        {"indicateur": "Lignes IRVE brutes", "valeur": len(irve_raw)},
        {"indicateur": "Lignes IRVE sans code INSEE valide", "valeur": len(irve_sans_insee)},
        {"indicateur": "Points de charge IRVE après déduplication", "valeur": len(irve_dedup)},
        {"indicateur": "Communes présentes dans le référentiel final", "valeur": len(df_communes)},
        {
            "indicateur": "Communes avec véhicules rechargeables mais 0 point de charge",
            "valeur": int(((df_communes["nb_veh_rechargeables"] > 0) & (df_communes["nb_points_charge"] == 0)).sum()),
        },
    ]
)

# Export en UTF-8 avec BOM (utf-8-sig) pour une lecture propre des accents dans Power BI et Excel
df_communes.to_csv(OUT_DIR / "communes_irve_indicateurs.csv", index=False, encoding="utf-8-sig")
irve_dedup.to_csv(OUT_DIR / "irve_points_charge_propres.csv", index=False, encoding="utf-8-sig")
irve_sans_insee.to_csv(OUT_DIR / "audit_irve_sans_insee.csv", index=False, encoding="utf-8-sig")
audit_qualite.to_csv(OUT_DIR / "audit_qualite_donnees.csv", index=False, encoding="utf-8-sig")

print("Export terminé dans :", OUT_DIR)