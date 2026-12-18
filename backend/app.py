from flask import Flask, jsonify, request

app = Flask(__name__)

produits = [
    {"id": 1, "nom": "Ordinateur", "prix": 800},
    {"id": 2, "nom": "Smartphone", "prix": 500},
]

magasins = [
    {"id": 1, "nom": "Retail Paris 1", "ville": "Paris"},
    {"id": 2, "nom": "Retail Lyon 2", "ville": "Lyon"},
]


def _prix_valide(prix) -> bool:
    return isinstance(prix, (int, float)) and not isinstance(prix, bool) and prix > 0


# --- Accueil ---
@app.get("/")
def accueil():
    return jsonify({"message": "Retail API"})


# --- CRUD Produits ---
@app.get("/api/produits")
def liste_produits():
    return jsonify(produits), 200


@app.get("/api/produits/<int:id>")
def detail_produit(id):
    p = next((item for item in produits if item["id"] == id), None)
    if p is None:
        return jsonify({"error": "Produit introuvable"}), 404
    return jsonify(p), 200


@app.post("/api/produits")
def ajouter_produit():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not {"nom", "prix"} <= set(data.keys()):
        return jsonify({"error": "Nom et prix obligatoires"}), 400
    if not _prix_valide(data["prix"]):
        return jsonify({"error": "Le prix doit être un nombre strictement positif"}), 400

    nouveau = {
        "id": max((item["id"] for item in produits), default=0) + 1,
        "nom": data["nom"],
        "prix": data["prix"],
    }
    produits.append(nouveau)
    return jsonify(nouveau), 201


@app.put("/api/produits/<int:id>")
def modifier_produit(id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not {"nom", "prix"} <= set(data.keys()):
        return jsonify({"error": "Nom et prix obligatoires"}), 400
    if not _prix_valide(data["prix"]):
        return jsonify({"error": "Le prix doit être un nombre strictement positif"}), 400

    for item in produits:
        if item["id"] == id:
            item.update({"nom": data["nom"], "prix": data["prix"]})
            return jsonify(item), 200

    return jsonify({"error": "Produit introuvable"}), 404


@app.delete("/api/produits/<int:id>")
def supprimer_produit(id):
    for item in produits:
        if item["id"] == id:
            produits.remove(item)
            return "", 204

    return jsonify({"error": "Produit introuvable"}), 404


# --- CRUD Magasins (id, nom, ville) ---
@app.get("/api/magasins")
def liste_magasins():
    return jsonify(magasins), 200


@app.get("/api/magasins/<int:id>")
def detail_magasin(id):
    m = next((item for item in magasins if item["id"] == id), None)
    if m is None:
        return jsonify({"error": "Magasin introuvable"}), 404
    return jsonify(m), 200


@app.post("/api/magasins")
def ajouter_magasin():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not {"nom", "ville"} <= set(data.keys()):
        return jsonify({"error": "Nom et ville obligatoires"}), 400

    nouveau = {
        "id": max((item["id"] for item in magasins), default=0) + 1,
        "nom": data["nom"],
        "ville": data["ville"],
    }
    magasins.append(nouveau)
    return jsonify(nouveau), 201


@app.put("/api/magasins/<int:id>")
def modifier_magasin(id):
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not {"nom", "ville"} <= set(data.keys()):
        return jsonify({"error": "Nom et ville obligatoires"}), 400

    for item in magasins:
        if item["id"] == id:
            item.update({"nom": data["nom"], "ville": data["ville"]})
            return jsonify(item), 200

    return jsonify({"error": "Magasin introuvable"}), 404


@app.delete("/api/magasins/<int:id>")
def supprimer_magasin(id):
    for item in magasins:
        if item["id"] == id:
            magasins.remove(item)
            return "", 204

    return jsonify({"error": "Magasin introuvable"}), 404


if __name__ == "__main__":
    app.run(port=5001)
