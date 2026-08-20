from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

try:
    # ── Paso 1: Conectar al servidor local de MongoDB ─────────────
    cliente = MongoClient("localhost", 27017)
    
    # Verificar que la conexión sea exitosa
    cliente.admin.command("ping")
    print("¡Conexión exitosa a MongoDB! 🚀")

    # ── Paso 2: Seleccionar Base de Datos y Colección ────────────
    db = cliente["agenda_ctp"]
    col = db["contactos"]

    # ── Paso 3: Crear un documento que incluya la dirección ──────
    nuevo_contacto = {
        "nombre": "Ana Ramírez",
        "telefono": "8888-1234",
        "correo": "ana@correo.com",
        "grupo": "amigos",
        "direccion": {
            "provincia": "San José",
            "cantón": "Central",
            "senas": "Avenida Central, 100 metros del parque"
        },
        "activo": True
    }

    # Insertar el documento en la colección
    resultado = col.insert_one(nuevo_contacto)
    print(f"Documento insertado con ID: {resultado.inserted_id}")

    # ── Paso 4: Consultar y enviar (mostrar) la dirección ────────
    print("\n--- Consultando el contacto guardado ---")
    contacto_encontrado = col.find_one({"nombre": "Ana Ramírez"})

    if contacto_encontrado:
        # Extraer los datos de la dirección
        dir_contacto = contacto_encontrado.get("direccion", {})
        
        print(f"Nombre: {contacto_encontrado['nombre']}")
        print(f"Teléfono: {contacto_encontrado['telefono']}")
        print("Dirección registrada:")
        print(f" - Provincia: {dir_contacto.get('provincia')}")
        print(f" - Cantón: {dir_contacto.get('cantón')}")
        print(f" - Señas: {dir_contacto.get('senas')}")
    else:
        print("No se encontró el contacto.")

except ConnectionFailure:
    print("Error: No se pudo conectar a MongoDB. Asegúrate de que el servicio esté encendido.")
except Exception as e:
    print(f"Ocurrió un error inesperado: {e}")