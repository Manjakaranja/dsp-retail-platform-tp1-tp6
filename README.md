# Retail Data Platform — Retail Analytics

Ce projet est une **suite de TP** dont l'objectif est la mise en place complète d'un **dashboard web de suivi des ventes de Retail Analytics**, depuis la génération et l'entreposage des données jusqu'à leur exposition via une API REST et leur visualisation interactive.

---

## Parcours de la suite de TP

<a id="sommaire"></a>

| Étape | Contenu | Emplacement principal | Lien |
| :--- | :--- | :--- | :---: |
| **TP1 — Data Warehouse (OLTP → OLAP)** | Déploiement PostgreSQL via Docker (`retail_oltp` / `retail_dw`), génération des données, ingestion Python, modélisation en étoile (`staging`, `warehouse`), requêtes analytiques et création des vues du schéma `serving`. | `docker-compose.yml`, `init/`, `generate.py`, `ingest.py`, `sql/`, `images/tp_1/` | [Aller au TP1 ↓](#tp1) |
| **TP2 — Transformations avec dbt** | Modélisation et tests de qualité dans dbt (`stg_clients`, `stg_produits`, `ventes_enrichies`, `ventes_par_categorie`, `ventes_par_produit`, `quantites_valides`). | `retail_dw/` | [Aller au TP2 ↓](#tp2) |
| **TP3 — Data Lake avec PySpark** | Architecture médaillon (`bronze`, `silver`, `gold`), comparaison volumes/tailles et réconciliation Gold dbt vs PySpark. | `spark/`, `datalake/`, `images/tp_3/` | [Aller au TP3 ↓](#tp3) |
| **TP4 — Découvrir Flask et REST** | API REST simple en mémoire (CRUD produits et magasins, statuts HTTP). | `backend/app.py`, `images/tp_4/` | [Aller au TP4 ↓](#tp4) |
| **TP5 — API REST (`retail_dw`)** | API Flask + SQLAlchemy (port `5002`) exposant en lecture seule les vues `serving` avec requêtes SQL paramétrées, filtres et comparaison JSON vs DBeaver. | `backend/retail_api.py`, `images/tp_5/` | [Aller au TP5 ↓](#tp5) |
| **TP6 — Dashboard Web interactif** | Tableau de bord HTML / CSS / JavaScript / Chart.js servi sur `/dashboard` avec filtre par région, tableau des magasins et bouton d'actualisation. | `backend/templates/dashboard.html`, `images/tp_6/` | [Aller au TP6 ↓](#tp6) |

---

## Démarrage rapide (API & Dashboard)

1. Démarrer la base PostgreSQL :
   ```bash
   docker compose up -d
   ```
2. Installer les dépendances Python dans l'environnement virtuel :
   ```bash
   pip install -r requirements.txt
   ```
3. Lancer l'API et le dashboard :
   ```bash
   python backend/retail_api.py
   ```
4. Ouvrir dans le navigateur :
   * **API Health** : `http://127.0.0.1:5002/api/health`
   * **Dashboard** : `http://127.0.0.1:5002/dashboard`

---

## Arborescence du projet

```text
.
├── backend
│   ├── app.py
│   ├── retail_api.py
│   └── templates
│       └── dashboard.html
├── data
│   ├── clients.json
│   ├── magasins.csv
│   └── produits.csv
├── datalake
│   ├── bronze
│   │   ├── clients.json
│   │   ├── commandes.csv
│   │   ├── lignes_commandes.csv
│   │   ├── magasins.csv
│   │   └── produits.csv
│   ├── gold
│   │   ├── ventes_par_categorie
│   │   ├── ventes_par_magasin
│   │   └── ventes_par_produit
│   └── silver
│       ├── clients
│       ├── commandes
│       ├── lignes_commandes
│       ├── magasins
│       └── produits
├── docker-compose.yml
├── generate.py
├── images
│   ├── tp_1
│   ├── tp_3
│   ├── tp_4
│   ├── tp_5
│   └── tp_6
├── ingest.py
├── init
│   └── 01-init.sql
├── logs
│   └── dbt.log
├── README.md
├── requirements.txt
├── retail_dw
│   ├── dbt_project.yml
│   ├── models
│   │   ├── schema.yml
│   │   ├── sources.yml
│   │   ├── stg_clients.sql
│   │   ├── stg_produits.sql
│   │   ├── ventes_enrichies.sql
│   │   ├── ventes_par_categorie.sql
│   │   └── ventes_par_produit.sql
│   ├── README_tp_2.md
│   └── tests
│       └── quantites_valides.sql
├── spark
│   ├── 01_bronze.py
│   ├── 02_silver.py
│   ├── 03_gold.py
│   ├── 04_comparaison_volumes_tailles.py
│   ├── 05_gold_produits.py
│   ├── 06_gold_magasins.py
│   ├── 07_comparer_gold_dbt_py.py
│   ├── REAMDE_tp_3.md
│   └── test_spark.py
└── sql
    ├── 01-schema.sql
    ├── 02-chargement.sql
    ├── 03-analyses.sql
    └── 04-serving.sql
```

---

## Stack technique

* **Base de données & Conteneurisation** : PostgreSQL, Docker Compose
* **Transformation & Data Lake** : SQL, dbt, PySpark (`bronze` / `silver` / `gold`)
* **Backend & API** : Python, Flask, SQLAlchemy
* **Frontend & Data Visualization** : HTML, CSS (Flexbox / Grid), JavaScript (`fetch`), Chart.js


---

<a id="tp1"></a>

# TP1 — Data Warehouse Retail (`retail_dw`)

Mise en place d'un entrepôt de données décisionnel sous **PostgreSQL** et **Python** à partir d'une base transactionnelle simulée (`retail_oltp`), selon une architecture en 3 couches (`staging`, `warehouse`, `serving`).

## Structure du projet et exécution rapide

```text
retail-data-platform/
├── docker-compose.yml       # Conteneur PostgreSQL (retail_dw)
├── init/01-init.sql         # Initialisation de la base
├── generate.py              # Génération des données sources (2025-2026)
├── ingest.py                # Contrôles qualité et chargement en zone staging
├── sql/
│   ├── 01-schema.sql        # Création des schémas, dimensions et table de faits
│   ├── 02-chargement.sql    # Alimentation du modèle en étoile et contrôles
│   ├── 03-analyses.sql      # Requêtes analytiques KPI et OLAP (ROLLUP)
│   └── 04-serving.sql       # Vues SQL de la couche de restitution
├── images/                  # Captures d'écran DBeaver et schémas
└── README.md
```

**Ordre d'exécution :**
1. Démarrer l'instance PostgreSQL : `docker compose up -d`
2. Générer et ingérer les données sources en `staging` : `python generate.py && python ingest.py`
3. Exécuter séquentiellement dans DBeaver : `sql/01-schema.sql`, `sql/02-chargement.sql`, `sql/03-analyses.sql`, puis `sql/04-serving.sql`.

---

## 1. Séparation OLTP / OLAP

Isoler l'analytique du transactionnel évite que les lourdes requêtes d'analyse ne saturent le serveur et ne ralentissent l'enregistrement des ventes en magasin. Cette séparation empêche aussi les blocages entre lecture et écriture, adapte chaque base à son usage (écrire vite en production, analyser vite dans l'entrepôt) et permet de croiser plusieurs sources sans alourdir la base de production.

---

## 2. Exploration des données sources (`retail_oltp`)

![Requêtes exploratoires sur retail_oltp 1](images/tp_1/2_SQL_QUERIES_01.png)
![Requêtes exploratoires sur retail_oltp 2](images/tp_1/2_SQL_QUERIES_02.png)
![Requêtes exploratoires sur retail_oltp 3](images/tp_1/2_SQL_QUERIES_03.png)
![Requêtes exploratoires sur retail_oltp 4](images/tp_1/2_SQL_QUERIES_04.png)

### a. Clés et relations entre les cinq sources

* **Référentiels (1-N) :** `clients` (`client_id`) et `magasins` (`magasin_id`) alimentent `commandes` (`commande_id`), chaque commande étant rattachée à un seul client et un seul magasin.
* **Catalogue et détail (N-N résolue) :** `lignes_commandes` (`ligne_id`) relie les commandes (`commande_id`) aux `produits` (`produit_id`), décomposant chaque panier en 1 à 5 lignes d'articles.

### b. Types, valeurs manquantes et doublons

* **Types :** chaînes alphanumériques pour les IDs métier (`C...`, `M...`, `P...`) et libellés, entiers pour les IDs transactionnels et quantités, `DATE` pour la date de commande, et décimaux (`FLOAT`/`NUMERIC`) pour les prix et coûts.
* **Valeurs manquantes :** nulles sur ce jeu synthétique (toutes les colonnes sont peuplées par `generate.py`), bien qu'en production des attributs descriptifs (`marque`, `segment`) puissent être absents.
* **Doublons :** les clés primaires sont uniques par construction, mais un doublon fonctionnel existe dans `lignes_commandes` : le tirage aléatoire peut sélectionner deux fois le même `produit_id` au sein d'une même commande.

### c. Conservation du prix et du coût lors de la transaction

Figer `prix_unitaire` et `cout_unitaire` dans `lignes_commandes` au moment de l'achat protège l'historique financier : une future hausse de tarif ou renégociation fournisseur dans le catalogue ne modifiera pas rétroactivement le chiffre d'affaires ni la marge des ventes déjà réalisées.

---

## 3. Modélisation dimensionnelle

### 3.1. Grain, dimensions, clés et mesures

**a. Granularité : la ligne de commande**  
C'est le niveau le plus fin du système source (`lignes_commandes`) : il préserve l'accès au détail produit (catégories, meilleures ventes) tout en permettant de réagréger les données à n'importe quel échelon supérieur (commande, jour, magasin, année).

**b. Dimensions et hiérarchies**

* **`dim_date` :** Date complète $\rightarrow$ Mois $\rightarrow$ Trimestre $\rightarrow$ Année (plus `jour_semaine`, `weekend`).
* **`dim_produit` :** Produit $\rightarrow$ Sous-catégorie $\rightarrow$ Catégorie (axe complémentaire : `marque`).
* **`dim_client` :** Client $\rightarrow$ Ville (axe complémentaire : `segment`).
* **`dim_magasin` :** Magasin $\rightarrow$ Ville $\rightarrow$ Région.

**c. Clés métier vs clés de substitution**

* **Clé métier :** identifiant d'origine issu des sources (`client_id`, `produit_id`...), utile pour rapprocher les données en `staging`.
* **Clé de substitution :** entier technique généré par l'entrepôt (`client_key`, `date_key`...). Elle accélère les jointures, isole l'entrepôt des changements de format côté source et permet de gérer l'historisation.

**d. Classification des mesures**

* **Additives (sommables partout) :** `quantite`, `chiffre_affaires`, `cout_total`, `marge`.
* **Semi-additive :** `stock` (sommable par produit ou magasin, mais pas dans le temps — on prend un instantané ou une moyenne).
* **Non additives (non sommables) :** `prix_unitaire` et `taux_de_marge` (ratios à recalculer après agrégation des sommes).

### 3.2. Modèle en étoile retenu (`warehouse`)

* **Table de faits `fact_ventes` :** `vente_key` (PK), `ligne_id` (UNIQUE), `commande_id` (dimension dégénérée), `date_key` (FK), `client_key` (FK), `produit_key` (FK), `magasin_key` (FK), `quantite`, `chiffre_affaires`, `cout_total`, `marge`.
* **4 dimensions conformes reliées directement en étoile :** `dim_date`, `dim_client`, `dim_produit`, `dim_magasin`.

![Schéma en étoile](images/tp_1/3_2_Schema_STAR.jpeg)

### 3.3. Matrice BUS et dimensions conformes

![Matrice BUS des processus métier](images/tp_1/3_3_Matrice_BUS.png)

* **Ventes** (Date, Produit, Client, Magasin) : enregistre l'achat d'un produit par un client dans un magasin à une date donnée.
* **Stocks** (Date, Produit, Magasin) : mesure la quantité disponible d'un produit par magasin à un instant donné.
* **Achats** (Date, Produit, Magasin, Fournisseur) : trace le réapprovisionnement d'un produit auprès d'un fournisseur pour un magasin à une date donnée.
* **Retours** (Date, Produit, Client, Magasin) : enregistre le retour d'un produit par un client en magasin à une date donnée.

**Rôle des dimensions conformes :** partager exactement les mêmes tables de dimensions entre ces processus permet de croiser leurs indicateurs dans une même analyse (ex. comparer ventes, retours et stocks pour un produit et un magasin donnés).

### 3.4. Comparaison modèle en étoile vs modèle en flocon

**Modèle en flocon (3 tables) :**

* `dim_categorie` : `categorie_key` (PK), `categorie`
* `dim_sous_categorie` : `sous_categorie_key` (PK), `sous_categorie`, `categorie_key` (FK)
* `dim_produit` : `produit_key` (PK), `produit_id`, `nom`, `marque`, `sous_categorie_key` (FK)

![Schéma en flocon](images/tp_1/3_4_Schema_flocon.png)

**Comparaison :**

* **Jointures :** 1 seule en étoile (`fact_ventes` $\bowtie$ `dim_produit`), contre 3 en chaîne en flocon pour remonter à la catégorie.
* **Redondance :** présente en étoile (les noms de catégories sont répétés sur les 500 produits), supprimée en flocon (normalisation 3FN).
* **Simplicité d'analyse :** requêtes SQL plus courtes, plus lisibles et plus rapides en étoile.

**Choix :** on garde le **modèle en étoile** car sur 500 produits, la redondance est négligeable alors que le gain de simplicité et de performance des requêtes est immédiat.

---

## 4. Implémentation physique (`sql/01-schema.sql`)

![Création des schémas et tables dans retail_dw](images/tp_1/4_Implementation_physique.png)

* **a. Chargement des dimensions avant les faits :** `fact_ventes` possède des clés étrangères (`REFERENCES`) vers les 4 dimensions (`dim_date`, `dim_client`, `dim_produit`, `dim_magasin`). Les lignes parentes doivent déjà exister pour garantir l'intégrité référentielle et récupérer leurs clés de substitution (`*_key`) lors de l'insertion.
* **b. Contrainte `UNIQUE` sur `ligne_id` :** Elle assure l'unicité métier de chaque ligne de vente et bloque les doublons en cas de rechargement accidentel du pipeline.
* **c. Différence entre `staging`, `warehouse` et `serving` :** La zone `staging` reçoit les données brutes des sources avant transformation, `warehouse` stocke le modèle dimensionnel nettoyé en étoile (faits et dimensions), et `serving` expose les vues SQL agrégées prêtes pour la BI ou les requêtes métier.

---

## 5. Ingestion contrôlée en zone `staging` (`ingest.py`)

![Requête de vérification du nombre de lignes (commandes)](images/tp_1/5_count_1.png)
![Requête de vérification du nombre de lignes (lignes_commandes)](images/tp_1/5_count_2.png)
![Vérification des tables staging dans DBeaver](images/tp_1/5_Ingestion.png)

### Validation du contrôle d'unicité et volumes chargés

Un doublon temporaire a été injecté sur une copie de la source `clients` (`5 001` lignes au lieu de `5 000`, `Doublons : 1`) afin de vérifier le comportement du contrôle qualité avant chargement en zone `staging`.

- **Résultat observé :** L'assertion `assert sources[nom][cle].is_unique, nom` a immédiatement levé une `AssertionError: clients` et interrompu l'exécution du pipeline.
- **Impact :** Le chargement transactionnel (`with dw.begin()`) n'a pas été atteint, empêchant l'écriture de données corrompues dans `retail_dw.staging`.
- **Restauration et volumes :** Après suppression du doublon de test, les 5 sources (`commandes`, `lignes_commandes`, `produits`, `clients`, `magasins`) passent les contrôles et sont ingérées dans `staging` (`20 000` commandes et `59 722` lignes de commandes vérifiées).

```text
Traceback (most recent call last):
  File "/Users/manjakaranjatoson/Desktop/A_I/FORTUNEO_x_DIGITAL_SCHOOL/PROJET_DSP/datawarehouse/retail-data-platform/ingest.py", line 28, in <module>
    assert sources[nom][cle].is_unique, nom
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: clients
```
---

## 6. Chargement de l'entrepôt (`sql/02-chargement.sql`)

![Chargement de fact_ventes et contrôle des volumes](images/tp_1/6_2_Insert.png)

![Vérification de la marge](images/tp_1/6_2_Query_Count.png)

* **Volumes identiques et zéro orphelin :** Les `59 722` lignes de `staging.lignes_commandes` sont toutes transformées et rattachées à des clés valides dans les 4 dimensions, d'où une égalité stricte des volumes (`59 722` source = `59 722` cible) et `0` ligne orpheline.

* **Cohérence financière** : Le contrôle `chiffre_affaires - cout_total <> marge` retourne `0`, confirmant l'exactitude des mesures calculées lors de l'insertion.

* **Échec sur `UNIQUE` au 2e lancement :** Le script réinsère les mêmes `59 722` lignes ; PostgreSQL bloque alors la transaction car `ligne_id` porte une contrainte `UNIQUE` et existe déjà dans `warehouse.fact_ventes`.

---

## 7. Analyses décisionnelles, OLAP et couche de restitution

![Chiffre d'affaires annuel dans warehouse](images/tp_1/7_0.png)

### 7.1. Indicateurs clés et ventilations (`sql/03-analyses.sql`)

Sur l'ensemble de la période (2025–2026), l'entrepôt enregistre un **CA global de `140 538 248`** réparti sur **`20 000` commandes**, soit un **panier moyen de `7 026,91`**, une **marge globale de `49 970 295,64`** et un **taux de marge de `35,56 %`**.

- **KPI globaux, panier moyen et taux de marge :** fixe le niveau de référence financier (`140 538 248` de CA, `20 000` commandes, panier moyen de `7 026,91`, marge de `49 970 295,64` et taux de marge de `35,56 %`).  
  ![KPI globaux](images/tp_1/7_1_1.png)
- **Chiffre d'affaires par mois :** permet de repérer la saisonnalité d'un exercice à l'autre (par exemple `6 115 019` en janvier 2025 contre `5 889 557` en janvier 2026).  
  ![CA par mois](images/tp_1/7_1_2a.png)
- **Chiffre d'affaires par région :** les 5 régions sont très proches en volume, menées par **Nouvelle-Aquitaine** (`28 619 665`) et **Provence-Alpes-Côte d'Azur** (`28 276 956`), puis **Île-de-France** (`27 993 366`).  
  ![CA par région](images/tp_1/7_1_2b.png)
- **Chiffre d'affaires par catégorie :** **Électroménager** arrive en tête (`39 688 261`), suivi de **Téléphonie** (`37 927 659`), **Accessoires** (`33 109 095`) et **Informatique** (`29 813 233`).  
  ![CA par catégorie](images/tp_1/7_1_2c.png)
- **Top 10 produits les plus vendus (quantité) :** dominé par **Tablette 390** (`507` unités), **Lave-linge 253** (`485`) et **Smartphone 13** (`480`).  
  ![Top 10 produits](images/tp_1/7_1_3a.png)
- **Top 10 clients générant le plus de CA :** mené par **Anouk Boulanger** (`100 217`, Professionnel) et **Paulette Andre** (`99 251`, Particulier), avec une majorité de comptes Particulier dans le Top 10.  
  ![Top 10 clients](images/tp_1/7_1_3b.png)
- **Marge et classement des magasins par CA décroissant :** **Retail Bordeaux 9** est en tête (`7 521 818` de CA, `2 703 360,17` de marge), devant **Retail Marseille 20** (`7 427 117`) et **Retail Paris 6** (`7 315 922`).  
  ![Performance des magasins](images/tp_1/7_1_4.png)

### 7.2. Analyse hiérarchique OLAP avec `ROLLUP`

![Analyse hiérarchique ROLLUP](images/tp_1/7_2_Intro_OLAP.png)

- **Lignes détaillées (grain mois) :** toutes les dimensions temporelles sont renseignées (`annee`, `trimestre` et `mois` non nuls), par exemple `2025 | 1 | 1 -> 6 115 019`.
- **Sous-totaux trimestriels :** la colonne `mois` vaut `[NULL]`, ce qui agrège l'ensemble du trimestre concerné (par exemple `2025 | 1 | [NULL] -> 18 015 538`, soit le cumul des trois premiers mois de 2025).
- **Sous-totaux annuels :** `trimestre` et `mois` valent simultanément `[NULL]`, donnant le total par exercice (`73 652 904` en 2025 et `66 885 344` en 2026).
- **Total global :** la dernière ligne du tableau (ligne 34), où `annee`, `trimestre` et `mois` sont tous `[NULL]` (`[NULL] | [NULL] | [NULL] -> 140 538 248`), cumule l'intégralité du chiffre d'affaires sur les deux années.

### 7.3. Couche de restitution (`sql/04-serving.sql`)

Les six vues exposées dans le schéma `serving` stabilisent le contrat de lecture pour la BI ou une API, en centralisant les règles d'agrégation au-dessus de `warehouse.fact_ventes` :

- **`serving.kpi_global` :** synthèse unique des indicateurs globaux (`140 538 248` de CA, `90 567 952,36` de coût total, `49 970 295,64` de marge totale, `20 000` commandes, `4 905` clients, `179 043` unités vendues, panier moyen `7 026,91`).  
  ![Vue serving.kpi_global](images/tp_1/7_3_a_kpi.png)
- **`serving.ventes_mensuelles` :** série chronologique mensuelle avec CA et marge (ex. `6 115 019` de CA et `2 181 461,27` de marge en janvier 2025 ; `6 803 564` de CA et `2 405 933,28` de marge en juillet 2026).  
  ![Vue serving.ventes_mensuelles](images/tp_1/7_3_b_ventes_mens.png)
- **`serving.ventes_par_region` :** restitution agrégée par zone géographique avec commandes, quantités, CA, marge et taux de marge (en tête : Nouvelle-Aquitaine à `28 619 665` et `35,63 %`, suivie de Provence-Alpes-Côte d'Azur à `28 276 956` et `35,61 %`).  
  ![Vue serving.ventes_par_region](images/tp_1/7_3_c_ventes_reg.png)
- **`serving.ventes_par_categorie` :** restitution agrégée par famille de produits (Électroménager en tête à `39 688 261` et `37,36 %` de marge, devant Téléphonie à `37 927 659` et `35,8 %`).  
  ![Vue serving.ventes_par_categorie](images/tp_1/7_3_d_ventes_cat.png)
- **`serving.top_produits` :** top 10 des produits triés par quantité vendue puis CA, incluant sous-catégorie, marque et marge (en tête : Tablette 390 / Samsung avec `507` unités, `641 355` de CA et `289 410,81` de marge).  
  ![Vue serving.top_produits](images/tp_1/7_3_e_top_prod.png)
- **`serving.performance_magasins` :** suivi consolidé par magasin avec commandes, quantités, CA, marge et taux de marge (en tête : Retail Bordeaux 9 avec `7 521 818` de CA et `2 703 360,17` de marge, devant Retail Marseille 20 à `7 427 117`).  
  ![Vue serving.performance_magasins](images/tp_1/7_3_f_perfo_mag.png)

### 8. Captures annexes

![Docker](images/tp_1/Docker_01.png) 
![Docker](images/tp_1/Docker_02.png) 
![Docker](images/tp_1/Docker_03.png) 
![Tree](images/tp_1/Tree.png)



---

<a id="tp2"></a>

# TP2 - Projet dbt — Data Warehouse Retail (`retail_dw`)

Ce projet met en œuvre un pipeline de transformation ELT avec **dbt Core** (`dbt-core 1.12.8` & `dbt-postgres 1.11.0`) au-dessus de l'entrepôt de données local **PostgreSQL** (`retail_dw`).

---

## 1. Architecture du projet dbt (`retail_dw/`)

```text
retail_dw/
├── dbt_project.yml              # Configuration globale du projet dbt
├── models/
│   ├── sources.yml              # Déclaration des tables sources (schéma PostgreSQL staging)
│   ├── schema.yml               # Documentation et tests génériques (unique, not_null)
│   ├── stg_produits.sql         # Vue de nettoyage des produits (materialized='view')
│   ├── stg_clients.sql          # Vue de nettoyage des clients (materialized='view')
│   ├── ventes_enrichies.sql     # Table des ventes enrichies avec CA, coût et marge (materialized='table')
│   ├── ventes_par_categorie.sql # Table d'agrégation des ventes par catégorie (materialized='table')   
│   └── ventes_par_produit.sql   # Table d'agrégation des ventes par sous-catégorie (materialized='table')
└── tests/
    └── quantites_valides.sql    # Test métier vérifiant qu'aucune quantité n'est <= 0 ou NULL
```

### Chaîne de dépendances (DAG)

```text
staging.produits ─────────► stg_produits ───────┐
                                                ├──► ventes_enrichies ──► ventes_par_produit / ventes_par_categorie
staging.lignes_commandes ───────────────────────┘

staging.clients ──────────► stg_clients
```

---

## 2. Prérequis et activation de l'environnement

### Démarrer PostgreSQL (Docker)
Depuis la racine du dépôt (`retail-data-platform/`) :
```bash
docker compose up -d
docker compose ps
```

### Activer l'environnement Python et se placer dans le projet dbt
```bash
cd /Users/xxx/datawarehouse/retail-data-platform/retail_dw
source ../.venvDW/bin/activate
hash -r
```

### Vérifier la configuration dbt
```bash
dbt --version
dbt debug
```
* Vérifier que `DBT_PROFILES_DIR` pointe vers `~/.dbt_retail` (`profiles.yml` configuré sur `retail_dw`, schéma cible `dbt_retail`) et que `dbt debug` affiche **`All checks passed!`**.
* *(Optionnel — environnement dbt Core pur)* : si un adaptateur cloud (`dbt-state` ou `dbt-core-experimental-parser`) tente d'ouvrir une authentification navigateur, le retirer avec :
  ```bash
  python -m pip uninstall -y dbt-state dbt-core-experimental-parser
  ```

---

## 3. Workflow et commandes principales dbt

### Exécuter les transformations SQL (`dbt run`)
Construit les vues et tables dans le schéma PostgreSQL `dbt_retail` selon l'ordre du graphe de dépendances :
```bash
# Construire tous les modèles
dbt run

# Construire un modèle spécifique
dbt run --select ventes_par_produit

# Construire un modèle et tous ses parents en amont
dbt run --select +ventes_par_produit
```

### Exécuter les tests de qualité (`dbt test`)
Vérifie les tests génériques (`models/schema.yml`) et les tests singuliers métiers (`tests/quantites_valides.sql`) sur les objets matérialisés en base :
```bash
# Lancer tous les tests
dbt test

# Tester un modèle spécifique
dbt test --select stg_produits
```

### Exécuter le pipeline complet (`dbt build`)
Exécute dans l'ordre du DAG les **seeds**, **modèles**, **snapshots** et **tests** (bloque les modèles en aval si un test amont échoue) :
```bash
dbt build
```

---

## 4. Documentation et lignage (DAG)

dbt ne synchronise pas automatiquement les modifications : après toute mise à jour d'un fichier `.sql` ou `.yml` (ajout de descriptions de tables ou de colonnes dans `schema.yml`), régénérer le site statique :

```bash
# Générer manifest.json, catalog.json et index.html dans target/
dbt docs generate

# Lancer le serveur web local de documentation
dbt docs serve --port 8081
```

- Ouvrir **`http://localhost:8081`** dans le navigateur pour consulter le catalogue de colonnes, les descriptions et le graphe de lignage interactif.
- Arrêter le serveur local dans le terminal avec **`Ctrl + C`**.

### Aperçu de la documentation générée (`dbt docs`)

* **Page d'accueil et arborescence du projet (`retail_dw`)**  
  ![Accueil dbt docs](images/tp_2/tp2_1_docs_accueil.png)
* **Modèle `ventes_par_produit` (colonnes, description, tests et code SQL)**  
  ![Fiche ventes_par_produit](images/tp_2/tp2_2_docs_ventes_par_produit.png)
  ![Tests et dépendances ventes_par_produit](images/tp_2/tp2_3_docs_tests_dependances.png)
  ![Code SQL ventes_par_produit](images/tp_2/tp2_4_docs_code_sql.png)
* **Modèle `ventes_enrichies` et aperçu du lignage**  
  ![Fiche ventes_enrichies](images/tp_2/tp2_5_docs_ventes_enrichies_dag.png)
* **Modèle `ventes_par_categorie`**  
  ![Fiche ventes_par_categorie](images/tp_2/tp2_7_docs_ventes_par_categorie.png)
* **Graphe de lignage complet (DAG)**  
  ![Lineage Graph complet](images/tp_2/tp2_8_docs_lineage_complet.png)

---

## 5. Vérification dans PostgreSQL / DBeaver

Après exécution de `dbt run` ou `dbt build`, actualiser le schéma `dbt_retail` dans DBeaver (`F5`) et vérifier les objets générés :

```sql
SELECT * FROM dbt_retail.ventes_enrichies LIMIT 10;
SELECT * FROM dbt_retail.ventes_par_produit ORDER BY chiffre_affaires DESC;
```

* **Contenu de `dbt_retail.ventes_par_produit` (10 sous-catégories)**  
  ![DBeaver ventes_par_produit](images/tp_2/tp2_6_dbeaver_ventes_par_produit.png)

### Réconciliation `dbt_retail` vs `serving`

Comparaison directe par catégorie entre le modèle dbt (`dbt_retail.ventes_par_categorie`) et la vue de la couche de restitution du TP1 (`serving.ventes_par_categorie`) :

| Catégorie | Quantité dbt | Quantité serving | Écart Qte | CA dbt | CA serving | Écart CA |
| :--- | ---: | ---: | :---: | ---: | ---: | :---: |
| `Informatique` | 40 094 | 40 094 | `0` | 29 813 233 | 29 813 233 | `0` |
| `Téléphonie` | 48 278 | 48 278 | `0` | 37 927 659 | 37 927 659 | `0` |
| `Électroménager` | 47 126 | 47 126 | `0` | 39 688 261 | 39 688 261 | `0` |
| `Accessoires` | 43 545 | 43 545 | `0` | 33 109 095 | 33 109 095 | `0` |

* **Requête de contrôle dans DBeaver (écarts nuls sur les 4 catégories)**  
  ![Comparaison serving vs dbt](images/tp_2/tp2_9_dbeaver_comparaison_serving_dbt.png)

## 6. Différences entre une vue et une table

La différence fondamentale réside dans le stockage physique et le moment du calcul : une vue (VIEW) est une requête SQL virtuelle qui s'exécute à chaque lecture, alors qu'une table (TABLE) stocke physiquement les lignes calculées sur le disque.

Critères de comparaison

- Stockage : Une vue n'occupe aucun espace disque propre (elle ne contient que sa définition SQL). Une table écrit et conserve réellement les données en base, ce qui permet d'y ajouter des index ou des contraintes.

- Fraîcheur des données : Une vue affiche toujours les données à jour des tables sources au moment exact où on l'interroge. Une table contient une photographie figée au moment de sa dernière génération (par exemple lors du dernier dbt run).

- Performance de lecture : Une vue peut être plus lente à consulter si sa requête sous-jacente effectue des jointures complexes ou de lourdes agrégations à chaque appel. Une table offre des lectures très rapides puisque les calculs sont déjà effectués et stockés.

- Coût de création : Créer ou mettre à jour une vue est quasi instantané. Créer ou reconstruire une table prend plus de temps et de ressources processeur/disque.





### DEBUG :

Voici le récapitulatif complet et structuré des solutions qui ont permis de débloquer mon environnement `dbt` et d'initialiser ton projet `retail_dw` (avait un dbt 2.0.9 pour un autre projet avec un pointeur vers ~/.dbt_retail/`)

### 1. Alignement des versions et compatibilité Python

* **Environnement virtuel sous Python 3.12 (`.venvDW`) :** éviter Python 3.14 pour éliminer les erreurs de sérialisation `mashumaro` liées à `dbt-core`.
* **Versions compatibles dans `requirements.txt` :**
```text
dbt-core==1.12.8
dbt-postgres>=1.11.0,<1.12.0

```


*(Résultat : `dbt-core 1.12.8` associé à `dbt-postgres 1.11.0`, la dernière version publiée pour l'adaptateur PostgreSQL).*

### 2. Nettoyage du cache de commandes du shell

* **`hash -r` :** vide la table de hachage interne de `zsh` après l'installation dans `.venvDW` pour que `dbt --version` pointe bien vers `.venvDW/bin/dbt` (`1.12.8`) au lieu de l'ancien binaire global `dbt 2.0.9`.

### 3. Suppression des redirections vers l'ancien projet DuckDB

* **Suppression de `DBT_PROJECT_DIR` dans la session et dans `~/.zshrc` :**
```bash
unset DBT_PROJECT_DIR
sed -i '' '/DBT_PROJECT_DIR/d' ~/.zshrc

```


Cela empêche `dbt` de pointer vers l'ancien dossier `DBT-TEST-DUCKDB/dbt_test_duckdb/dbt_project.yml` et de chercher le profil `dbt_test_duckdb`.
* **Isolation du dossier de profils (`DBT_PROFILES_DIR`) :** utilisation de `~/.dbt_retail/profiles.yml` avec le profil `retail_dbt` configuré sur PostgreSQL (`localhost:5432`, base `retail_dw`, schéma `dbt_retail`).

### 4. Initialisation propre du projet `retail_dw`

* **`dbt init retail_dw` :** une fois `DBT_PROJECT_DIR` supprimé et depuis la racine `retail-data-platform/`, `dbt init retail_dw` génère l'arborescence complète (`retail_dw/dbt_project.yml`, `models/`, `tests/`, `macros/`, `seeds/`, `snapshots/`, `analyses/`) et valide la connexion via `dbt debug` (`All checks passed!`).



#### Pour retravailler sur un autre projet dbt : 

cd /Users/xxx/DBT-TEST-DUCKDB/dbt_test_duckdb

dbt debug --profiles-dir /Users/xxx/DBT-TEST-DUCKDB


---

<a id="tp3"></a>

# TP3 — Data Lake avec Apache Spark et Parquet (`retail-data-platform`)

Ce TP met en place un pipeline Data Lake local en trois couches (**Bronze → Silver → Gold**) avec **PySpark 3.5.8** exécuté via **Docker** (`spark:3.5.8-python3`) et le format **Parquet**.

---

## 1. Architecture du projet

```text
retail-data-platform/
├── docker-compose.yml               # Services postgres et spark (retail-spark)
├── datalake/
│   ├── bronze/                      # Données brutes (CSV / JSON)
│   │   ├── commandes.csv
│   │   ├── lignes_commandes.csv
│   │   ├── magasins.csv
│   │   ├── produits.csv
│   │   └── clients.json
│   ├── silver/                      # Données nettoyées, typées et dédupliquées (Parquet Snappy)
│   │   ├── clients/
│   │   ├── commandes/
│   │   ├── lignes_commandes/
│   │   ├── magasins/
│   │   └── produits/
│   └── gold/                        # Agrégations métiers (Parquet Snappy)
│       ├── ventes_par_categorie/
│       ├── ventes_par_magasin/
│       └── ventes_par_produit/
├── images/
│   └── tp_3/                        # Captures d'écran du TP3
├── retail_dw/                       # Projet dbt (TP2)
└── spark/
    ├── test_spark.py                # Vérification du conteneur Spark
    ├── 01_bronze.py                 # Acquisition Bronze depuis data/ et retail_oltp
    ├── 02_silver.py                 # Nettoyage, typage et écriture Parquet
    ├── 03_gold.py                   # Agrégation Gold par catégorie
    ├── 04_comparaison_volumes_tailles.py  # Comparaison volumes/tailles Bronze vs Silver
    ├── 05_gold_produits.py          # CA par produit et Top 10
    ├── 06_gold_magasins.py          # Extension : CA par magasin
    └── 07_comparer_gold_dbt_py.py   # Réconciliation Gold Spark vs dbt_retail
```

![Arborescence datalake](images/tp_3/tree_datalake.png)

---

## 2. Environnement Docker & test Spark

Ajout du service `spark` dans `docker-compose.yml` :

```yaml
  spark:
    image: spark:3.5.8-python3
    container_name: retail-spark
    working_dir: /app
    volumes:
      - ./spark:/app/spark
      - ./datalake:/app/datalake
    command: ["sleep", "infinity"]
```

Démarrage et test depuis la racine `retail-data-platform/` :

```bash
docker compose up -d spark
docker compose ps
docker compose exec spark /opt/spark/bin/spark-submit spark/test_spark.py
```

![Test Spark](images/tp_3/test_spark.png)

---

## 3. Pipeline Bronze → Silver → Gold

### Acquisition Bronze (`01_bronze.py`)
Copie `produits.csv`, `clients.json` et `magasins.csv` depuis `data/`, puis exporte `commandes` et `lignes_commandes` depuis PostgreSQL (`retail_oltp`) vers `datalake/bronze/`.

```bash
python spark/01_bronze.py
```

![Acquisition Bronze](images/tp_3/01_bronze.py.png)

### Nettoyage & conversion Parquet — Silver (`02_silver.py`)
Supprime les clés nulles/dupliquées, caste `prix_unitaire` et `cout_unitaire` en `decimal(18,2)`, filtre les valeurs négatives/nulles sur `lignes_commandes` et écrit en Parquet dans `datalake/silver/`.

```bash
docker compose exec spark /opt/spark/bin/spark-submit spark/02_silver.py
```

![Exécution Silver](images/tp_3/02_silver.py.png)

### Agrégation métier — Gold (`03_gold.py`)
Joint `lignes_commandes` et `produits`, calcule `chiffre_affaires` et `marge`, agrège par `categorie` et enregistre en Parquet dans `datalake/gold/ventes_par_categorie`.

```bash
docker compose exec spark /opt/spark/bin/spark-submit spark/03_gold.py
```

![Exécution Gold](images/tp_3/03_gold.py.png)

* **Interprétation :** `Électroménager` arrive en tête du chiffre d'affaires (`39 688 261,00`), suivi de `Téléphonie` (`37 927 659,00`), `Accessoires` (`33 109 095,00`) et `Informatique` (`29 813 233,00`). `Téléphonie` vend légèrement plus d'unités (`48 278` contre `47 126`), mais `Électroménager` dégage davantage de CA et de marge (`14 828 973,14`).

---

## 4. Analyses demandées

### Comparaison Bronze vs Silver (volumes et tailles disque)
```bash
docker compose exec spark /opt/spark/bin/spark-submit spark/04_comparaison_volumes_tailles.py
```

| Table | Bronze (lignes) | Silver (lignes) | Bronze (Ko) | Silver (Ko) |
| :--- | ---: | ---: | ---: | ---: |
| `produits` | 500 | 500 | 28,53 | 12,02 |
| `clients` | 5 000 | 5 000 | 574,95 | 78,78 |
| `magasins` | 20 | 20 | 0,98 | 1,72 |
| `commandes` | 20 000 | 20 000 | 555,61 | 174,66 |
| `lignes_commandes` | 59 722 | 59 722 | 1 773,11 | 644,68 |

![Comparaison Bronze Silver](images/tp_3/04_comparaison_volumes_tailles.py.png)

* **Interprétation :** Les effectifs de lignes sont identiques entre Bronze et Silver (aucune ligne filtrée ou dupliquée sur ces fichiers). Le passage en Parquet (compression Snappy) réduit nettement l'empreinte disque sur les tables denses (`clients` divisé par ~7,3 et `lignes_commandes` réduit d'environ 64 %), tandis que `magasins` (20 lignes) augmente légèrement (`0,98 Ko` → `1,72 Ko`) en raison des métadonnées/schéma Parquet.

### CA par produit et Top 10 (`05_gold_produits.py`)
```bash
docker compose exec spark /opt/spark/bin/spark-submit spark/05_gold_produits.py
```

![Top 10 produits](images/tp_3/05_gold_produits.py.png)

* **Interprétation :** **`P0390` — Tablette 390** (`Téléphonie`) occupe la première place du Top 10 avec `507` unités vendues, `641 355,00` de CA et `289 410,81` de marge, devant `P0277` (*Réfrigérateur 277*, `598 101,00` de CA) et `P0013` (*Lave-linge 13*, `597 024,00` de CA). On retrouve dans ce Top 10 les quatre catégories principales, avec une forte présence de l'électroménager et de la téléphonie.

### Extension : CA par magasin (`06_gold_magasins.py`)
Jointure `lignes_commandes` × `commandes` × `magasins` :

```bash
docker compose exec spark /opt/spark/bin/spark-submit spark/06_gold_magasins.py
```

![CA par magasin](images/tp_3/06_gold_magasins.py.png)

* **Interprétation :** **`M009` — Retail Bordeaux 9** est en tête (`7 521 818,00` de CA et `2 703 360,17` de marge), suivi de `M020` — *Retail Marseille 20* (`7 427 117,00`) et `M006` — *Retail Paris 6* (`7 315 922,00`). Les performances sont relativement équilibrées entre les magasins et les régions.

---

## 5. Réconciliation Gold Spark vs dbt (`07_comparer_gold_dbt_py.py`)

Comparaison entre `datalake/gold/ventes_par_categorie` et `dbt_retail.ventes_enrichies` (`retail_dw`) via `pandas` + `pyarrow` + `sqlalchemy` :

```bash
python spark/07_comparer_gold_dbt_py.py
```

| Catégorie | Quantité Gold | Quantité dbt | CA Gold | CA dbt | Marge Gold | Marge dbt | Écarts (Qte / CA / Marge) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| `Accessoires` | 43 545 | 43 545 | 33 109 095,00 | 33 109 095,00 | 11 496 829,82 | 11 496 829,82 | `0.0 / 0.0 / 0.0` |
| `Informatique` | 40 094 | 40 094 | 29 813 233,00 | 29 813 233,00 | 10 066 272,17 | 10 066 272,17 | `0.0 / 0.0 / 0.0` |
| `Téléphonie` | 48 278 | 48 278 | 37 927 659,00 | 37 927 659,00 | 13 578 220,51 | 13 578 220,51 | `0.0 / 0.0 / -0.0` |
| `Électroménager` | 47 126 | 47 126 | 39 688 261,00 | 39 688 261,00 | 14 828 973,14 | 14 828 973,14 | `0.0 / 0.0 / -0.0` |

![Réconciliation Gold vs dbt](images/tp_3/07_comparer_gold_dbt_py.py.png)

* **Interprétation :** Les quantités, chiffres d'affaires et marges coïncident exactement entre la couche Gold Spark et la table `dbt_retail.ventes_enrichies` sur les quatre catégories (`0.0` d'écart ; `-0.0` est uniquement un zéro flottant signé sans écart réel), ce qui valide la cohérence des deux pipelines.

---

## 6. Extension facultative HDFS

Aucun déploiement Hadoop supplémentaire n'est exigé pour ce TP. Si un cluster HDFS existe déjà, déposer les fichiers Bronze avec :

```bash
hdfs dfs -mkdir -p /retail/bronze
hdfs dfs -put datalake/bronze/* /retail/bronze/
hdfs dfs -ls /retail/bronze
```

---

<a id="tp4"></a>

# TP4 — Découvrir Flask et REST

Ce TP implémente une API REST simple en **Flask** avec stockage **en mémoire** (indépendant de PostgreSQL), incluant la gestion CRUD des produits (avec validation d'un prix strictement positif) et l'ajout de la ressource `magasins` (`id`, `nom`, `ville`)[cite: 19, 21].

---

## 1. Mise en place et lancement du serveur

Installation de Flask et création du dossier `backend/` depuis la racine du projet :

```bash
python -m pip install flask
mkdir -p backend
```

### Point d'attention sur le port (macOS)
Sur macOS, le port `5000` peut être occupé par **AirPlay Receiver** (réponse `HTTP/1.1 403 Forbidden` avec `Server: AirTunes/...`). L'application `backend/app.py` a donc été lancée sur le port **`5001`** (`app.run(port=5001)`)[cite: 27].

Démarrage du serveur :

```bash
python backend/app.py
```

![Démarrage et logs Flask](images/tp_4/tp4_app.png)[cite: 27]

---

## 2. Routes et règles métier implémentées (`backend/app.py`)

* **Produits (`/api/produits`)**
  * `GET /api/produits` (`200`) : liste des produits en mémoire.
  * `GET /api/produits/<int:id>` (`200` ou `404`) : détail d'un produit ou `{"error": "Produit introuvable"}`.
  * `POST /api/produits` (`201` ou `400`) : création d'un produit ; vérifie la présence de `nom` et `prix` ainsi qu'un prix numérique strictement positif (`> 0`).
  * `PUT /api/produits/<int:id>` (`200`, `400` ou `404`) : mise à jour d'un produit existant avec les mêmes contrôles de champs et de prix.
  * `DELETE /api/produits/<int:id>` (`204` ou `404`) : suppression d'un produit en mémoire.
* **Magasins (`/api/magasins`)**
  * `GET /api/magasins` (`200`) : liste des magasins (`id`, `nom`, `ville`).
  * `GET /api/magasins/<int:id>` (`200` ou `404`) : détail d'un magasin.
  * `POST /api/magasins` (`201` ou `400`) : ajout d'un magasin (`nom` et `ville` obligatoires).
  * `PUT /api/magasins/<int:id>` (`200`, `400` ou `404`) : modification d'un magasin.
  * `DELETE /api/magasins/<int:id>` (`204` ou `404`) : suppression d'un magasin[cite: 20, 21].

---

## 3. Tests des requêtes et statuts HTTP

Exécution des tests avec `curl -i` sur `http://localhost:5001` :

```bash
curl -i http://localhost:5001/api/produits
curl -i http://localhost:5001/api/magasins

curl -i -X POST http://localhost:5001/api/produits \
  -H "Content-Type: application/json" \
  -d '{"nom":"Ecran","prix":250}'

curl -i -X POST http://localhost:5001/api/magasins \
  -H "Content-Type: application/json" \
  -d '{"nom":"Retail Bordeaux 9","ville":"Bordeaux"}'

curl -i -X PUT http://localhost:5001/api/produits/1 \
  -H "Content-Type: application/json" \
  -d '{"nom":"PC","prix":900}'

curl -i -X DELETE http://localhost:5001/api/produits/1

curl -i http://localhost:5001/api/produits/999

curl -i -X POST http://localhost:5001/api/produits \
  -H "Content-Type: application/json" \
  -d '{"nom":"Ecran"}'

curl -i -X POST http://localhost:5001/api/produits \
  -H "Content-Type: application/json" \
  -d '{"nom":"Ecran","prix":-10}'
```

![Tests curl partie 1](images/tp_4/tp4_test1.png)[cite: 26]

![Tests curl partie 2](images/tp_4/tp4_test2.png)[cite: 25]

### Résultats et interprétation
* **Statuts HTTP conformes :** `200 OK` sur les `GET` et `PUT`, `201 CREATED` sur les `POST` valides, `204 NO CONTENT` sur le `DELETE`, `404 NOT FOUND` sur l'identifiant inexistant (`999`), et `400 BAD REQUEST` sur le corps incomplet (prix manquant) ou le prix négatif (`-10`)[cite: 21, 25, 26, 27].
* **Persistance en mémoire :** les listes `produits` et `magasins` résidant uniquement dans la mémoire vive du processus Python, tout arrêt (`Ctrl + C`) et redémarrage du serveur réinitialise les données à leur état initial[cite: 19, 21, 27].


---

<a id="tp5"></a>

# TP5 — API REST connectée au Data Warehouse (`retail_dw`)

Ce TP expose les vues analytiques du schéma **`serving`** de PostgreSQL (`retail_dw`) en lecture seule via **Flask** et **SQLAlchemy**, avec requêtes SQL paramétrées, filtres dynamiques et comparaison des sorties JSON avec DBeaver.

---

## 1. Fichiers et ressources utilisés

| Fichier / Ressource | Rôle dans le TP5 |
| :--- | :--- |
| **`backend/retail_api.py`** | Application Flask principale exposant les routes REST en lecture seule sur le port `5002`. Gère la connexion PostgreSQL via SQLAlchemy (`create_engine`), l'exécution de requêtes paramétrées (`text()`), les filtres (`region`, `categorie`, `ville`), la validation de `limit` (entre `1` et `10`) et le test de santé `/api/health`. |
| **Base PostgreSQL `retail_dw`** (port `5432`, via Docker) | Entrepôt de données contenant le schéma **`serving`**, interrogé par l'API. Les vues existantes sont lues telles quelles sans modification. |
| **DBeaver** | Client SQL utilisé pour inspecter les colonnes réelles des vues `serving` et exécuter les requêtes de contrôle afin de comparer les résultats tabulaires avec les réponses JSON de l'API. |
| **`images/tp_5/`** | Dossier regroupant les captures d'écran de validation : réponses JSON de l'API dans le navigateur (`tp5_2*.png` / `.png`) et résultats équivalents dans DBeaver (`tp5_3*_db.png`). |
| **`README.md`** | Documentation du TP5 récapitulant l'architecture, les endpoints, les tests et la comparaison API vs DBeaver. |

---

## 2. Architecture et vues exposées (`serving`)

L'API tourne sur le port **`5002`** (`http://127.0.0.1:5002`) afin d'éviter les conflits de ports sur macOS (AirPlay Receiver sur le port `5000`), et s'aligne sur les colonnes réelles des vues existantes dans `serving` :

* **`serving.kpi_global`** : `chiffre_affaires`, `cout_total`, `marge_totale`, `nombre_commandes`, `nombre_clients`, `quantite_vendue`, `panier_moyen`
* **`serving.ventes_par_region`** : `region`, `nombre_commandes`, `quantite_vendue`, `chiffre_affaires`, `marge`, `taux_marge_pct`
* **`serving.ventes_par_categorie`** : `categorie`, `nombre_commandes`, `quantite_vendue`, `chiffre_affaires`, `marge`, `taux_marge_pct`
* **`serving.top_produits`** : `produit_id`, `nom`, `categorie`, `sous_categorie`, `marque`, `quantite_vendue`, `chiffre_affaires`, `marge`
* **`serving.performance_magasins`** : `magasin_id`, `nom`, `ville`, `region`, `nombre_commandes`, `quantite_vendue`, `chiffre_affaires`, `marge`, `taux_marge_pct`

---

## 3. Lancement et endpoints implémentés

```bash
python backend/retail_api.py
```

| Endpoint | Méthode | Paramètres | Description |
| :--- | :---: | :--- | :--- |
| `/` | `GET` | — | Message d'accueil de l'API |
| `/api/health` | `GET` | — | Test de connexion PostgreSQL (`SELECT 1`) |
| `/api/kpi` | `GET` | — | Indicateurs globaux (`serving.kpi_global`) |
| `/api/ventes/regions` | `GET` | `?region=...` | CA et marge par région (tri `chiffre_affaires DESC`) |
| `/api/ventes/categories` | `GET` | `?categorie=...` | CA et marge par catégorie |
| `/api/produits/top` | `GET` | `?categorie=...&limit=1..10` | Top produits (`limit` borné entre `1` et `10`, erreur `400` sinon) |
| `/api/magasins/performance` | `GET` | `?ville=...` | Performance des magasins (tri `chiffre_affaires DESC`) |

* **Sécurité SQL :** tous les filtres (`region`, `categorie`, `ville`, `limit`) utilisent des paramètres liés SQLAlchemy (`:param`), sans aucune concaténation directe des valeurs saisies.

---

## 4. Tests des endpoints et comparaison API JSON vs DBeaver

Les résultats retournés par Flask correspondent exactement aux requêtes SQL exécutées dans DBeaver (les montants `NUMERIC` PostgreSQL sont sérialisés en chaînes JSON par Flask, sans altération de valeur).

### Tableau récapitulatif

| Endpoint API | Vue DBeaver | Valeurs vérifiées (identiques) |
| :--- | :--- | :--- |
| `/api/health` | `SELECT 1` | `{"status": "OK"}` |
| `/api/kpi` | `serving.kpi_global` | CA `140538248.00`, marge `49970295.64`, `20000` commandes, `4905` clients, `179043` unités, panier `7026.91` |
| `/api/ventes/regions` | `serving.ventes_par_region` | 5 régions ; 1re `Nouvelle-Aquitaine` (`28619665.00`) ; 5e `Hauts-de-France` (`27710853.00`) |
| `/api/ventes/categories` | `serving.ventes_par_categorie` | `Électroménager` (`39688261.00`), `Téléphonie` (`37927659.00`), `Accessoires` (`33109095.00`), `Informatique` (`29813233.00`) |
| `/api/produits/top` | `serving.top_produits` | 1er `P0390` (*Tablette 390*, `507` unités, CA `641355.00`) ; 10e `P0393` (*Écran 393*, `441` unités) |
| `/api/magasins/performance` | `serving.performance_magasins` | 20 magasins ; 1er `M009` (*Retail Bordeaux 9*, `7521818.00`) ; 20e `M003` (*Retail Lille 3*, `6674930.00`) |

### Détail visuel (API vs DBeaver)

#### `/api/health`
![Health check](images/tp_5/tp5_2health.png)

#### `/api/kpi` vs `serving.kpi_global`
![API KPI](images/tp_5/tp5_2kpi.png)

![DBeaver KPI](images/tp_5/tp5_3kpi_db.png)

#### `/api/ventes/regions` vs `serving.ventes_par_region`
Le test filtré sur `?region=Occitanie` renvoie `[]` car la région **Occitanie** n'est pas présente dans la vue `serving.ventes_par_region`. En appelant l'endpoint sans filtre (`/api/ventes/regions`), les 5 régions présentes (`Nouvelle-Aquitaine`, `Provence-Alpes-Côte d'Azur`, `Île-de-France`, `Auvergne-Rhône-Alpes`, `Hauts-de-France`) sont bien retournées avec les mêmes valeurs que dans DBeaver.

![API régions Occitanie](images/tp_5/tp5_2region.png)

![DBeaver régions](images/tp_5/tp5_3region_db.png)

#### `/api/ventes/categories` vs `serving.ventes_par_categorie`

![API catégories](images/tp_5/tp5_2categorie.png)

![DBeaver catégories](images/tp_5/tp5_3categorie_db.png)

#### `/api/produits/top` vs `serving.top_produits`

![API top produits 1](images/tp_5/tp5_2produit1.png)

![API top produits 2](images/tp_5/tp5_2produit2.png)

![DBeaver top produits](images/tp_5/tp5_3produit_db.png)

#### `/api/magasins/performance` vs `serving.performance_magasins`

![API magasins 1](images/tp_5/tp5_2perfo1.png)

![API magasins 2](images/tp_5/tp5_2perfo2.png)

![API magasins 3](images/tp_5/tp5_2perfo3.png)

![API magasins 4](images/tp_5/tp5_2perfo4.png)

![API magasins 5](images/tp_5/tp5_2perfo5.png)

![DBeaver magasins](images/tp_5/tp5_3perfo_db.png)


---


<a id="tp6"></a>

# TP6 — Dashboard Web interactif (`retail_dw`)

Ce TP met en place un tableau de bord web léger (**HTML / CSS / JavaScript / Chart.js**) servi par l'application Flask du TP5 (`backend/retail_api.py`), permettant de visualiser en temps réel les indicateurs du schéma **`serving`** de PostgreSQL (`retail_dw`), avec filtrage dynamique par région, tableau détaillé des magasins et bouton d'actualisation.

---

## 1. Fichiers et ressources utilisés

| Fichier / Ressource | Rôle dans le TP6 |
| :--- | :--- |
| **`backend/retail_api.py`** | Serveur Flask (port `5002`) exposant les endpoints JSON (`/api/kpi`, `/api/ventes/regions`, `/api/ventes/categories`, `/api/produits/top`, `/api/magasins/performance`) ainsi que la route `/dashboard` qui sert la page HTML via `render_template("dashboard.html")`. |
| **`backend/templates/dashboard.html`** | Interface web complète (structure HTML, mise en page CSS Flexbox/Grid, appels `fetch()` vers l'API, graphiques Chart.js et tableau des magasins). |
| **Chart.js (CDN)** | Bibliothèque JavaScript utilisée pour générer et redessiner dynamiquement les 4 graphiques (`bar` et `doughnut`). |
| **`images/tp_6/`** | Dossier regroupant les captures d'écran de validation du dashboard (vue globale, menu déroulant des régions et vues filtrées pour chacune des 5 régions). |
| **`README.md`** | Documentation du TP6. |

---

## 2. Lancement

1. Vérifier que la base PostgreSQL `retail_dw` est démarrée.
2. Lancer le serveur Flask :
   ```bash
   python backend/retail_api.py
   ```
3. Ouvrir le dashboard dans le navigateur :
   ```text
   [http://127.0.0.1:5002/dashboard](http://127.0.0.1:5002/dashboard)
   ```

---

## 3. Fonctionnalités implémentées

* **En-tête avec contrôles (Flexbox)** : titre `Retail Analytics` aligné avec la liste déroulante `#regionFilter` (alimentée dynamiquement depuis `/api/ventes/regions`) et le bouton `Actualiser` (`#refreshBtn`).
* **Cartes KPI globales** : chiffre d'affaires (`140 538 248,00 €`), marge totale (`49 970 295,64 €`), nombre de commandes (`20 000`) et panier moyen (`7 026,91 €`). Les valeurs restent calculées sur l'ensemble du réseau.
* **4 graphiques Chart.js dynamiques** :
  * **Catégories** (barres) : `chiffre_affaires` par catégorie.
  * **Régions** (doughnut) : `chiffre_affaires` des régions affichées (filtré selon la sélection).
  * **Top produits** (barres) : `quantite_vendue` des 10 premiers produits.
  * **Magasins** (barres) : `chiffre_affaires` des magasins affichés (filtré selon la sélection).
  * *Mise à jour propre* : chaque graphique existant est détruit (`destroy()`) avant d'être redessiné lors d'un filtrage ou d'une actualisation.
* **Tableau des magasins** : affiche `Magasin`, `Ville`, `Région`, `Commandes`, `Quantité`, `CA`, `Marge` et `Taux marge`, avec alignement à droite des colonnes numériques (`.num`) et formatage français (`euro()` et `ent()`).

---

## 4. Résultats visuels

### Menu déroulant des régions
Liste alimentée dynamiquement avec `Toutes les régions` et les 5 régions présentes dans `serving.ventes_par_region`.

![Menu déroulant des régions](images/tp_6/tp6_7_regionderoulant.png)

### Vue globale — Toutes les régions
Affiche les 4 KPI globaux, les 4 graphiques et le tableau des 20 magasins classés par chiffre d'affaires décroissant.

![Dashboard toutes les régions](images/tp_6/tp6_1_toutereg.png)
### Vues filtrées par région

| Région sélectionnée | Magasins affichés (4 par région) | Capture |
| :--- | :--- | :--- |
| **Nouvelle-Aquitaine** | Bordeaux (`Retail Bordeaux 9`, `19`, `14`, `4`) | ![Nouvelle-Aquitaine](images/tp_6/tp6_2_naquitaine.png) |
| **Provence-Alpes-Côte d'Azur** | Marseille (`Retail Marseille 20`, `15`, `5`, `10`) | ![Provence-Alpes-Côte d'Azur](images/tp_6/tp6_3_paca.png) |
| **Île-de-France** | Paris (`Retail Paris 6`, `1`, `16`, `11`) | ![Île-de-France](images/tp_6/tp6_4_idf.png) |
| **Auvergne-Rhône-Alpes** | Lyon (`Retail Lyon 2`, `17`, `7`, `12`) | ![Auvergne-Rhône-Alpes](images/tp_6/tp6_5_auvrnhonealpe.png) |
| **Hauts-de-France** | Lille (`Retail Lille 8`, `13`, `18`, `3`) | ![Hauts-de-France](images/tp_6/tp6_6_hdf.png) |