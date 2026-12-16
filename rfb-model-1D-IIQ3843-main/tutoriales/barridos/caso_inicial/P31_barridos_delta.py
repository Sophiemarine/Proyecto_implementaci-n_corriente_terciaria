from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from rfbmodel1D.cells.cell import Cell
import time
#import resource

inicio_tiempo = time.perf_counter()
inicio_cpu = time.process_time()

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
SALIDA = Path(__file__).resolve().parent / "resultados"
SALIDA.mkdir(parents=True, exist_ok=True)

print(f"Carpeta de resultados: {SALIDA}", flush=True)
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
deltas = np.linspace(lista_deltas[0], lista_deltas[1], 4)#Se crea un rango de delta a partir del rango calculado.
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
resultados_eta_tm = {}

for soc in SOCs:  # barrido de diferentes estados de carga
    for J in densidades_corriente:  # barrido de diferentes densidades de corriente
        fig, ax = plt.subplots(1, 2, figsize=(9, 3.5))
        fig2, ax2 = plt.subplots(1, 2, figsize=(9, 3.5))
        fig.suptitle(f"Comparación de modos | SoC = {soc:.2f} | J = {J:.0f} A/m²", fontsize=12, fontweight="bold")
        fig2.suptitle(f"Barrido de δ | SoC = {soc:.2f} | J = {J:.0f} A/m²", fontsize=12, fontweight="bold")

        V_delta_list = []
        V_sec = None

        for modo in modos:
            primer_delta = None
            if modo == "delta":
                for idx, delta in enumerate(deltas):  # barrido de diferentes espesores de capa límite
                    V, p, beta0 = barrido_completo(J, soc, modo, delta)
                    if idx == 0:
                        primer_delta = (V, p, beta0)
                    V_delta_list.append(V)
                    print(
                        f"SoC={soc:.2f} | "
                        f"J={J:.0f} A/m² | "
                        f"delta={delta*1e6:.1f} µm | "
                        f"V={V:.5f} V | "
                        f"β0={beta0:.3e} m/s"
                    )
                    label = f"δ = {delta*1e6:.1f} µm"
                    color = PALETA_DELTA[idx % len(PALETA_DELTA)]
                    ls = ESTILOS_LINEA_DELTA[idx % len(ESTILOS_LINEA_DELTA)]
                    ax2[0].plot(p["x_ca"] * 1e3, p["j_ca"] / 1e3, color=color, linestyle=ls, linewidth=1.8, label=label)
                    ax2[1].plot(p["x_ca"] * 1e3, p["eta_ca"] * 1e3, color=color, linestyle=ls, linewidth=1.8, label=label)

                estilizar_eje(ax2[0], "Distribución de corriente", "x [mm]", "j [kA/m³]")
                estilizar_eje(ax2[1], "Distribución de sobrepotencial", "x [mm]", "η [mV]")
                fig2.tight_layout(rect=[0, 0, 1, 0.94])
                archivo2 = SALIDA / f"P31_SOC{soc:.2f}_J{J:.0f}_delta_barrido.png"
                fig2.savefig(archivo2, dpi=80)
                plt.close(fig2)

            if modo == "delta":
                V, p, beta0 = primer_delta
            else:
                V, p, beta0 = barrido_completo(J, soc, modo, deltas[0])
            if modo == "secundaria":
                V_sec = V
            print(
                f"SoC={soc:.2f} | "
                f"J={J:.0f} A/m² | "
                f"modo={modo} | "
                f"V={V:.5f} V | "
                f"β0={beta0:.3e} m/s"
            )
            estilo = ESTILOS_MODO[modo]
            ax[0].plot(p["x_ca"] * 1e3, p["j_ca"] / 1e3, **estilo)
            ax[1].plot(p["x_ca"] * 1e3, p["eta_ca"] * 1e3, **estilo)

        if V_sec is not None and V_delta_list:
            resultados_eta_tm[(float(soc), float(J))] = (V_sec - np.array(V_delta_list)) * 1e3

        estilizar_eje(ax[0], "Distribución de corriente", "x [mm]", "j [kA/m³]")
        estilizar_eje(ax[1], "Distribución de sobrepotencial", "x [mm]", "η [mV]")
        fig.tight_layout(rect=[0, 0, 1, 0.94])
        archivo = SALIDA / f"P31_SOC{soc:.2f}_J{J:.0f}.png"
        fig.savefig(archivo, dpi=80)
        plt.close(fig)

fig_tm, ax_tm = plt.subplots(figsize=(7.5, 4.8))
for (soc_val, J_val), eta_tm_mV in resultados_eta_tm.items():
    estilo_tm = ESTILOS_ETA_TM[(soc_val, J_val)]
    ax_tm.plot(deltas * 1e6, eta_tm_mV, linewidth=2.0, markersize=6, **estilo_tm)

estilizar_eje(ax_tm, "Sobrepotencial de transferencia de masa (η_tm = V_sec − V)", "δ [µm]", "η_tm [mV]")
fig_tm.tight_layout()
fig_tm.savefig(SALIDA / "P31_eta_tm_vs_delta.png", dpi=80)
plt.close(fig_tm)
tiempo_total = time.perf_counter() - inicio_tiempo
tiempo_cpu = time.process_time() - inicio_cpu

#ram_max = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024**2
cpu_promedio = 100 * tiempo_cpu / tiempo_total

print("\n===== RECURSOS COMPUTACIONALES =====")
print(f"Tiempo total: {tiempo_total:.2f} s")
print(f"Tiempo CPU: {tiempo_cpu:.2f} s")
print(f"CPU promedio: {cpu_promedio:.2f} %")
#print(f"RAM máxima: {ram_max:.2f} MiB")


    

    