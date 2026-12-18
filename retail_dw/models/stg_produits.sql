{{ config(materialized='view') }}
SELECT produit_id, TRIM(nom) AS nom, categorie, sous_categorie, marque
FROM {{ source('retail_staging', 'produits') }}
