from pymongo import MongoClient

# ── 1. Conexión a tu computadora (Local) ────────────────────────
cliente_local = MongoClient("localhost", 27017)
db_local = cliente_local["planilla_estudiantes"]  # Tu BD local
col_local = db_local["estudiantes"]              # Tu colección local

# ── 2. Conexión a MongoDB Atlas (Nube) ─────────────────────────
# Reemplaza la dirección con la que copiaste de Atlas
url_atlas = "mongodb+srv://TU_USUARIO:TU_CONTRASEÑA@TU_CLUSTER.mongodb.net/?retryWrites=true&w=majority"
cliente_atlas = MongoClient(url_atlas)
db_atlas = cliente_atlas["planilla_estudiantes"]
col_atlas = db_atlas["estudiantes"]

# ── 3. Exportar datos ───────────────────────────────────────────
estudiantes = list(col_local.find())

if estudiantes:
    # Insertar los registros en la nube
    col_atlas.insert_many(estudiantes)
    print(f"¡Éxito! Se migraron {len(estudiantes)} estudiantes a MongoDB Atlas.")
else:
    print("No se encontraron estudiantes en la base de datos local.")

