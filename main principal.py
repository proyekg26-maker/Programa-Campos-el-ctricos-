#Aqui se puede personalizar el menu principal 
import os
import sys
import subprocess
import tkinter as tk
from tkinter import messagebox

"""
NOTA: La RUTA DE LA CARPETA, es importante que la inserte ya que para el 
programa sera mas facil encontrar los otros dos programas sin nesesidad 
de abrirlos,todos deben permanecer ala misma carpeta.

"""
CARPETA = r"C:\Users\Sabie\Desktop\LIBROS\PHYTON - MATLAB"

#Aqui manda a llamar a los programas
SIMULADOR = os.path.join(CARPETA, "SIMU.py")
EJERCICIOS = os.path.join(CARPETA, "Nestor_codigo.py")

# ==========================================
# VENTANA PRINCIPAL
# ==========================================
root = tk.Tk()
root.title("Simulador de Campos Eléctricos")
root.geometry("1100x700")
root.minsize(800, 550)
root.configure(bg="#101a30") #estos cuadritos le permiten cambiar la paleta de colores

# Imagen de fondo
# Capa oscura para facilitar la lectura
capa = tk.Frame(root, bg="#101a30")
capa.place(relx=0, rely=0, relwidth=1, relheight=1)

# Transparencia simulada mediante colores sólidos
# Encabezado
titulo = tk.Label(
    capa,
    text="SIMULADOR DE CAMPOS ELÉCTRICOS",
    font=("Arial", 27, "bold"),
    fg="white",
    bg="#101a30",
    wraplength=1000,
    justify="center"
)
titulo.pack(pady=(65, 18))

subtitulo = tk.Label(
    capa,
    text="ELECTRICIDAD Y MAGNETISMO \nBIOMÉDICA",
    font=("Arial", 17, "bold"),
    fg="#55d6ff",
    bg="#101a30",
    justify="center"
)
subtitulo.pack(pady=10)

universidad = tk.Label(
    capa,
    text="UNIVERSIDAD AUTÓNOMA DE AGUASCALIENTES",
    font=("Arial", 14),
    fg="white",
    bg="#101a30"
)
universidad.pack(pady=(5, 45))


# ==========================================
# FUNCIONES PARA ABRIR LOS PROGRAMAS
# ==========================================
def abrir_programa(ruta):
    if not os.path.isfile(ruta):
        messagebox.showerror(
            "Archivo no encontrado",
            f"No se encontró el archivo:\n{ruta}"
        )
        return

    try:
        subprocess.Popen(
            [sys.executable, ruta],
            cwd=CARPETA
        )
    except Exception as error:
        messagebox.showerror(
            "Error al abrir",
            f"No se pudo abrir el programa:\n{error}"
        )


def abrir_simulador():
    abrir_programa(SIMULADOR)


def abrir_ejercicios():
    abrir_programa(EJERCICIOS)


# ==========================================
# BOTONES PRINCIPALES
# ==========================================
estilo_boton = {
    "font": ("Arial", 16, "bold"),
    "fg": "white",
    "bg": "#087ea4",
    "activebackground": "#11a5ce",
    "activeforeground": "white",
    "width": 29,
    "height": 2,
    "bd": 0,
    "cursor": "hand2"
}

boton_simulador = tk.Button(
    capa,
    text="SIMULADOR DIDÁCTICO",
    command=abrir_simulador,
    **estilo_boton
)
boton_simulador.pack(pady=15)

boton_ejercicios = tk.Button(
    capa,
    text="EJERCICIOS",
    command=abrir_ejercicios,
    **estilo_boton
)
boton_ejercicios.pack(pady=15)

# Pie de página
pie = tk.Label(
    capa,
    text="DEP.FÍSICA  • ELECTRICIDAD Y MAGNETISMO • Mtr. CHRISTIAN MEJIA R. • N. ESPARZA • M. HERNANDEZ",
    
    font=("Arial", 10),
    fg="#b9d9ef",
    bg="#101a30"
)
pie.pack(side="bottom", pady=25)

root.mainloop()
