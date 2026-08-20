# =====================================================
# APP FLASK + MONGODB ATLAS
# UN SOLO ARCHIVO PARA SPYDER
# =====================================================

from flask import Flask, jsonify
from pymongo import MongoClient
from pymongo.errors import ConnectionFailure
import os


# =====================================================
# CONFIGURACIÓN DE MONGODB ATLAS
# CAMBIA ESTA LÍNEA POR TU CONEXIÓN REAL
# =====================================================

MONGODB_URI = "mongodb+srv://USUARIO:CONTRASEÑA@TU_CLUSTER.mongodb.net/?retryWrites=true&w=majority"


BASE_DATOS = "miproyecto"


# =====================================================
# CONEXIÓN CON MONGODB
# =====================================================

try:

    cliente = MongoClient(MONGODB_URI)

    cliente.admin.command("ping")

    print("--------------------------------")
    print("CONEXIÓN EXITOSA CON MONGODB ATLAS")
    print("--------------------------------")


    db = cliente[BASE_DATOS]

    coleccion = db["usuarios"]


except ConnectionFailure as error:

    print("--------------------------------")
    print("ERROR DE CONEXIÓN CON MONGODB")
    print(error)
    print("--------------------------------")



# =====================================================
# CREAR SERVIDOR FLASK
# =====================================================

app = Flask(__name__)



# =====================================================
# PAGINA PRINCIPAL
# =====================================================

@app.route("/")
def inicio():

    return """
    <h1>Aplicación Flask + MongoDB Atlas</h1>
    <p>Servidor funcionando correctamente</p>

    <a href="/guardar">
    Guardar datos
    </a>

    <br><br>

    <a href="/datos">
    Ver datos
    </a>
    """



# =====================================================
# GUARDAR INFORMACIÓN EN MONGODB
# =====================================================

@app.route("/guardar")
def guardar():

    registro = {

        "nombre": "Estudiante",
        "institucion": "CTP Rosario de Naranjo",
        "nivel": "Duodecimo",
        "especialidad": "Inteligencia Artificial"

    }


    coleccion.insert_one(registro)


    return "Datos guardados correctamente en MongoDB"



# =====================================================
# CONSULTAR INFORMACIÓN
# =====================================================

@app.route("/datos")
def mostrar():

    datos = []


    for documento in coleccion.find():

        documento["_id"] = str(documento["_id"])

        datos.append(documento)


    return jsonify(datos)



# =====================================================
# EJECUCIÓN DEL SERVIDOR
# LISTO PARA PC Y NUBE
# =====================================================

if __name__ == "__main__":


    puerto = int(os.environ.get("PORT",5000))


    app.run(

        host="0.0.0.0",

        port=puerto,

        debug=False

    )