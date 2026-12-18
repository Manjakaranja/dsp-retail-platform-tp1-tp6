from pathlib import Path
import shutil
import pandas as pd
from sqlalchemy import create_engine

bronze = Path("datalake/bronze")
bronze.mkdir(parents=True, exist_ok=True)
engine = create_engine(
"postgresql+psycopg2://admin:admin123"
"@localhost:5432/retail_oltp")

for fichier in ["produits.csv", "clients.json", "magasins.csv"]:
    shutil.copy2(Path("data") / fichier, bronze / fichier)

for table in ["commandes", "lignes_commandes"]:
    df = pd.read_sql(f"SELECT * FROM {table}", engine)
    df.to_csv(bronze / f"{table}.csv", index=False)
    print(table, len(df))