"""
P31 — Distribución de corriente terciaria en el cátodo (punto de partida)
=========================================================================




Qué hace este script (tutoriales/src/corriente_terciaria.py):
  - Estima el espesor de capa límite difusiva δ a partir de correlaciones de Becker y Turek (2023) y Kok (2018).
  - Calcula la distribución de corriente en el cátodo usando el modelo terciario (β0 = D/δ).
  - Construye la celda y resuelve el modelo terciario para diferentes valores de δ, J y SoC.

"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from iiq3843_utils import *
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
    

    def corriente_limite(self,c_V5,F):
        """Función que calcula la corriente límite de la celda en método descarga.
        La corriente límite ocurre cuando la concentración superficial de la especie que se consume es equivalente a cero. 
        Recibe: 
        c_V5:la concentración de vanadio (V) en el determinado estado de carga.
        Retorna:
        j_lim: densidad de corriente límite en el determinado estado de carga.
        """
        area_superficial,beta_cero= self.cathode.specific_surface_area, self.coeficiente_beta0
        j_lim=area_superficial*beta_cero*F*c_V5
        return j_lim
    


    

class Celda_modificada(CeldaTerciaria):
    #Se crea una clase con los mismos parámetros y atributos de CeldaTerciaria.
    #Se hace esto para poder modificar el valor de J_impuesto y delta sin que haya problemas de que se sobreescriba la clase original. 
    J_impuesta = 0.0
    modo = "delta"
    delta = 50e-6

def construir_celda_terciaria( soc, J, modo="delta", delta=50e-6,nC=200,nM=60):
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
    configurar(T_C=32.0, NC=nC, NM=nM)
    #Se construye la celda terciaria con los parámetros de entrada.
    cell, y0, yp0 = construir_celda(float(soc),"galvanostatico",float(J),clase=Celda_modificada)
    return cell, y0, yp0