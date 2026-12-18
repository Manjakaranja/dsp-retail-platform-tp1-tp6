import pandas as pd
from sqlalchemy import create_engine

gold_df = (
    pd.read_parquet("datalake/gold/ventes_par_categorie")
    .groupby("categorie", as_index=False)
    .agg(
        qte_gold=("quantite_vendue", "sum"),
        ca_gold=("ca_total", "sum"),
        marge_gold=("marge_totale", "sum"),
    )
)

engine = create_engine("postgresql+psycopg2://admin:admin123@localhost:5432/retail_dw")
dbt_df = pd.read_sql(
    """
    SELECT
        categorie,
        SUM(quantite) AS qte_dbt,
        SUM(chiffre_affaires) AS ca_dbt,
        SUM(marge) AS marge_dbt
    FROM dbt_retail.ventes_enrichies
    GROUP BY categorie
    """,
    engine,
)

comp = gold_df.merge(dbt_df, on="categorie", how="outer")
comp["ecart_qte"] = comp["qte_gold"].fillna(0) - comp["qte_dbt"].fillna(0)
comp["ecart_ca"] = (comp["ca_gold"].fillna(0).astype(float) - comp["ca_dbt"].fillna(0).astype(float)).round(2)
comp["ecart_marge"] = (comp["marge_gold"].fillna(0).astype(float) - comp["marge_dbt"].fillna(0).astype(float)).round(2)

print(comp.sort_values("categorie").to_string(index=False))