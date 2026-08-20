from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, ConfigurationError

def conectar_base_datos():
    """
    Establece la conexión con MongoDB local, verifica el estado
    mediante un ping y retorna la colección 'estudiantes'.
    """
    # Configuración de la cadena de conexión local
    # mongo_uri = "mongodb://localhost:27017/"
    # Nota: En sistemas modernos, 'localhost' a veces resuelve a IPv6. 
    # Si te da problemas, puedes usar "mongodb://127.0.0.1:27017/"
    mongo_uri = "mongodb://localhost:27017/"
    
    try:
        # 1. Crear el cliente de MongoDB
        # Usamos serverSelectionTimeoutMS=3000 (3 segundos) para que el ping
        # no se quede colgado indefinidamente si el servidor está apagado.
        client = MongoClient(mongo_uri, serverSelectionTimeoutMS=3000)
        
        # 2. Verificar la conexión con un comando 'ping'
        client.admin.command('ping')
        print("¡Conexión exitosa a MongoDB! El servidor está respondiendo.")
        
        # 3. Acceder a la base de datos y a la colección
        db = client["matriculas_ctp"]
        coleccion_estudiantes = db["estudiantes"]
        
        return coleccion_estudiantes

    except (ConnectionFailure, ConfigurationError) as e:
        print(f"Error crítico: No se pudo conectar a MongoDB.")
        print(f"Detalle del error: {e}")
        print("\nPor favor, asegúrate de que el servicio de MongoDB esté activo en tu máquina.")
        return None

# --- Ejemplo de uso en tu programa ---
if __name__ == "__main__":
    print("Iniciando el sistema de matrículas...")
    
    # Intentamos la conexión
    estudiantes_db = conectar_base_datos()
    
    if estudiantes_db is not None:
        print("El sistema está listo para operar.")
        # Aquí ya puedes usar 'estudiantes_db' para hacer tus inserts, find, etc.
        # Ejemplo: total = estudiantes_db.count_documents({})
    else:
        print("El programa no puede continuar sin conexión a la base de datos.")
