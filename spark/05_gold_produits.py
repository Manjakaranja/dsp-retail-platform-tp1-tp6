from pyspark.sql import SparkSession, functions as F

spark = (
    SparkSession.builder.appName("Retail Gold Produits")
    .master("local[2]")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("WARN")

p = spark.read.parquet("datalake/silver/produits")
l = spark.read.parquet("datalake/silver/lignes_commandes")

ventes_produits = (
    l.join(p.select("produit_id", "nom", "categorie"), "produit_id", "inner")
    .withColumn("chiffre_affaires", F.col("quantite") * F.col("prix_unitaire"))
    .withColumn(
        "marge",
        F.col("quantite") * (F.col("prix_unitaire") - F.col("cout_unitaire")),
    )
    .groupBy("produit_id", "nom", "categorie")
    .agg(
        F.sum("quantite").alias("quantite_vendue"),
        F.sum("chiffre_affaires").alias("ca_total"),
        F.sum("marge").alias("marge_totale"),
    )
    .orderBy(F.col("ca_total").desc())
)

ventes_produits.write.mode("overwrite").parquet("datalake/gold/ventes_par_produit")

ventes_produits.createOrReplaceTempView("ventes_produits")
spark.sql("SELECT * FROM ventes_produits ORDER BY ca_total DESC LIMIT 10").show(truncate=False)

spark.stop()
