from pyspark.sql import SparkSession, functions as F

spark = (
    SparkSession.builder.appName("Retail Gold Magasins")
    .master("local[2]")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("WARN")

l = spark.read.parquet("datalake/silver/lignes_commandes")
c = spark.read.parquet("datalake/silver/commandes")
m = spark.read.parquet("datalake/silver/magasins")

ventes_magasins = (
    l.join(c.select("commande_id", "magasin_id"), "commande_id", "inner")
    .join(m.select("magasin_id", "nom", "ville", "region"), "magasin_id", "inner")
    .withColumn("chiffre_affaires", F.col("quantite") * F.col("prix_unitaire"))
    .withColumn(
        "marge",
        F.col("quantite") * (F.col("prix_unitaire") - F.col("cout_unitaire")),
    )
    .groupBy("magasin_id", "nom", "ville", "region")
    .agg(
        F.sum("quantite").alias("quantite_vendue"),
        F.sum("chiffre_affaires").alias("ca_total"),
        F.sum("marge").alias("marge_totale"),
    )
    .orderBy(F.col("ca_total").desc())
)

ventes_magasins.write.mode("overwrite").parquet("datalake/gold/ventes_par_magasin")

ventes_magasins.createOrReplaceTempView("ventes_magasins")
spark.sql("SELECT * FROM ventes_magasins ORDER BY ca_total DESC").show(truncate=False)

spark.stop()
