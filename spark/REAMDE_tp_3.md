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

![Exécution Silver](images/tp_3/02_silver.py.jpg)

### Agrégation métier — Gold (`03_gold.py`)
Joint `lignes_commandes` et `produits`, calcule `chiffre_affaires` et `marge`, agrège par `categorie` et enregistre en Parquet dans `datalake/gold/ventes_par_categorie`.

```bash
docker compose exec spark /opt/spark/bin/spark-submit spark/03_gold.py
```

![Exécution Gold](images/tp_3/03_gold.py.jpg)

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

![CA par magasin](images/tp_3/06_gold_magasins.py.jpg)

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