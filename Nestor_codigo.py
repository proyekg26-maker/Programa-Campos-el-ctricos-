"""AUTOR: NESTOR EFRAIN EZPARZA RUIZ"""
#Tambien puede compilarlo directamente#
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Button

# ============================================================
# CONSTANTES Y CONFIGURACIÓN DE LA MALLA
# ============================================================

k = 8.98755e9  # Constante electrostática [N·m²/C²]

# Malla bidimensional mediante np.meshgrid (Criterios 1, 2, 6)
x = np.linspace(-4, 4, 300)
y = np.linspace(-4, 4, 300)
X, Y = np.meshgrid(x, y)

# ============================================================
# CONFIGURACIONES DE CARGAS (Criterios 17 - 22)
# Formato: (magnitud_q, pos_x, pos_y)
# ============================================================

configuraciones = {
    "Cuadrupolo": [
        (+1e-9, -1.0,  1.0),
        (-1e-9,  1.0,  1.0),
        (-1e-9, -1.0, -1.0),
        (+1e-9,  1.0, -1.0)
    ],
    "Pentágono (5)": [
        (+2e-9,  0.0,  2.0),
        (-1e-9,  1.9,  0.6),
        (+3e-9,  1.2, -1.6),
        (-2e-9, -1.2, -1.6),
        (+1.5e-9, -1.9,  0.6)
    ],
    "Anillo (5)": [
        (+5e-9,  0.0,  0.0),
        (-1e-9, -2.0,  0.0),
        (-1e-9,  2.0,  0.0),
        (-1e-9,  0.0, -2.0),
        (-1e-9,  0.0,  2.0)
    ],
    "Asimétrica (5)": [
        (+3e-9, -3.0,  0.0),
        (-2e-9, -1.5,  1.0),
        (+1e-9,  0.0,  0.0),
        (-2e-9,  1.5, -1.0),
        (+4e-9,  3.0,  0.0)
    ],
    "Trampa (6)": [
        (+2e-9, -2.0,  2.0),
        (-2e-9,  2.0,  2.0),
        (+3e-9,  0.0,  0.0),
        (-1e-9, -2.0, -2.0),
        (+2e-9,  2.0, -2.0),
        (-3e-9,  0.0, -2.5)
    ]
}

# Variable global para rastrear la configuración activa
config_activa = "Cuadrupolo"
botones_dict = {}

# ============================================================
# FUNCIÓN DE CÁLCULO DEL CAMPO ELÉCTRICO (Criterios 7 - 11)
# ============================================================

def calcular_campo(cargas_lista):
    Ex = np.zeros_like(X)
    Ey = np.zeros_like(Y)
    
    for q, xq, yq in cargas_lista:
        dx = X - xq
        dy = Y - yq
        r = np.sqrt(dx**2 + dy**2)
        r_safe = np.where(r == 0, 1e-15, r)  # Evita división por cero (Criterio 8)
        
        Ex += k * q * dx / (r_safe**3)
        Ey += k * q * dy / (r_safe**3)
        
    return Ex, Ey

# ============================================================
# INTERFAZ Y RENDERIZADO LIMPIO (Criterios 12 - 16, 31 - 32)
# ============================================================

# Estilo visual de la ventana
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
fig = plt.figure(figsize=(11, 7.5))
fig.patch.set_facecolor('#F8F9FA')

def renderizar_interfaz():
    global config_activa, botones_dict
    
    # Limpia la figura completa para asegurar transiciones sin residuos
    fig.clear()
    
    # Área principal para el mapa de campo
    ax = fig.add_axes([0.28, 0.10, 0.68, 0.82])
    cargas = configuraciones[config_activa]
    Ex, Ey = calcular_campo(cargas)
    
    # Renderizado de líneas de campo (Criterio 12)
    ax.streamplot(
        X, Y, Ex, Ey,
        density=1.6,
        linewidth=0.85,
        arrowsize=1.1,
        color='#555555'
    )
    
    # Marcadores de cargas eléctricas (Criterios 15 y 16)
    pos_added, neg_added = False, False
    for q, xq, yq in cargas:
        if q > 0:
            label = 'Carga Positiva (+)' if not pos_added else ""
            ax.scatter(xq, yq, s=200, color="#E63946", edgecolor="black", linewidth=1.2, zorder=5, label=label)
            ax.text(xq, yq, "+", color="white", fontsize=11, ha="center", va="center", fontweight="bold", zorder=6)
            pos_added = True
        else:
            label = 'Carga Negativa (-)' if not neg_added else ""
            ax.scatter(xq, yq, s=200, color="#1D3557", edgecolor="black", linewidth=1.2, zorder=5, label=label)
            ax.text(xq, yq, "−", color="white", fontsize=11, ha="center", va="center", fontweight="bold", zorder=6)
            neg_added = True

    # Formato de ejes y cuadrícula (Criterios 13, 14, 32)
    ax.axhline(0, color="black", linestyle="--", linewidth=0.6, alpha=0.7)
    ax.axvline(0, color="black", linestyle="--", linewidth=0.6, alpha=0.7)
    ax.set_aspect("equal")
    ax.set_xlim(-4, 4)
    ax.set_ylim(-4, 4)
    ax.set_xlabel("Posición $x$ [m]", fontsize=11, labelpad=8)
    ax.set_ylabel("Posición $y$ [m]", fontsize=11, labelpad=8)
    ax.set_title(f"Configuración: {config_activa}", fontsize=13, fontweight="bold", pad=12)
    ax.legend(loc="upper right", frameon=True, facecolor="white", edgecolor="#CCCCCC")
    ax.grid(True, linestyle=":", alpha=0.6)

    # Panel lateral de control
    fig.text(0.04, 0.88, "SELECCIONAR\nCONFIGURACIÓN", fontsize=10, fontweight="bold", color="#333333")
    
    # Creación de botones para cada configuración
    nombres = list(configuraciones.keys())
    y_start = 0.78
    btn_height = 0.08
    gap = 0.02
    
    botones_dict = {}
    for idx, nombre in enumerate(nombres):
        ax_btn = fig.add_axes([0.03, y_start - idx * (btn_height + gap), 0.20, btn_height])
        
        # Color diferenciado para la opción activa
        es_activo = (nombre == config_activa)
        bg_color = "#457B9D" if es_activo else "#E9ECEF"
        hover_color = "#A8DADC" if not es_activo else "#457B9D"
        
        btn = Button(ax_btn, nombre, color=bg_color, hovercolor=hover_color)
        btn.label.set_color("white" if es_activo else "#212529")
        btn.label.set_fontsize(9.5)
        btn.label.set_fontweight("bold" if es_activo else "normal")
        
        # Manejador de evento al presionar botón
        def crear_evento(n=nombre):
            return lambda event: seleccionar_configuracion(n)
            
        btn.on_clicked(crear_evento(nombre))
        botones_dict[nombre] = btn

    fig.canvas.draw_idle()

def seleccionar_configuracion(nombre):
    global config_activa
    config_activa = nombre
    renderizar_interfaz()

# Renderizado inicial
renderizar_interfaz()
plt.show()