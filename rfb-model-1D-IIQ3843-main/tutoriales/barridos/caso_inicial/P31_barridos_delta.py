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
for soc in SOCs:#barrido de diferentes estados de carga
    for J in densidades_corriente:#barrido de diferentes densidades de corriente
      fig, ax = plt.subplots(1, 2, figsize=(11, 4))
      fig2, ax2 = plt.subplots(1, 2, figsize=(11, 4))
      for modo in modos:
        if modo == "delta":
            for delta in deltas:#barrido de diferentes espesores de capa límite
                V,p,beta0=barrido_completo(J, soc, modo, delta)
                print(
                                      f"SoC={soc:.2f} | "
                                      f"J={J:.0f} A/m² | "
                                      f"delta={delta*1e6:.1f} µm | "
                                      f"V={V:.5f} V | "
                                      f"β0={beta0:.3e} m/s"
                                  )
                label = f"delta={delta*1e6:.1f} µm"
                fig2.suptitle(f"Distribución de corriente y sobrepotencial | SoC={soc:.2f} | J={J:.0f} A/m²")
                ax2[0].plot(p["x_ca"] * 1e3, p["j_ca"] / 1e3, label=label)
                ax2[0].set(
                    title="Distribución de corriente",
                    xlabel="x [mm]",
                    ylabel="j [kA/m³]"
                )
                ax2[1].set(
                    title="Distribución de sobrepotencial",
                    xlabel="x [mm]",
                    ylabel="η [mV]"
                )
                ax2[1].plot(p["x_ca"] * 1e3, p["eta_ca"] * 1e3, label=label)
                ax2[0].legend(); ax2[1].legend()
                fig2.tight_layout()
            archivo2 = SALIDA / (
                    f"P31_SOC{soc:.2f}_J{J:.0f}_delta{delta*1e6:.2f}um.png"
                )
            fig2.savefig(archivo2, dpi=200, bbox_inches="tight")
            plt.close(fig2)
        
        
        V,p,beta0=barrido_completo(J, soc, modo, deltas[0])
        print(                              f"SoC={soc:.2f} | "
                                      f"J={J:.0f} A/m² | "
                                      f"modo={modo} | "
                                      f"V={V:.5f} V | "
                                      f"β0={beta0:.3e} m/s"
                                  )
        
        ax[0].set_title(f"Distribución de corriente | SoC={soc:.2f} | J={J:.0f} A/m²")
        ax[1].set_title(f"Distribución de sobrepotencial | SoC={soc:.2f} | J={J:.0f} A/m²")
        ax[0].plot(p["x_ca"] * 1e3, p["j_ca"] / 1e3, label=modo)
        ax[0].set(
                title="Distribución de corriente",
                xlabel="x [mm]",
                ylabel="j [kA/m³]"
            )
        
        ax[1].set(
                title="Distribución de sobrepotencial",
                xlabel="x [mm]",
                ylabel="η [mV]"
            )
        ax[1].plot(p["x_ca"] * 1e3, p["eta_ca"] * 1e3, label=modo)
        fig.tight_layout()
        archivo = SALIDA / (
                            f"P31_SOC{soc:.2f}_J{J:.0f}.png"
                        )
        fig.savefig(archivo, dpi=200, bbox_inches="tight")
        plt.close(fig)



    

    