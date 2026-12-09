from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

from rfbmodel1D.cells.cell import Cell

SALIDA = Path("resultados"); SALIDA.mkdir(exist_ok=True)
"""
P31 — Distribución de corriente terciaria en el cátodo
======================================================

Realiza barridos de:
- Espesor de capa límite (delta).
- Densidad de corriente aplicada (J).
- Estado de carga (SoC).
- Grafica la distribución de corriente y sobrepotencial en el cátodo para cada barrido.
- Compara los gráficos obtenidos con el modelo del código (modo "codigo"), el límite secundario (modo "secundaria") y el modelo terciario (modo "delta").
"""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt


from rfbmodel1D.cells.cell import Cell
import sys
import sys
from pathlib import Path

ruta_proyecto = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ruta_proyecto))

from src.corriente_terciaria import *
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from iiq3843_utils import *
SALIDA = Path("resultados")
SALIDA.mkdir(exist_ok=True)
def barrido_completo(densidad_corriente, SOC,modo_actual,deltas):
    """
    Función que realiza un barrido completo de diferentes densidades de corriente, estados de carga y espesores de capa límite.
    Parametros de entrada:
    densidad_corriente: La densidad de corriente a barrer. 
    SOC:Estados de carga a barreres un float entre 0 y 1.
    modo_actual: Modo de cálculo del coeficiente beta a barrer. 
    deltas: Espesor de capa límite a barrer.
    Salida:
    V: float que indica el voltaje de la celda bajo las condiciones de operación sometidas.
    p: diccionario que tiene los perfiles de corriente, concentración, entre otros.
    """
    # Barrido completo de diferentes densidades de corriente, estados de carga y espesores de capa límite.
    cell, y0, yp0 = construir_celda_terciaria(
                        SOC, densidad_corriente, modo=modo_actual, delta=float(deltas))
    sol = integrar(cell, y0, yp0, 15)
    if sol.success==False:#Si no se logra la convergencia, se sigue con la siguiente combinación.
        print(f"No convergió: SoC={SOC}, J={densidad_corriente}, delta={deltas}")
        raise ValueError("No se encontró solución")
                
    y = sol.y[:, -1]# 
    p = perfiles(cell, y)
    

    beta0 = cell.coeficiente_beta0()
    V = voltaje(cell, y)
    
    

        
    return V,p,beta0








#Comprobación código original  
densidades_corriente=np.array([-500.0, -1000.0]) #Lista de densidades de corriente a barrer. Unidades de A/m².
SOCs=np.array([0.2, 0.75]) #Lista de estados de carga a barrer. Float entre 0 y 1.
cell_anterior, y0_anterior, yp0_anterior = construir_celda_terciaria(SOCs[0], densidades_corriente[0], modo="delta", delta=float(1e-5))#Se realiza la construcción de la celda con un delta aleatorio para obtener el rango de delta que se utilizará en el barrido completo.
lista_deltas = cell_anterior.calcular_delta()#Se calcula el rango de delta que se utilizará en el barrido completo.
deltas = np.linspace(lista_deltas[0], lista_deltas[1], 5)#Se crea un rango de delta a partir del rango calculado.
modos = ["codigo", "secundaria","delta"]#Se definen los modos a barrer.
ESTILOS_MODO = {
    "codigo": {"color": "#1f77b4", "linestyle": "-", "linewidth": 2.0, "label": "Código"},
    "secundaria": {"color": "#d62728", "linestyle": "--", "linewidth": 2.0, "label": "Secundaria"},
    "delta": {"color": "#2ca02c", "linestyle": "-.", "linewidth": 2.0, "label": "Delta"},
}
PALETA_DELTA = ["#1b9e77", "#d95f02", "#7570b3", "#e7298a", "#66a61e"]
ESTILOS_LINEA_DELTA = ["-", "--", "-.", ":", (0, (3, 1, 1, 1))]
def estilizar_eje(ax, titulo, xlabel, ylabel):
    ax.set_title(titulo, fontsize=11, fontweight="semibold", pad=8)
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.grid(True, linestyle="--", alpha=0.3)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=True, framealpha=0.9, fontsize=8.5, loc="best")
ESTILOS_ETA_TM = {
    (0.2, -500.0): {"color": "#1f77b4", "linestyle": "-", "marker": "o", "label": "SoC = 0.20, J = -500 A/m²"},
    (0.2, -1000.0): {"color": "#1f77b4", "linestyle": "--", "marker": "s", "label": "SoC = 0.20, J = -1000 A/m²"},
    (0.75, -500.0): {"color": "#d62728", "linestyle": "-", "marker": "^", "label": "SoC = 0.75, J = -500 A/m²"},
    (0.75, -1000.0): {"color": "#d62728", "linestyle": "--", "marker": "D", "label": "SoC = 0.75, J = -1000 A/m²"},
}