"""
P31 — Distribución de corriente terciaria en el cátodo (punto de partida)
=========================================================================
Guía: docs/proyectos/P31_corriente_terciaria.md

Hallazgo clave: rfbmodel1D YA incluye la limitación por transferencia de masa. En
rfbmodel1D/electrochem/butler_volmer.py, cathode_surface_concentrations() calcula las
concentraciones en la superficie de las fibras con un coeficiente β0 = k_m · u_ip^0,4
(correlación de You et al., 2009). Su proyecto la expone, la reemplaza por k_m = D/δ y compara.

Qué hace este script (ya funciona tal cual):
  - CeldaTerciaria: subclase de Cell cuya cinética catódica llama a un método propio
    concentraciones_superficie(); con modo "codigo" reproduce exactamente la base.
  - Compara el modelo del código con el límite secundario (β0 → ∞, c_s = c_bulk).
  - Verifica ∫ j dx = i.
Lo que usted programa (TODO): el modo "delta" (k_m = D/δ) y los barridos.

    python tutoriales/P31_inicio.py
"""
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

from iiq3843_utils import configurar, construir_celda, integrar, perfiles, voltaje
from rfbmodel1D.cells.cell import Cell

SALIDA = Path("resultados"); SALIDA.mkdir(exist_ok=True)
"""
P31 — Distribución de corriente terciaria en el cátodo
======================================================

Compara:
1. Modelo original (codigo).
2. Modelo secundario (sin limitación por transferencia de masa).
3. Modelo terciario (beta0 = D/delta).

Realiza barridos de:
- Espesor de capa límite (delta).
- Densidad de corriente aplicada (J).
- Estado de carga (SoC).
"""

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

from iiq3843_utils import configurar, construir_celda, integrar, perfiles, voltaje
from rfbmodel1D.cells.cell import Cell

SALIDA = Path("resultados")
SALIDA.mkdir(exist_ok=True)



class CeldaTerciaria(Cell):
    modo  = "codigo"     # "codigo" (You et al.), "secundaria" (β0 → ∞) o "delta" (D/δ, TODO)
    delta = 50e-6        # espesor de capa límite [m] para el modo "delta"

    def calcular_delta(self):
        """Calcula el espesor de capa límite difusiva δ [m] a partir de diferentes correlaciones extraidas del artículo de  Maik Becker y Thomas Turek (2023): New Mass Transport Correlation for Vanadium Redox-Flow Batteries Based on a Model-Assisted Parameter Estimation. (DOI:https://doi.org/10.3390/batteries9050253)
        Parámetros a considerar:
        En modo descarga:
        - D=self.cathode.D_V5_eff: Difusión efectiva de la especie V5 en el cátodo [m²/s].
        En modo carga:
        - D=self.cathode.D_V4_eff: Difusión efectiva de la especie V4 en el cátodo [m²/s].
        - d_f=self.d_f: Diámetro de la fibra de carbono [m].
        - mu=self.cathode.mu_ca: Viscosidad del electrolito en el cátodo [Pa·s].
        - rho=self.cathode.rho_ca: Densidad del electrolito en el cátodo [kg/m³].
        - u_ip=self.cathode.u_ip: Velocidad del electrolito en el cátodo [m/s] a lo largo de la fibra.
        -u_tp=self.cathode.u_tp: Velocidad del electrolito en el cátodo [m/s] a través de la fibra.
        -J_actual=self.J_impuesta: Corriente aplicada a la celda [A/m²].
        Retorna:
        -lista_delta: Lista de valores de espesor de capa límite difusiva δ [m] calculados para cada combinación de parámetros.  
          """
        df=self.d_f #Diámetro de la fibra de carbono [m].
        mu=self.cathode.mu_ca #Viscosidad del electrolito en el cátodo [Pa·s].
        u_ip=self.cathode.u_ip #Velocidad del electrolito en el cátodo [m/s] a lo largo de la fibra.
        J_actual=self.J_impuesta #Corriente aplicada a la celda [A/m²].
        rho=self.cathode.rho_ca #Densidad del electrolito en el cátodo [kg/m³].
        if self.J_impuesta < 0:
            # Al ser una corriente negativa, el modo de operación es de descarga. 
            # Por consiguiente, se utiliza la difusión de la especie V5 porque esta es la que se consume durante la descarga.  
            D = self.cathode.D_V5_eff
        elif self.J_impuesta > 0:
            # Al ser una corriente positiva, el modo de operación es de carga.
            # Por consiguiente, se utiliza la difusión de la especie V4 porque esta es la que se consume durante la carga.
            D = self.cathode.D_V4_eff
        # Números adimensionales
        Sc=mu/(rho*D) #Número de Schmidt.
        N_Reynolds = (rho * u_ip * df) / mu #Número de Reynolds.
        if 0.0018 < N_Reynolds < 0.11:#Rango de validez de la correlación de Becker y Turek (2023) para el cálculo del espesor de capa límite difusiva δ [m]. 
            print("Se utiliza la correlación de Becker y Turek (2023).")
            sh_superior=(0.07+0.02)*(N_Reynolds)**(0.66)*Sc**0.45
            sh_inferior=(0.07-0.02)*(N_Reynolds)**(0.66)*Sc**0.45
        elif 0.11 < N_Reynolds < 1:#Rango de validez de la correlación de Kok expuesta en Becker y Turek (2023) para el cálculo del espesor de capa límite difusiva δ [m]. Se selecciona esta cuando la correlación de Becker y Turek (2023) no es válida.
            # Se utiliza la correlación de Kok para materiales isontrópicos.
            #Autor de la correlación:Matthew D.R. Kok, Rhodri Jervis, Tom G. Tranter, Mohammad A. Sadeghi, Dan J.L. Brett, Paul R. Shearing, Jeff T. Gostick,
            #DOI: https://doi.org/10.1016/j.ces.2018.10.049.
            sh_superior=( 0.879 + 0.0100)* N_Reynolds**(0.402) * Sc**(0.390)
            sh_inferior=( 0.879 - 0.0100)* N_Reynolds**(0.402) * Sc**(0.390)
        elif 1e-6 <N_Reynolds <0.0018:
            #Rango de validez de la correlación de Kok expuesta en Becker y Turek (2023) para el cálculo del espesor de capa límite difusiva δ [m]. Se selecciona esta cuando la correlación de Becker y Turek (2023) no es válida.
            # Se utiliza la correlación de Kok para materiales isontrópicos.
            #Autor de la correlación:Matthew D.R. Kok, Rhodri Jervis, Tom G. Tranter, Mohammad A. Sadeghi, Dan J.L. Brett, Paul R. Shearing, Jeff T. Gostick,
            #DOI: https://doi.org/10.1016/j.ces.2018.10.049.
            sh_superior=( 0.879 + 0.0100)* N_Reynolds**(0.402) * Sc**(0.390)
            sh_inferior=( 0.879 - 0.0100)* N_Reynolds**(0.402) * Sc**(0.390)
        #Con la ecuación (32) de Becker y Turek (2023) se calcula el espesor de capa límite difusiva δ [m] a partir del número de Sherwood.
        delta_superior=df/sh_superior
        delta_inferior=df/sh_inferior
        lista_delta=[delta_superior,delta_inferior]
        
        return lista_delta


            

        
       

    def coeficiente_beta0(self):
        """Coeficiente de transferencia de masa β0 [m/s] usado en las concentraciones de superficie."""
        if self.modo == "codigo":                      # idéntico a cathode_surface_concentrations
            k_m = 7 * self.cathode.D_V4_eff / self.d_f * (self.d_f / (self.cathode.mu_ca / self.cathode.rho_ca))**0.4
            return k_m * self.cathode.u_ip**0.4
        if self.modo == "secundaria":
            return 1e12                                # c_s = c_bulk: sin limitación de masa
        if self.modo == "delta":
            # Corriente aplicada a la celda [A/m²] 
            J_actual = self.J_impuesta
            #Difusión efectiva en el cátodo [m²/s]
            if J_actual < 0:
                # Al ser una corriente negativa, el modo de operación es de descarga. 
                # Por consiguiente, se utiliza la difusión de la especie V5 porque esta es la que se consume durante la descarga.  
                D = self.cathode.D_V5_eff

            elif J_actual > 0:
                # Al ser una corriente positiva, el modo de operación es de carga.
                # Por consiguiente, se utiliza la difusión de la especie V4 porque esta es la que se consume durante la carga.
                D = self.cathode.D_V4_eff

            else:
                raise ValueError("La corriente aplicada debe ser distinta de cero")

            return D / self.delta

        raise ValueError(self.modo)


    def concentraciones_superficie(self, eta, c_V4, c_V5, c_H):
        """Copia de cathode_surface_concentrations con β0 reemplazable."""
        f, k_ca, a = self.F / (self.R * self.T), self.cathode.reaction_rate_constant, self.alpha_c
        beta_0 = self.coeficiente_beta0()
        eps = 1e-4
        c4 = np.sqrt(np.maximum(c_V4, 0)**2 + eps**2)
        c5 = np.sqrt(np.maximum(c_V5, 0)**2 + eps**2)
        cH = np.sqrt(np.maximum(c_H, 0)**2 + eps**2)
        P3 = (k_ca / beta_0) * (c5 / c4)**a * cH**(2 - 2 * a) * np.exp((1 - a) * f * eta)
        P4 = (k_ca / beta_0) * (c4 / c5)**(1 - a) * cH**(2 - 2 * a) * np.exp(-a * f * eta)
        cs4 = (P4 * c5 + (1 + P4) * c4) / (1 + P3 + P4)
        cs5 = (P3 * c4 + (1 + P3) * c5) / (1 + P3 + P4)
        return cs4, cs5, c4, c5

    def butler_volmer(self, eta, c, electrode):
        """Mismo Butler–Volmer volumétrico [A/m3] de electrochem/butler_volmer.py."""
        if electrode != "cathode":
            return super().butler_volmer(eta, c, electrode)
        F, f, a = self.F, self.F / (self.R * self.T), self.alpha_c
        NC = self.mesh.cathode_mesh.n_x
        cs4, cs5, c4, c5 = self.concentraciones_superficie(eta, c[:NC], c[NC:2*NC], c[2*NC:3*NC])
        cH = c[2*NC:3*NC]
        i0 = F * self.cathode.reaction_rate_constant * c5**(1 - a) * c4**a * cH**(2 - 2 * a)
        return self.cathode.specific_surface_area * i0 * (
            (cs4 / c4) * np.exp((1 - a) * f * eta) - (cs5 / c5) * np.exp(-a * f * eta))
    

class Celda_modificada(CeldaTerciaria):
    #Se crea una clase con los mismos parámetros y atributos de CeldaTerciaria.
    #Se hace esto para poder modificar el valor de J_impuesto y delta sin que haya problemas de que se sobreescriba la clase original. 
    J_impuesta = 0.0
    modo = "delta"
    delta = 50e-6

def construir_celda_terciaria( soc, J, modo="delta", delta=50e-6):
    """Construye y configura una celda terciaria en condición de operación galvanostática modificando la corriente, el modo y el espesor de la capa límite.
    Parametros de entrada:
    soc:Estado de carga de la celda. Es un float entre 0 y 1.
    J: Densidad de corriente aplicada a la celda. Es un float que tiene unidades de A/m².
    modo: Modo de cálculo del coeficiente beta de la celda. Puede ser "codigo", "secundaria" o "delta".
    delta: Espesor de la capa límite de la celda. Es un float que tiene unidades de metros.
    Retorna:
    cell: Objeto de la clase Celda modificada que representa la celda terciaria.
    y0: Condiciones iniciales de la celda.
    yp0: Derivadas iniciales de la celda.
    """
    # Se modifica los atributos de la clase Celda_modificada. 
    Celda_modificada.modo = modo 
    Celda_modificada.delta = float(delta)
    Celda_modificada.J_impuesta = float(J)
    # Se configura la celda con los parámetros de entrada.
    configurar(T_C=32.0, NC=100, NM=60)
    #Se construye la celda terciaria con los parámetros de entrada.
    cell, y0, yp0 = construir_celda(float(soc),"galvanostatico",float(J),clase=Celda_modificada)
    return cell, y0, yp0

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
    sol = integrar(cell, y0, yp0, 300.0)
    if sol.success==False:#Si no se logra la convergencia, se sigue con la siguiente combinación.
        print(f"No convergió: SoC={SOC}, J={densidad_corriente}, delta={deltas}")
        raise ValueError("No se encontró solución")
                
    y = sol.y[:, -1]# 
    p = perfiles(cell, y)

    beta0 = cell.coeficiente_beta0()
    V = voltaje(cell, y)
        
    return V,p,beta0


    
densidades_corriente=np.array([-500.0,-400.0, -1500.0,-1000.0,-2000.0, -100.0, -200.0]) #Lista de densidades de corriente a barrer. Unidades de A/m².
SOCs=np.array([0.2,0.4, 0.6, 0.75, 0.8]) #Lista de estados de carga a barrer. Float entre 0 y 1.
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



    

    

        archivo = SALIDA / (
        f"P31_SOC{soc:.2f}_J{J:.0f}_delta{deltas[-1]*1e6:.2f}um.png"
)
    fig.savefig(archivo, dpi=200, bbox_inches="tight")
    
    plt.show()
    plt.close(fig)
    print("Guardado en:", archivo.resolve())
"""
        ax[0].plot(p["x_ca"] * 1e3, p["j_ca"] / 1e3, label=modo)
        ax[1].plot(p["x_ca"] * 1e3, p["eta_ca"] * 1e3, label=modo)
    ax[0].set(xlabel="x [mm]", ylabel="j [kA/m3]"); ax[0].legend()
    ax[1].set(xlabel="x [mm]", ylabel="η [mV]"); ax[1].legend()
    fig.tight_layout(); fig.savefig(SALIDA / "P31_distribucion.png", dpi=110)
    fig.savefig(archivo, dpi=200)
    
                
    
    print("Guardado en:", archivo.resolve())
"""

        
     
