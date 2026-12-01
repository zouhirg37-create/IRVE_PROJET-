on brief

Brief final — Où implanter les prochaines bornes de recharge électrique ?
Implantation stratégique de bornes de recharge pour véhicules électriques

En cours
Démarré le 1 déc.
Durée estimée
≈ 20 h
13 compétences
SG
Samia Ghazli
Travail individuel
À faire
2En cours
3Rendu
4Évalué
Énoncé du brief
Contexte du projet
Le développement du véhicule électrique entraîne une augmentation progressive des besoins en infrastructures de recharge. Pourtant, la répartition des bornes reste inégale selon les territoires et ne correspond pas toujours au niveau de demande potentiel.

Votre entreprise souhaite accélérer le déploiement de son réseau de bornes de recharge en France et doit identifier les communes dans lesquelles de nouvelles implantations seraient les plus pertinentes.

Pour l’aider à prendre une décision, vous disposez de plusieurs sources de données publiques portant notamment sur les infrastructures de recharge existantes, le parc de véhicules rechargeables et la population des communes.

Votre mission consiste à croiser et analyser ces informations afin d’identifier les territoires prioritaires, tout en tenant compte du niveau d’équipement actuel, de la demande potentielle et des limites des données disponibles.

Modalités pédagogiques
Le brief est réalisé individuellement.

Les apprenants disposent de trois jeux de données publics portant sur :

les infrastructures de recharge pour véhicules électriques ;
le parc de véhicules rechargeables par commune ;
la population des communes.
Les outils utilisés sont libres. Chaque apprenant peut choisir la combinaison qui lui semble la plus pertinente : Python, SQL, PostgreSQL, BigQuery, Power BI, Looker Studio, Excel ou toute autre solution adaptée.

L’objectif n’est pas d’évaluer la maîtrise d’un outil particulier. Le choix technique doit servir l’analyse. Ce qui est attendu avant tout est la capacité à comprendre les données, les croiser correctement, construire des indicateurs pertinents et formuler une recommandation argumentée.

Les apprenants devront commencer par explorer les différentes sources et identifier leur granularité, leurs périodes de référence, leurs clés de rapprochement et leurs éventuelles limites de qualité.

Une attention particulière devra notamment être portée au code commune INSEE, qui constitue la principale clé de croisement entre les différentes sources, ainsi qu’aux communes ou points de charge pour lesquels cette information est absente ou inexploitable.

L’analyse devra permettre d’étudier plusieurs dimensions du marché. À titre d’exemple, les indicateurs suivants pourront être utilisés :

nombre de points de charge par commune ;
nombre de véhicules rechargeables par commune ;
part des véhicules rechargeables dans le parc automobile ;
évolution du nombre de véhicules rechargeables dans le temps ;
nombre de véhicules rechargeables par point de charge ;
nombre de points de charge pour 1 000 habitants ;
nombre de véhicules rechargeables pour 1 000 habitants ;
puissance moyenne ou médiane des points de charge ;
part des points de charge rapides ou à forte puissance ;
caractéristiques de l’offre existante : accessibilité, paiement, horaires ou autres éléments jugés pertinents.
Avant de construire leurs indicateurs, les apprenants devront vérifier ce que représente chaque ligne et chaque variable des jeux de données afin d’éviter les doubles comptages ou les interprétations erronées.

Par exemple, pour mesurer le nombre de points de charge disponibles dans une commune, ils devront identifier la méthode de comptage la plus adaptée à la structure du fichier IRVE.

Ils devront également être attentifs à la granularité des données. Par exemple, le nombre de points de charge devra être déterminé à partir d’un identifiant pertinent plutôt qu’en additionnant automatiquement une colonne sans en avoir vérifié la signification.

À partir de leurs analyses, les apprenants devront construire une méthode permettant de comparer les communes. Ils pourront notamment proposer un score d’opportunité combinant plusieurs critères comme :

la demande potentielle ;
le niveau d’équipement actuel ;
la croissance du parc rechargeable ;
la population ;
les caractéristiques de l’infrastructure existante.
La méthode retenue est libre, mais elle devra être expliquée et justifiée.

L’analyse devra aboutir à une sélection argumentée de communes prioritaires pour le développement de nouvelles infrastructures de recharge.

Les apprenants devront également présenter les limites de leur recommandation. Les données disponibles permettent d’identifier des territoires présentant un potentiel d’implantation, mais ne suffisent pas à déterminer précisément un emplacement ou à garantir la rentabilité d’un investissement.

La restitution devra rester synthétique et orientée vers la prise de décision.

Modalités d'évaluation
L’évaluation porte sur la capacité de l’apprenant à répondre au besoin métier de manière autonome, pertinente et argumentée.
Les outils utilisés ne constituent pas un critère d’évaluation en eux-mêmes. L’apprenant est évalué sur la qualité de sa démarche, de ses analyses et de sa recommandation.
L’évaluation prendra notamment en compte :
- la compréhension du contexte et des enjeux liés à l’implantation de bornes de recharge ;
- la capacité à explorer, comprendre et croiser correctement plusieurs sources de données ;
- la prise en compte de la qualité des données, de leur granularité, de leurs périodes de référence et de leurs limites ;
- la pertinence des indicateurs construits pour comparer les territoires ;
- la capacité à analyser conjointement la demande potentielle, le niveau d’équipement existant et les caractéristiques des communes ;
- la cohérence et la justification de la méthode utilisée pour identifier les communes prioritaires ;
- la capacité à éviter les conclusions trop rapides, notamment lorsqu’un territoire présente simplement une population ou un volume de véhicules plus important ;
- la qualité de la visualisation et de la restitution des résultats ;
- la capacité à formuler des recommandations concrètes, argumentées et directement reliées aux résultats observés ;
- la capacité à identifier les limites de l’analyse et les données complémentaires qui seraient nécessaires avant une décision réelle d’investissement.
La restitution finale devra permettre de comprendre rapidement :
1. les principaux constats issus des données ;
2. la méthode utilisée pour comparer les communes ;
3. les territoires recommandés ;
4. les raisons justifiant ces choix ;
5. les limites de la recommandation.
Une présentation orale pourra compléter les livrables afin de permettre à l’apprenant de défendre ses choix méthodologiques et ses recommandations.
Critères de performance
La performance sera appréciée au regard des critères suivants :
- les différentes sources de données sont comprises et correctement exploitées ;
- les données sont croisées de manière cohérente, notamment à l’échelle communale ;
- les principales limites de qualité des données sont identifiées et prises en compte ;
- les indicateurs retenus permettent réellement de comparer les territoires et de répondre au besoin métier ;
- les calculs évitent les doubles comptages, les mauvaises agrégations et les comparaisons trompeuses ;
- l’analyse tient compte à la fois de la demande potentielle et du niveau d’équipement existant ;
- les grandes communes ne sont pas automatiquement considérées comme prioritaires sans mise en perspective par des ratios ou des indicateurs adaptés ;
- la méthode utilisée pour classer ou sélectionner les communes est compréhensible, cohérente et justifiée ;
- les résultats sont interprétés avec prudence et les liens observés ne sont pas présentés comme des causalités lorsqu’ils ne peuvent pas être démontrés ;
- les visualisations facilitent la compréhension des résultats et la comparaison des territoires ;
- la sélection finale des communes prioritaires est directement reliée aux analyses réalisées ;
- les recommandations sont concrètes, hiérarchisées et argumentées ;
- les limites de l’étude sont clairement explicitées ainsi que les données complémentaires qui seraient nécessaires avant une décision réelle d’investissement ;
- la restitution est synthétique, lisible et permet à un décideur de comprendre rapidement la recommandation finale.
Ressources
donnees_communes_INSEE.zip
données irve
Donnees vehicules immatricules
Livrables
4 à rendre
un support de restitution visuelle présentant les principaux indicateurs, analyses et recommandations : Power BI ou Looker Studio
un document de synthèse de 2 pages maximum présentant la méthode suivie, les principaux constats, les communes recommandées et les limites de l’analyse
les fichiers de travail nécessaires à la compréhension et à la reproductibilité de l’analyse : notebook Python, scripts SQL, requêtes BigQuery, fichier Power BI ou tout autre élément utilisé selon la solution choisie
une sélection finale de communes prioritaires, avec un maximum de 10 communes, accompagnée des indicateurs et arguments ayant conduit à leur sélection.
