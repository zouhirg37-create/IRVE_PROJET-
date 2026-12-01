# Analyse de l'infrastructure de recharge pour véhicules électriques (IRVE)

## 1. Objectif du projet

Ce projet vise à nettoyer, croiser et contrôler les données relatives aux **points de charge IRVE**, au **parc de véhicules rechargeables (AAA OpenData)** et aux **données communales INSEE**, afin d'alimenter des tableaux de bord **Power BI** fiables sur la couverture territoriale et l'évolution du parc.

## 2. Architecture du dépôt

```text
.
├── Poste de recharge/
│   └── AAA_OPENDATA_RECHARGEABLE_2026-09-30.csv   # Source véhicules rechargeables (non versionnée si volumineuse)
├── sorties_powerbi/
│   ├── audit_qualite_donnees.csv                   # Journal d'audit produit par le pipeline principal
│   ├── communes_irve_indicateurs.csv               # Table communale (population, véhicules, bornes, ratios)
│   ├── irve_points_charge_propres.csv              # Table des points de charge nettoyée et dédupliquée
│   └── evolution_vehicules_temps.csv               # Série temporelle annuelle du parc rechargeable
├── script_principal_irve.py                        # Nettoyage IRVE, jointures INSEE/véhicules & exports principaux
├── evolution_vehicules.py                          # Préparation et agrégation annuelle AAA OpenData
├── controle_qualite_irve.py                        # Contrôles qualité, quantiles, puissances et doublons
└── README.md!
```

## 3. Prérequis techniques

* **Langage :** Python 3.x (`pandas`, `numpy`, `matplotlib`, `pathlib`)
* **Visualisation :** Microsoft Power BI Desktop
* **Données sources :** fichiers IRVE, référentiel communal INSEE (`code_insee_clean`) et export AAA OpenData (`AAA_OPENDATA_RECHARGEABLE_2026-09-30.csv`).

## 4. Ordre d'exécution des scripts

Exécuter les scripts depuis la racine du dépôt afin que `Path.cwd()` pointe vers le bon répertoire :

1. **Préparation principale IRVE & communes (`script_principal_irve.py`)**
   * Nettoie et déduplique les points de charge IRVE.
   * Normalise les codes INSEE sur 5 caractères (incluant la Corse `2A`/`2B`).
   * Calcule les indicateurs par commune et génère `audit_qualite_donnees.csv`, `irve_points_charge_propres.csv` et `communes_irve_indicateurs.csv`.
2. **Série temporelle annuelle des véhicules (`evolution_vehicules.py`)**
   * Lit le fichier `AAA_OPENDATA_RECHARGEABLE_2026-09-30.csv` avec gestion des encodages (`utf-8-sig`, `utf-8`, `cp1252`, `latin1`).
   * Normalise `CODGEO` vers `code_insee_clean`, extrait l'année de `date_arrete` et conserve le dernier arrêté par commune et par année (`keep="last"`).
   * Agrège les volumes par année, calcule `croissance_annuelle_pct` et exporte `evolution_vehicules_temps.csv`.
3. **Contrôle qualité des sorties (`controle_qualite_irve.py`)**
   * Affiche l'audit qualité, les quantiles des indicateurs communaux et le Top 5 des ratios `pdc_pour_1000_hab` avec la population associée.
   * Contrôle les puissances en kW (valeurs nulles/négatives ou `> 500 kW`) et les modalités d'accès/paiement.
   * Vérifie l'absence de doublons exacts et sur les clés métier (`code_insee_clean`, `id_pdc_itinerance`, `id_pdc_local`).

## 5. Fichiers de sortie (`sorties_powerbi/`)

| Fichier                            | Grain / Périmètre                        | Usage principal                                                                        |
| :--------------------------------- | :----------------------------------------- | :------------------------------------------------------------------------------------- |
| `irve_points_charge_propres.csv` | 1 ligne par point de charge dédupliqué   | Analyse des puissances (kW), accès, paiement, horaires et localisation                |
| `communes_irve_indicateurs.csv`  | 1 ligne par commune (`code_insee_clean`) | Cartographie, comparaison intercommunale, ratios bornes/véhicules et `/ 1 000 hab.` |
| `evolution_vehicules_temps.csv`  | 1 ligne par année                         | Suivi annuel du parc électrique, gaz rechargeable et croissance en `%`              |
| `audit_qualite_donnees.csv`      | Synthèse des contrôles du pipeline       | Traçabilité des nettoyages et anomalies détectées                                  |

## 6. Contrôle qualité, déduplication et limites des données

* **Clés métier :** unicité vérifiée sur `code_insee_clean` pour la table communale et sur les identifiants de points de charge après déduplication.
* **Déduplication temporelle :** pour les véhicules, conserver le dernier arrêté connu par commune et par année évite de sommer plusieurs relevés d'une même année.
* **Biais des petites communes :** une population communale très faible peut produire des ratios `pdc_pour_1000_hab` élevés ; ces valeurs doivent être interprétées avec la population et le volume absolu de bornes.

7. Les visuels en script Python :
8. **---Top 10 des communes prioritaires :**

* ![1796141368815](image/Analysedel'infrastructurederecharg/1796141368815.png)

**----Evolution annuelle du parc rechargeable:**

![1796141731482](image/Analysedel'infrastructurederecharg/1796141731482.png)

**---Répartition des puissances kW**

![1796141973245](image/Analysedel'infrastructurederecharg/1796141973245.png)

-**--Accessibilité et paiement IRVE**

![1796142033128](image/Analysedel'infrastructurederecharg/1796142033128.png)
