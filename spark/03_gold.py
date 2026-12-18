from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("Retail Gold").master("local[2]").getOrCreate()

p = spark.read.parquet("datalake/silver/produits")
l = spark.read.parquet("datalake/silver/lignes_commandes")

v = l.join(p.select("produit_id", "nom", "categorie"), "produit_id", "inner")
v = v.withColumn("chiffre_affaires", F.col("quantite") * F.col("prix_unitaire"))
v = v.withColumn(
    "marge",
    F.col("quantite") * (F.col("prix_unitaire") - F.col("cout_unitaire")),
)

r = v.groupBy("categorie").agg(
    F.sum("quantite").alias("quantite_vendue"),
    F.sum("chiffre_affaires").alias("ca_total"),
    F.sum("marge").alias("marge_totale"),
)

r.write.mode("overwrite").parquet("datalake/gold/ventes_par_categorie")
r.createOrReplaceTempView("ventes")
spark.sql("SELECT * FROM ventes ORDER BY ca_total DESC").show()

spark.stop()
