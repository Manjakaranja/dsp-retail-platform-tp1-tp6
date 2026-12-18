SELECT * FROM {{ ref('ventes_enrichies') }}
WHERE quantite <= 0 OR quantite IS NULL
