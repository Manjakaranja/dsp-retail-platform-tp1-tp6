from flask import Flask, jsonify, request
from sqlalchemy import create_engine, text
from sqlalchemy.exc import SQLAlchemyError
from flask import Flask, jsonify, request, render_template

app = Flask(__name__)

engine = create_engine(
    "postgresql+psycopg2://admin:admin123@localhost:5432/retail_dw",
    pool_pre_ping=True,
)


def query(sql: str, params: dict | None = None) -> list[dict]:
    with engine.connect() as conn:
        return [dict(r) for r in conn.execute(text(sql), params or {}).mappings()]


@app.get("/")
def accueil():
    return jsonify({"application": "Retail Analytics API"})


@app.get("/api/health")
def health():
    try:
        query("SELECT 1")
        return jsonify({"status": "OK"})
    except SQLAlchemyError:
        return jsonify({"status": "ERROR"}), 503


@app.get("/api/kpi")
def kpi():
    rows = query("SELECT * FROM serving.kpi_global")
    return jsonify(rows[0] if rows else {})


@app.get("/api/ventes/regions")
def regions():
    region = request.args.get("region")
    sql = "SELECT * FROM serving.ventes_par_region"
    params = {}
    if region:
        sql += " WHERE region = :region"
        params["region"] = region
    sql += " ORDER BY chiffre_affaires DESC"
    return jsonify(query(sql, params))


@app.get("/api/ventes/categories")
def categories():
    categorie = request.args.get("categorie")
    sql = "SELECT * FROM serving.ventes_par_categorie"
    params = {}
    if categorie:
        sql += " WHERE categorie = :categorie"
        params["categorie"] = categorie
    sql += " ORDER BY chiffre_affaires DESC"
    return jsonify(query(sql, params))


@app.get("/api/produits/top")
def top():
    categorie = request.args.get("categorie")
    raw_limit = request.args.get("limit", default="10")
    try:
        limit = int(raw_limit)
    except ValueError:
        return jsonify({"error": "limit doit être un entier entre 1 et 10"}), 400
    if not 1 <= limit <= 10:
        return jsonify({"error": "limit doit être compris entre 1 et 10"}), 400

    sql = "SELECT * FROM serving.top_produits"
    params = {"limit": limit}
    if categorie:
        sql += " WHERE categorie = :categorie"
        params["categorie"] = categorie
    sql += " ORDER BY quantite_vendue DESC, produit_id LIMIT :limit"
    return jsonify(query(sql, params))


@app.get("/api/magasins/performance")
def magasins():
    ville = request.args.get("ville")
    sql = "SELECT * FROM serving.performance_magasins"
    params = {}
    if ville:
        sql += " WHERE ville = :ville"
        params["ville"] = ville
    sql += " ORDER BY chiffre_affaires DESC"
    return jsonify(query(sql, params))

@app.get("/dashboard")
def dashboard():
    return render_template("dashboard.html")

if __name__ == "__main__":
    app.run(port=5002)