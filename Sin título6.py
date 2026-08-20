import tkinter as tk
from tkinter import ttk, messagebox, Menu
from pymongo import MongoClient
from bson.objectid import ObjectId
from pymongo.errors import ConnectionFailure
from datetime import datetime


# =========================
# COLORES
# =========================
FONDO = "#DE9D95"
PANEL = "#612222"
BOTON = "#3450A8"
PRIMARIO = "#EDB7CF"
ERROR = "#DC2626"


# =========================
# CONEXIÓN MONGO
# =========================
def conectar():
    try:
        client = MongoClient("localhost", 27017, serverSelectionTimeoutMS=3000)
        client.admin.command("ping")

        db = client["matriculas_ctp"]
        return db["estudiantes"]

    except ConnectionFailure:
        messagebox.showerror("Error", "No hay conexión con MongoDB")
        return None


# =========================
# CLASE PRINCIPAL
# =========================
class AppMatriculas:

    def __init__(self, root):

        self.root = root
        self.root.title("Sistema de Matrículas - CTP Rosario de Naranjo")
        self.root.geometry("1050x650")
        self.root.configure(bg=FONDO)

        # ID seleccionado global
        self.id_seleccionado = None

        self.col = conectar()
        if self.col is None:
            self.root.destroy()
            return

        self.crear_menu()
        self.crear_layout()
        self.mostrar_inicio()

    # =========================
    # MENU
    # =========================
    def crear_menu(self):

        barra = Menu(self.root)

        archivo = Menu(barra, tearoff=0)
        archivo.add_command(label="Inicio", command=self.mostrar_inicio)
        archivo.add_command(label="Salir", command=self.root.destroy)

        matriculas = Menu(barra, tearoff=0)
        matriculas.add_command(label="Registrar", command=self._mod_registrar)
        matriculas.add_command(label="Ver todas", command=self._mod_ver_todas)
        matriculas.add_command(label="Actualizar", command=self._mod_actualizar)
        matriculas.add_command(label="Eliminar", command=self._mod_eliminar)
        matriculas.add_command(label="Buscar", command=self._mod_buscar)

        reportes = Menu(barra, tearoff=0)
        reportes.add_command(label="Estadísticas", command=self._mod_estadisticas)

        barra.add_cascade(label="Archivo", menu=archivo)
        barra.add_cascade(label="Matrículas", menu=matriculas)
        barra.add_cascade(label="Reportes", menu=reportes)

        self.root.config(menu=barra)

    # =========================
    # LAYOUT
    # =========================
    def crear_layout(self):

        self.panel = tk.Frame(self.root, bg=PANEL, width=220)
        self.panel.pack(side="left", fill="y")
        self.panel.pack_propagate(False)

        tk.Label(self.panel,
                 text="CTP ROSARIO\nMATRÍCULAS",
                 bg=PANEL, fg="white",
                 font=("Arial", 14, "bold")).pack(pady=20)

        botones = [
            ("Registrar", self._mod_registrar),
            ("Ver todos", self._mod_ver_todas),
            ("Actualizar", self._mod_actualizar),
            ("Eliminar", self._mod_eliminar),
            ("Buscar", self._mod_buscar),
            ("Estadísticas", self._mod_estadisticas),
        ]

        for t, f in botones:
            tk.Button(self.panel, text=t, command=f,
                      bg=BOTON, fg="white").pack(fill="x", padx=15, pady=5)

        self.frame_cont = tk.Frame(self.root, bg=FONDO)
        self.frame_cont.pack(fill="both", expand=True)

    # =========================
    # UTIL
    # =========================
    def limpiar(self):
        for w in self.frame_cont.winfo_children():
            w.destroy()

    def mostrar_inicio(self):
        self.limpiar()
        tk.Label(self.frame_cont,
                 text="SISTEMA DE MATRÍCULAS",
                 bg=FONDO,
                 font=("Arial", 28, "bold")).pack(pady=150)

    # =========================
    # REGISTRAR
    # =========================
    def _mod_registrar(self):

        self.limpiar()

        nombre = tk.Entry(self.frame_cont)
        cedula = tk.Entry(self.frame_cont)
        fecha = tk.Entry(self.frame_cont)
        correo = tk.Entry(self.frame_cont)

        esp = ttk.Combobox(self.frame_cont, values=[
            "Informática", "Contabilidad", "Secretariado",
            "Electrónica", "Agroindustria"
        ])

        nivel = ttk.Combobox(self.frame_cont, values=[
            "Décimo", "Undécimo", "Duodécimo"
        ])

        for t, c in [
            ("Nombre", nombre),
            ("Cédula", cedula),
            ("Fecha nacimiento", fecha),
            ("Especialidad", esp),
            ("Nivel", nivel),
            ("Correo", correo)
        ]:
            tk.Label(self.frame_cont, text=t, bg=FONDO).pack()
            c.pack()

        notas = tk.Text(self.frame_cont, height=4)
        notas.pack()

        def guardar():

            if not nombre.get() or not cedula.get():
                messagebox.showwarning("Error", "Campos obligatorios")
                return

            if self.col.find_one({"cedula": cedula.get()}):
                messagebox.showerror("Error", "Cédula repetida")
                return

            self.col.insert_one({
                "nombre_completo": nombre.get(),
                "cedula": cedula.get(),
                "fecha_nacimiento": fecha.get(),
                "especialidad": esp.get(),
                "nivel": nivel.get(),
                "correo": correo.get(),
                "notas": notas.get("1.0", tk.END),
                "activo": True,
                "fecha_reg": datetime.now()
            })

            messagebox.showinfo("OK", "Registrado")
            self._mod_registrar()

        tk.Button(self.frame_cont, text="Guardar",
                  command=guardar, bg=PRIMARIO).pack(pady=10)

    # =========================
    # VER TODOS
    # =========================
    def _mod_ver_todas(self):

        self.limpiar()
        self.id_seleccionado = None

        cols = ("Nombre","Cedula","Especialidad","Nivel","Correo","Activo")

        tabla = ttk.Treeview(self.frame_cont, columns=cols, show="headings")

        for c in cols:
            tabla.heading(c, text=c)

        tabla.pack(fill="both", expand=True)

        def cargar():

            for i in tabla.get_children():
                tabla.delete(i)

            for d in self.col.find({}):

                tabla.insert(
                    "",
                    "end",
                    iid=str(d["_id"]),
                    values=(
                        d.get("nombre_completo"),
                        d.get("cedula"),
                        d.get("especialidad"),
                        d.get("nivel"),
                        d.get("correo"),
                        d.get("activo")
                    )
                )

        def select(event):
            sel = tabla.selection()
            if sel:
                self.id_seleccionado = sel[0]

        tabla.bind("<<TreeviewSelect>>", select)

        cargar()

    # =========================
    # ACTUALIZAR (MEJORADO)
    # =========================
    def _mod_actualizar(self):

        self.limpiar()

        tk.Label(self.frame_cont,
                 text="Actualizar Estudiante",
                 bg=FONDO,
                 font=("Arial", 18, "bold")).pack(pady=10)

        nombre = tk.Entry(self.frame_cont)
        correo = tk.Entry(self.frame_cont)

        tk.Label(self.frame_cont, text="Nombre", bg=FONDO).pack()
        nombre.pack()

        tk.Label(self.frame_cont, text="Correo", bg=FONDO).pack()
        correo.pack()

        def cargar_datos():

            if not self.id_seleccionado:
                messagebox.showwarning("Error", "Seleccione un estudiante en 'Ver todos'")
                return

            doc = self.col.find_one({"_id": ObjectId(self.id_seleccionado)})

            nombre.delete(0, tk.END)
            nombre.insert(0, doc.get("nombre_completo"))

            correo.delete(0, tk.END)
            correo.insert(0, doc.get("correo"))

        def guardar():

            if not self.id_seleccionado:
                messagebox.showwarning("Error", "Seleccione un estudiante")
                return

            self.col.update_one(
                {"_id": ObjectId(self.id_seleccionado)},
                {"$set": {
                    "nombre_completo": nombre.get(),
                    "correo": correo.get()
                }}
            )

            messagebox.showinfo("OK", "Actualizado correctamente")
            self._mod_ver_todas()

        tk.Button(self.frame_cont, text="Cargar seleccionado",
                  command=cargar_datos).pack(pady=5)

        tk.Button(self.frame_cont, text="Guardar cambios",
                  command=guardar, bg=PRIMARIO).pack(pady=10)

    # =========================
    # ELIMINAR
    # =========================
    def _mod_eliminar(self):

        self.limpiar()
        self._mod_ver_todas()

        def eliminar():

            if not self.id_seleccionado:
                messagebox.showwarning("Error", "Seleccione un estudiante")
                return

            self.col.delete_one({"_id": ObjectId(self.id_seleccionado)})

            messagebox.showinfo("OK", "Eliminado")
            self._mod_ver_todas()

        tk.Button(self.frame_cont,
                  text="Eliminar",
                  command=eliminar,
                  bg=ERROR,
                  fg="white").pack(pady=10)

    # =========================
    # BUSCAR
    # =========================
    def _mod_buscar(self):

        self.limpiar()

        entrada = tk.Entry(self.frame_cont)
        entrada.pack()

        tabla = ttk.Treeview(self.frame_cont,
                             columns=("Nombre","Cedula"),
                             show="headings")

        tabla.heading("Nombre", text="Nombre")
        tabla.heading("Cedula", text="Cedula")

        tabla.pack(fill="both", expand=True)

        def buscar():

            for i in tabla.get_children():
                tabla.delete(i)

            for d in self.col.find({
                "nombre_completo": {"$regex": entrada.get(), "$options": "i"}
            }):

                tabla.insert("", "end",
                             values=(d.get("nombre_completo"), d.get("cedula")))

        tk.Button(self.frame_cont, text="Buscar",
                  command=buscar).pack()

    # =========================
    # ESTADÍSTICAS
    # =========================
    def _mod_estadisticas(self):

        self.limpiar()

        total = self.col.count_documents({})

        tk.Label(self.frame_cont,
                 text=f"Total estudiantes: {total}",
                 bg=FONDO,
                 font=("Arial", 18)).pack()


# =========================
# EJECUCIÓN
# =========================
if __name__ == "__main__":
    root = tk.Tk()
    app = AppMatriculas(root)
    root.mainloop()