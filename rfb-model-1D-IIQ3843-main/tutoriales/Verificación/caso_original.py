import sys
from pathlib import Path
import numpy as np

ROOT = Path("/Users/sophiemarinedurandeau/.gemini/antigravity/worktrees/rfb-model-1D-IIQ3843-main/graficos_completados/rfb-model-1D-IIQ3843-main")
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tutoriales"))

from iiq3843_utils import *
from rfbmodel1D.cells.cell import Cell
from src.corriente_terciaria import construir_celda_terciaria
import pandas as pd
resultados=[]
SOC = 0.75
J = -500.0
NM = 60
tiempo = 300.0

F_CONST = 96485.33212  # C/mol

def verificar_nc(nc):
    # 1. Celda original (secundaria)
    configurar(T_C=32.0, NC=nc, NM=NM)
    cell_orig, y0, yp0 = construir_celda(SOC, "galvanostatico", J, clase=Cell)
    sol_orig = integrar(cell_orig, y0, yp0, tiempo)
    y_orig = sol_orig.y[:, -1]
    V_orig = voltaje(cell_orig, y_orig)
    p_orig = perfiles(cell_orig, y_orig)

    # 2. Celda terciaria modo codigo
    configurar(T_C=32.0, NC=nc, NM=NM)
    cell_cod, y0_c, yp0_c = construir_celda_terciaria(SOC, J, modo="codigo")
    sol_cod = integrar(cell_cod, y0_c, yp0_c, tiempo)
    y_cod = sol_cod.y[:, -1]
    V_cod = voltaje(cell_cod, y_cod)
    p_cod = perfiles(cell_cod, y_cod)

    # 3. Celda terciaria modo secundaria
    configurar(T_C=32.0, NC=nc, NM=NM)
    cell_sec, y0_s, yp0_s = construir_celda_terciaria(SOC, J, modo="secundaria")
    sol_sec = integrar(cell_sec, y0_s, yp0_s, tiempo)
    y_sec = sol_sec.y[:, -1]
    V_sec = voltaje(cell_sec, y_sec)

    # Malla no uniforme: dx_ca
    dx = p_cod["dx_ca"]
    x = p_cod["x_ca"]
    es_uniforme = np.allclose(dx, dx[0], rtol=1e-6)
    int_j_dx = float(np.sum(p_cod["j_ca"] * dx))
    err_carga_pct = abs(int_j_dx - J) / abs(J) * 100.0

    # j_lim en descarga usando c_V5
    a_v = float(cell_cod.cathode.specific_surface_area)
    beta0 = float(cell_cod.coeficiente_beta0())
    j_lim = a_v * F_CONST * beta0 * p_cod["c_V5"]
    j_lim_ratio = float(np.max(np.abs(p_cod["j_ca"]) / j_lim))
    
    return {
        "NC": nc,
        "es_uniforme": es_uniforme,
        "dx_min": float(np.min(dx)),
        "dx_max": float(np.max(dx)),
        "V_orig": V_orig,
        "V_cod": V_cod,
        "V_sec": V_sec,
        "err_V_orig_cod": abs(V_cod - V_orig),
        "err_V_cod_sec": abs(V_cod - V_sec),
        "int_j_dx": int_j_dx,
        "err_carga_pct": err_carga_pct,
        "beta0": beta0,
        "max_j_jlim": j_lim_ratio,
        "soc_tanque": p_cod["tanque"]["soc"],
    }

for nc in [100, 200]:
    res = verificar_nc(nc)
    resultados.append(res)

    print(res)
tabla = pd.DataFrame(resultados)

print(tabla.T.to_string())

tabla.to_csv(SALIDA / "P31_verificacion.csv", index=False)
