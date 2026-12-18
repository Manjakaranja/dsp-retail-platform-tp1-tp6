{{ config(materialized='table') }}
SELECT sous_categorie, 
SUM(chiffre_affaires) AS CA, 
SUM(quantite) AS Quantite
FROM {{ ref('ventes_enrichies') }} 
group by sous_categorie

