
from pathlib import Path
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from iiq3843_utils import *
import numpy as np
import matplotlib.pyplot as plt

from rfbmodel1D.cells.cell import Cell
SALIDA = Path("resultados"); SALIDA.mkdir(exist_ok=True)
from barridos.caso_inicial.P31_barridos_delta import *
import pandas as pd

NC = 200
dx=L/NC













# 1. Celda original sin subclase

configurar(T_C=32.0, NC=NC, NM=NM)

cell_original, y0, yp0 = construir_celda(

    SOC, "galvanostatico", J, clase=Cell

)

sol_original = integrar(cell_original, y0, yp0, tiempo)

y_original = sol_original.y[:, -1]

V_original = voltaje(cell_original, y_original)

p_original = perfiles(cell_original, y_original)

# 2. Celda modificada: modo codigo

cell_codigo, y0, yp0 = construir_celda_terciaria(

    SOC, J, modo="codigo"

)

sol_codigo = integrar(cell_codigo, y0, yp0, tiempo)

y_codigo = sol_codigo.y[:, -1]

V_codigo = voltaje(cell_codigo, y_codigo)

p_codigo = perfiles(cell_codigo, y_codigo)

# 3. Verificación de equivalencia

error_V = abs(V_codigo - V_original)

error_eta = np.max(np.abs(

    p_codigo["eta_ca"] - p_original["eta_ca"]

))

error_j = np.max(np.abs(

    p_codigo["j_ca"] - p_original["j_ca"]

))

