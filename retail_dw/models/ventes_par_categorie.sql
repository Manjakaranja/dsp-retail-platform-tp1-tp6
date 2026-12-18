{{ config(materialized='table') }}
SELECT categorie, 
SUM(chiffre_affaires) AS CA, 
SUM(quantite) AS Quantite
FROM {{ ref('ventes_enrichies') }} 
group by categorie