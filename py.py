from flask import Flask, jsonify, request
from flask_cors import CORS
from pymongo import MongoClient

app = Flask(__name__)
CORS(app)

# -------------------------------------------------------------
# PEGA TU CADENA DE MONGODB ATLAS AQUÍ ENTRE LAS COMILLAS:
# Ejemplo: "mongodb+srv://tu_usuario:tu_contraseña@cluster0.xxxxx.mongodb.net/?retryWrites=true&w=majority"
# -------------------------------------------------------------
MONGO_URI = "TU_CADENA_DE_CONEXION_AQUI"

# Conexión directa a MongoDB Atlas
client = MongoClient(MONGO_URI)
db = client["miproyecto"] 
coleccion = db["estudiantes"]

@app.route("/")
def home():
    return "¡El servidor de MongoDB Atlas está funcionando correctamente!"

@app.route("/estudiantes", methods=["GET"])
def obtener_estudiantes():
    try:
        documentos = list(coleccion.find({}, {"_id": 0}))
        return jsonify(documentos), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/estudiantes", methods=["POST"])
def agregar_estudiante():
    try:
        data = request.json
        nombre = data.get("nombre")
        nota = data.get("nota")
        
        if not nombre or nota is None:
            return jsonify({"error": "Faltan datos"}), 400
            
        nuevo_estudiante = {"nombre": nombre, "nota": float(nota)}
        coleccion.insert_one(nuevo_estudiante)
        
        return jsonify({"mensaje": "Agregado con éxito"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

