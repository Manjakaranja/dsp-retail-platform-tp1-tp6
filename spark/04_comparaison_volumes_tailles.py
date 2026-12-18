from pathlib import Path
from pyspark.sql import SparkSession

spark = (
    SparkSession.builder.appName("Retail Comparaison Bronze Silver")
    .master("local[2]")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("WARN")

tables = ["produits", "clients", "magasins", "commandes", "lignes_commandes"]
bronze_dir = Path("datalake/bronze")
silver_dir = Path("datalake/silver")


def taille_octets(chemin: Path) -> int:
    if not chemin.exists():
        return 0
    if chemin.is_file():
        return chemin.stat().st_size
    return sum(f.stat().st_size for f in chemin.rglob("*") if f.is_file())


print(f"{'Table':<18} | {'Bronze (lignes)':>15} | {'Silver (lignes)':>15} | {'Bronze (Ko)':>12} | {'Silver (Ko)':>12}")
print("-" * 88)

for nom in tables:
    if nom == "clients":
        df_b = spark.read.json(str(bronze_dir / "clients.json"), multiLine=True)
        path_b = bronze_dir / "clients.json"
    else:
        df_b = spark.read.csv(str(bronze_dir / f"{nom}.csv"), header=True, inferSchema=True)
        path_b = bronze_dir / f"{nom}.csv"

    df_s = spark.read.parquet(str(silver_dir / nom))
    path_s = silver_dir / nom

    nb_b = df_b.count()
    nb_s = df_s.count()
    ko_b = taille_octets(path_b) / 1024
    ko_s = taille_octets(path_s) / 1024

    print(f"{nom:<18} | {nb_b:>15} | {nb_s:>15} | {ko_b:>12.2f} | {ko_s:>12.2f}")

spark.stop()
