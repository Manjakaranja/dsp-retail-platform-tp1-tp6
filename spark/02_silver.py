from pyspark.sql import SparkSession, functions as F

spark = SparkSession.builder.appName("Retail Silver").master("local[2]").getOrCreate()
spark.sparkContext.setLogLevel("WARN")

keys = {
    "produits": "produit_id",
    "clients": "client_id",
    "magasins": "magasin_id",
    "commandes": "commande_id",
    "lignes_commandes": "ligne_id",
}

for nom, cle in keys.items():
    if nom == "clients":
        df = spark.read.json("datalake/bronze/clients.json", multiLine=True)
    else:
        df = spark.read.csv(f"datalake/bronze/{nom}.csv", header=True, inferSchema=True)

    df = df.dropna(subset=[cle]).dropDuplicates([cle])

    if nom == "lignes_commandes":
        df = (
            df.withColumn("prix_unitaire", F.col("prix_unitaire").cast("decimal(18,2)"))
            .withColumn("cout_unitaire", F.col("cout_unitaire").cast("decimal(18,2)"))
            .filter(
                (F.col("quantite") > 0)
                & (F.col("prix_unitaire") >= 0)
                & (F.col("cout_unitaire") >= 0)
            )
        )

    df.write.mode("overwrite").parquet(f"datalake/silver/{nom}")
    print(nom, df.count())

spark.stop()
