"""Préparation et agrégation annuelle du parc de véhicules rechargeables (IRVE)."""

from pathlib import Path
import pandas as pd

BASE_DIR = Path.cwd()
FICHIER_VEHICULES = (
    BASE_DIR / "Poste de recharge" / "AAA_OPENDATA_RECHARGEABLE_2026-09-30.csv"
)
OUT_DIR = BASE_DIR / "sorties_powerbi"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _norm_insee(s: pd.Series) -> pd.Series:
    """Normalise les codes INSEE sur 5 caractères (y compris Corse 2A/2B)."""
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


for enc in ("utf-8-sig", "utf-8", "cp1252", "latin1"):
    try:
        veh_raw = pd.read_csv(FICHIER_VEHICULES, dtype=str, encoding=enc, low_memory=False)
        break
    except UnicodeDecodeError:
        continue

col_date = "date_arrete" if "date_arrete" in veh_raw.columns else "DATE_ARRETE"

veh = veh_raw.copy()
veh["code_insee_clean"] = _norm_insee(veh["CODGEO"])
veh["date_arrete_dt"] = pd.to_datetime(veh[col_date], errors="coerce")
veh["annee"] = veh["date_arrete_dt"].dt.year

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

veh["nb_veh_el"] = veh["nb_veh_el"].fillna(0)
veh["nb_veh_gaz"] = veh["nb_veh_gaz"].fillna(0)
veh["nb_veh_rechargeables"] = veh["nb_veh_el"] + veh["nb_veh_gaz"]

# Conserve uniquement le dernier arrêté connu par commune et par année
veh_propre = (
    veh[veh["code_insee_clean"].notna() & veh["date_arrete_dt"].notna()]
    .sort_values("date_arrete_dt")
    .drop_duplicates(subset=["code_insee_clean", "annee"], keep="last")
)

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
serie_annuelle["croissance_annuelle_pct"] = (
    serie_annuelle["nb_veh_rechargeables"].pct_change() * 100
)

serie_annuelle.to_csv(
    OUT_DIR / "evolution_vehicules_temps.csv", index=False, encoding="utf-8-sig"
)
print(serie_annuelle.to_string(index=False))