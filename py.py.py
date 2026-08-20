from flask import Flask, render_template_string, request, redirect, url_for
from pymongo import MongoClient
from bson.objectid import ObjectId

app = Flask(__name__)

# ── CONFIGURA TU ENLACE DE MONGODB ATLAS AQUÍ ──
MONGO_URI = "mongodb+srv://ariasdilene_db_user:OQ5LtfVu29UI0@cluster0.9Ikiazm.mongodb.net/"

cliente = MongoClient(MONGO_URI)
db = cliente["planilla_estudiantes"]
col = db["estudiantes"]

# Interfaz visual de la página web (HTML + Bootstrap)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Gestor de Estudiantes - MongoDB</title>
    <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
</head>
<body class="bg-light p-4">
    <div class="container">
        <h2 class="text-center mb-4">🌐 Panel Web (MongoDB Atlas)</h2>

        <!-- Formulario para Registrar o Editar -->
        <div class="card p-4 mb-4 shadow-sm">
            <h5>{{ '✏️ Editando Estudiante' if estudiante_editar else '➕ Agregar Nuevo Estudiante' }}</h5>
            <form action="/guardar" method="POST" class="row g-3 mt-2">
                <input type="hidden" name="id" value="{{ estudiante_editar._id if estudiante_editar else '' }}">
                <div class="col-md-4">
                    <input type="text" name="nombre" class="form-control" placeholder="Nombre completo" value="{{ estudiante_editar.nombre if estudiante_editar else '' }}" required>
                </div>
                <div class="col-md-4">
                    <input type="text" name="cedula" class="form-control" placeholder="Cédula" value="{{ estudiante_editar.cedula if estudiante_editar else '' }}" required>
                </div>
                <div class="col-md-2">
                    <input type="text" name="seccion" class="form-control" placeholder="Sección" value="{{ estudiante_editar.seccion if estudiante_editar else '' }}" required>
                </div>
                <div class="col-md-2">
                    <button type="submit" class="btn btn-{{ 'warning' if estudiante_editar else 'success' }} w-100">
                        {{ 'Actualizar' if estudiante_editar else 'Guardar' }}
                    </button>
                </div>
            </form>
        </div>

        <!-- Tabla de Datos (Visualizador tipo Compass) -->
        <div class="card p-4 shadow-sm">
            <h5>📋 Registros en la Base de Datos</h5>
            <table class="table table-striped table-hover mt-3">
                <thead class="table-dark">
                    <tr>
                        <th>ID MongoDB</th>
                        <th>Nombre</th>
                        <th>Cédula</th>
                        <th>Sección</th>
                        <th>Acciones</th>
                    </tr>
                </thead>
                <tbody>
                    {% for est in estudiantes %}
                    <tr>
                        <td class="text-muted small">{{ est._id }}</td>
                        <td>{{ est.nombre }}</td>
                        <td>{{ est.cedula }}</td>
                        <td>{{ est.seccion }}</td>
                        <td>
                            <a href="/editar/{{ est._id }}" class="btn btn-primary btn-sm">Editar</a>
                            <a href="/eliminar/{{ est._id }}" class="btn btn-danger btn-sm" onclick="return confirm('¿Estás seguro de eliminar este registro?');">Eliminar</a>
                        </td>
                    </tr>
                    {% else %}
                    <tr>
                        <td colspan="5" class="text-center text-muted">No hay estudiantes registrados todavía.</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def inicio():
    estudiantes = list(col.find())
    return render_template_string(HTML_TEMPLATE, estudiantes=estudiantes, estudiante_editar=None)

@app.route('/guardar', methods=['POST'])
def guardar():
    est_id = request.form.get('id')
    datos = {
        "nombre": request.form.get('nombre'),
        "cedula": request.form.get('cedula'),
        "seccion": request.form.get('seccion')
    }
    
    if est_id:
        # Si tiene ID, actualiza el registro existente
        col.update_one({"_id": ObjectId(est_id)}, {"$set": datos})
    else:
        # Si no tiene ID, crea uno nuevo
        col.insert_one(datos)
        
    return redirect(url_for('inicio'))

@app.route('/editar/<id_est>')
def editar(id_est):
    estudiante = col.find_one({"_id": ObjectId(id_est)})
    estudiantes = list(col.find())
    return render_template_string(HTML_TEMPLATE, estudiantes=estudiantes, estudiante_editar=estudiante)

@app.route('/eliminar/<id_est>')
def eliminar(id_est):
    col.delete_one({"_id": ObjectId(id_est)})
    return redirect(url_for('inicio'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)