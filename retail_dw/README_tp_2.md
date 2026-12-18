# Projet dbt — Data Warehouse Retail (`retail_dw`)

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

* Ouvrir **`http://localhost:8081`** dans le navigateur pour consulter le catalogue de colonnes, les descriptions et le graphe de lignage interactif.
* Arrêter le serveur local dans le terminal avec **`Ctrl + C`**.

---

## 5. Vérification dans PostgreSQL / DBeaver

Après exécution de `dbt run` ou `dbt build`, actualiser le schéma `dbt_retail` dans DBeaver (`F5`) et vérifier les objets générés :
```sql
SELECT * FROM dbt_retail.ventes_enrichies LIMIT 10;
SELECT * FROM dbt_retail.ventes_par_produit ORDER BY chiffre_affaires DESC;
```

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


