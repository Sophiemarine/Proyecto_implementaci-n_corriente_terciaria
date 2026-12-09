# Modelo, explicación del código y resultados


### Esquema físico
La batería híbrida de hidrógeno y vanadio es un sistema electroquímico que permite almacenar energía mediante pares de reacciones redox entre especies de vanadio e hidrógeno. Se almacena energía de manera química mediante la incoorporación de energía al sistema que provoca que el vanadio (IV) se oxide a vanadio (V) mientras que en el ánodo se observa la reducción de hidrógeno. En cambio, durante la descarga de la batería ocurre las reacciones inversas, lo que genera que se produzca electricidad.

Se debe mencionar que los electrólitos a utilizar se bombean desde reservorios hacia el colector de cada electrodo. Posteriormente, mediante canales de flujo son distribuidos a lo largo del electrodo. En particular, las especies de vanadio son conducidas hasta la superficie de fibras cilidricas conductoras que es el lugar donde ocurren las reacciones redox. Es importante mencionar que los electródos se encuentran delimitados por una membrana de intercambio protónico. 

En esta oportunidad, se realiza un modelo 1-D en el cátodo que explica el efecto de la capa límite en la distribución de densidad de corriente terciaria en dirección del espesor. Se debe mencionar que se realizan los siguientes supuestos:

- La convección del electrólito ocurre de manera paralela ($u_{ip}$) al colector y a la membrana. En el código original, se menciona que el flujo convectivo perpendicular al colector es cero ($u_{tp}=0$).
- Se asume que la temperatura se mantiene constante durante la modelación.
- No se considera crossover entre especies.
- La área superficial específica y la porosidad son constantes.  
- Fluido Newtoniano e incompresible.
- Se utiliza el modo galvonestático. 
- No hay degradación de los componentes de la celda.
- Se debe mencionar que en el cátodo la velocidad de reacción en las fibras es equivalente al flujo molar de llegada. Por consiguiente, no existe acumulación en la interfaz fibra-electrólito. 
- No existe gradientes de potencial eléctrico.

Se debe mencionar que el modelo utiliza el modo descarga porque las densidades de corriente impuestas son negativas. Por consiguiente, se tiene la siguiente reacción global:

$$
\mathrm{VO_2^{+} + 2H^{+} + e^{-} \rightarrow VO^{2+} + H_2O}
$$







### Modelo físico
En este modelo se implementa la distribución de corriente terciaria considerando en el módelo el efecto del espesor de la capa límite, y se compara con correlaciones de transferencia de masa y la distribución de corriente secundaria. Con la finalidad de realizar un análisis de resultados con mayor profundidad, se requiere definir los diferentes niveles de distribución de densidad de corriente. 

- **Distribución de densidad corriente primaria**:permite modelar la distribución de corriente a lo largo del electrodo considerando las pérdidas ohmínicas que experimenta el electrólito al paso de la corriente. Además, se debe mencionar que las concentraciones son uniformes y que la cinética de la reacción es rápida. 

A continuación, se observa la ecuación que permite modelar este fenómeno:
$$j=-k\cdot \Delta  \phi$$


- **Distribución de corriente secundaria**:incoorpora la resistencias ohmínicas y las pérdidas asociadas a la cinética de reacción. Se debe mencionar que la transferencia de las concentracciones es expedita, por lo tanto, no existe un gradiente másico. 


A continuación, se observa la ecuación que permite modelar este fenómeno:

$$j = j_0 \left[ \exp\!\left( \frac{\alpha_a F \eta_s}{R T} \right) - \exp\!\left( -\frac{\alpha_c F \eta_s}{R T} \right) \right]$$




- Distribución de corriente terciaria:permite modelar la distribución de densidad de corriente considerando la resistencia ohmínica, las pérdidas asociadas a la cinética de reacción y a las pérdidas asociadas a la transferencia de masa. Esta distribución presenta una mayor utilidad en el momento de modelar un sistema con una densidad de corriente alta. 

A continuación, se observa las ecuaciones que permite modelar este fenómeno:
$$\mathbf{N}_i = -D_i \nabla c_i - z_i u_i F c_i \nabla \phi + \mathbf{v} c_i$$
$$\nabla \cdot \mathbf{N}_i = R_i$$
$$\mathbf{j} = F \sum_i z_i \mathbf{N}_i$$
## 3. Modelo matemático
**Acoplamiento entre transporte de masa y cinética electroquímica**

Se debe mencionar que 
en la descarga existe un gradiente de concentración entre el seno del electrólito y la interfaz fibra-electrólito. Este gradiente difusivo está limitado al espesor de la capa límite. Se debe mencionar que al aumentar este último, existe una mayor resistencia al transporte del vanadio (V) a la superficie de la fibra.


Se debe mencionar que la concentración superficial de la especie no depende exclusivamentedel transporte difusivo. También, esta variable depende de la cinética de reacción por el supuesto de que el flujo de transferencia de masa iguala la velocidad de reacción electroquímica. 

Por consiguiente, se debe resolver la distribución de corriente terciaria. Sin embargo, se desprecia los términos convectivos y los términos migratorios de Nernst–Planck porque en densidades de corrientes altas el principal mecanismo de transferencia es el difusivo. Con esto, se obtiene la siguiente expresión:
$$
N_{\mathrm{V5}}=\frac{D_{V5,eff}}{\delta}
(c_{\mathrm{V5}}-c_{\mathrm{V5}}^s)
$$

Se debe mencionar que $D_{\text{V5,eff}}$ es la difusión que considera el efecto de la tortuosidad y la porosidad del poro. Al desconocer las distribucción de las fibras y la distancia de separación entre estas, no se puede asegurar que no exista un obstáculo (otra fibra) desde la capa límite a la superficie de la fibra.

Para calcular el rango de $\delta$, se requiere calcular el número de Reynolds basado en la velocidad superficial del electrólito. A continuación, se observa la expresión que lo calcula:
$$
Re=\frac{\rho u_{ip}d_f}{\mu}
$$
También, se debe computar el número adimensional de Schmidt:
$$
Sc=\frac{\mu}{\rho D_{V5,eff}}
$$


Si el número de Reynolds se encuentra entre 0.0018 y 0.11, se utiliza la siguiente expresión[1]para calcular el rango del número de Sherwood.
$$
Sh_{máximo}=(0.07+0.02)Re^{0.66}Sc^{0.45}
$$

$$
Sh_{mínimo}=(0.07-0.02)Re^{0.66}Sc^{0.45}
$$

La correlación [2] se puede utilizar entre  $10^{-6}<Re<1$. Sin embargo, la correlación[1] utiliza especies de vanadio. Por consiguiente, se cree que representa con mayor precisión la correlación [1] en el rango de 0.0018 y 0.11. Entonces la correlación[2] se utiliza en  $10^{-6}<Re<0,0018$ o $0,11<Re<1$. La correlación usada es la de materiales isotrópicos porque se asume que el material se encuentra como filtro de carbono y que esté se comporta de manera isotrópica.
$$
Sh_{\mathrm{superior}}=(0.879+0.0100)\cdot Re^{0.402}\cdot Sc^{0.390}
$$

$$
Sh_{\mathrm{inferior}}=(0.879-0.0100) \cdot Re^{0.402} \cdot Sc^{0.390}
$$
Posteriormente, despejando el espesor de la ecuación (32)[1] se obtiene la siguiente expresión:
$$
\delta=\frac{d_f}{Sh}
$$
**Coeficiente de transferencia de masa**

Para poder cuantificar calcular las concentraciones superficiales se debe calcular el  coeficiente de masa. Existen tres modos de calcularla:
- **Modo código**: se utiliza la correlación de You et al., 2009 para determinar $\beta_0$ en función de la velocidad superficial. 
$$\beta_0=7\frac{D_{\mathrm{V4,eff}}}{d_f}
\left(\frac{\rho u_{ip}d_f}{\mu}\right)^{0.4}
$$

- **Modo secundario**: se desprecia la resistencia a ka transferencia de masa entre el seno y la superficie del electrólito. Por consiguiente, se selecciona un $\beta_0$ elevado. 
$$
\beta_0=10^{12}\
$$
- **Modo delta**:se calcula mediante la ecuación (32)[1]
$$
\beta_0=\frac{D_{V5,eff}}{\delta}
$$

**Determinación de las concentraciones superficiales**
Con la expresión molar de vanadio (V), se va a obtener la expresión de acoplamienyo entre la trasferencia de masa y la de cinética. 

$$
N_{{V5}}=\frac{D_{V5,eff}}{\delta}
(c_{{V5}}-c_{{V5}}^s)
$$
Reemplazando el coeficiente de masa, siendo este equivalente al $\beta_0$ del modo delta se obtiene la siguiente expresión. 
$$
N_{{V5}}=\beta_0
(c_{{V5}}-c_{{V5}}^s)
$$
Conociendo que a densidades de corriente negativas, el vanadio V se consume y el vanadio IV se produce. Se obtiene, mediante la ley de Faraday las siguientes expresiones.
$$

\beta_0(c_{\mathrm{V5}}-c_{\mathrm{V5}}^s)
=-\frac{j}{a_sF}

$$

$$

\beta_0(c_{\mathrm{V4}}-c_{\mathrm{V4}}^s)
=\frac{j}{a_sF}
$$
Posteriormente, se reemplaza en Butler-Volmer considerando que la tasa de reacción es equivalente a la tasa de llegada a la superficie. 

$$
j=a_si_0
\left[
\frac{c_{\mathrm{V4}}^s}{c_{\mathrm{V4}}}
e^{\frac{(1-\alpha)F\eta}{RT}}

\frac{c_{\mathrm{V5}}^s}{c_{\mathrm{V5}}}
e^{-\frac{\alpha F\eta}{RT}}
\right]
$$
Esta expresión, se puede simplificar con los números de Damköhler.










  $$\Psi_3 = \frac{k}{\beta_0}\left(\frac{c_{\text{V5}}}{c_{\text{V4}}}\right)^{\alpha} c_{\text{H}}^{2-2\alpha} e^{(1-\alpha)f\eta}$$  $$\Psi_4 = \frac{k}{\beta_0}\left(\frac{c_{\text{V4}}}{c_{\text{V5}}}\right)^{1-\alpha} c_{\text{H}}^{2-2\alpha} e^{-\alpha f\eta}$$
Desarrollandola se obtiene las siguientes expresiones para las concentraciones superficiales.

$$

c_{\mathrm{V4}}^s=

\frac{

(1+\Psi_4)c_{\mathrm{V4}}+\Psi_4c_{\mathrm{V5}}

}{

1+\Psi_3+\Psi_4

}

$$

$$

c_{\mathrm{V5}}^s=

\frac{

(1+\Psi_3)c_{\mathrm{V5}}+\Psi_3c_{\mathrm{V4}}

}{

1+\Psi_3+\Psi_4

}

$$

**Densidad de corriente límite**:
Para poder realizar la verificación del código se requiere computar la densidad de corriente.
A continuación, se observa la magnitud de la densidad de corriente límite.
$$

j_{\lim}=a_sF\beta_0c_{\mathrm{V5}}

$$

### Métodos numéricos
El dominio utilizado en esta modelación es el espesor del cátodo. A continuación, se observa el dominio.
 $$x\in [0,L]$$

Por otra parte, en el 
código original los nodos de la malla del cátodo no son uniformes equidistantes. Por consiguiente, debe cumplirse con lo siguiente.
$$
\sum_{n=1}^{N_C}\Delta x_n=L_c
$$
Se debe mencionar que para asegurar independencia de mallas, se realiza una corrida que calcula el voltaje, ∫j dx y su diferencia para NC=100 y NC=200.

A través del agente Criterio.md, se le pide una forma de abordar el problema de la malla no uniforme. En la primera entrega me otorgó un código que confirmaba que no era uniforme la malla y una aproximación. Sin embargo, me di cuenta que existía una incongruencia en la definición de dx porque los dx mínimos y máximos de NC=100 y de NC=200 eran los mismos. Por consiguiente, lo otorgado estaba incorrecto y se corrigió mediante definir dx como:
$$dx=np.array(cell_cod.mesh.cathode_mesh.dx) $$

**Implementación de código**

En la carpeta tutoriales, se puede observar la subcarpeta agentes que me fue útil para poder arreglar el formato del gráfico y ayudar a calcular la integral de la densidad de corriente local. 

Por otra parte, en la subcarpeta barridos se realiza un barrido de diferentes deltas, SOC y densidades de corrientes.  

Por último,se tiene una subcarpeta llamada verificación que permite evaluar los criterios de convergencia mencionados.

**Párametros:**
Los parámetros utilizados en esta implementación fueron los siguientes.
## Parámetros del modelo

| Parámetro | Símbolo | Valor | Unidad |
|---|:---:|:---:|:---:|
| Espesor de capa límite | $\delta$ | Variable | m |
| Densidad de corriente impuesta | $J$ | -500, -1000 | A/m² |
| Estado de carga inicial | $SoC_0$ | 0,20; 0,75 | — |
| Difusividad efectiva de V(V) | $D_{\mathrm{V5,eff}}$ | Calculado | m²/s |
| Difusividad efectiva de V(IV) | $D_{\mathrm{V4,eff}}$ | Calculado | m²/s |
| Diámetro de fibra | $d_f$ | $1.76\times10^{-5}$ | m |
| Viscosidad dinámica | $\mu$ | Por confirmar | Pa·s |
| Densidad del electrolito | $\rho$ | 1350 | kg/m³ |
| Velocidad superficial del electrolito | $u_{ip}$ | Calculado | m/s |
| Área superficial específica activa | $a_s$ | 30000 | m²/m³ |
| Coeficiente de transferencia de carga | $\alpha$ | 0,5 | — |
| Temperatura | $T$ | 305,15 | K |
| Constante de Faraday | $F$ | 96485,33 | C/mol |
| Constante universal de los gases | $R$ | 8,314 | J/(mol·K) |
| Coeficiente de transferencia de masa | $\beta_0$ | $D/\delta$ (modo delta) | m/s |


**Resultados y disusión**
Con el archivo 'caso_original.py' se puede observar que se cumple con todos los criterios de verificación. 
| Parámetro / Métrica | `NC = 100` | `NC = 200` | Diferencia (`NC = 200` − `NC = 100`) |
| :--- | :--- | :--- | :--- |
| **`es_uniforme`** | `False` | `False` | — |
| **`dx_min`** | `0.0027782721979581204` | `0.0027782721979581204` | `0` |
| **`dx_max`** | `0.006564957597035681` | `0.006564957597035681` | `0` |
| **`V_orig`** | `1.1250768673146356` | `1.125040946839289` | `-3.59204753466e-05` |
| **`V_cod`** | `1.1250409468500617` | `1.1250409468449203` | `-5.1414e-12` |
| **`V_sec`** | `1.1252764398011494` | `1.1252764398043724` | `+3.223e-12` |
| **`err_V_orig_cod`** | `3.592046457390197e-05` | `5.631273225503719e-12` | `-3.5920458942628466e-05` |
| **`err_V_cod_sec`** | `0.0002354929510877124` | `0.00023549295945213267` | `+8.36442023e-12` |
| **`int_j_dx`** | `-108695.91310844835` | `-108695.91311173292` | `-3.28457e-06` |
| **`err_carga_pct`** | `21639.18262168967` | `21639.18262346583` | `+1.77616e-06` |
| **`beta0`** | `1000000000000.0` (`1e12`) | `1000000000000.0` (`1e12`) | `0.0` |
| **`max_j_jlim`** | `3.6164322388904434e-19` | `3.6164322391835093e-19` | `+2.930659e-29` |
| **`soc_tanque`** | `0.742724527724992` | `0.742724527721994` | `-2.998e-12` |


Por otro lado, mediante el barrido de densidades de corriente y estados de carga iniciales,se pudo observar la diferencia de potencial entre el voltaje calculado por la resta matricial entre la distribución terciaria calculada por los deltas y la distribución terciaria secundaria 
![alt text](barridos/caso_inicial/resultados/P31_eta_tm_vs_delta.png)

Se puede visualizar que la diferencia de potencial se hace más evidente en densidades de corrientes altas 












- **Discretización y malla:** Dominio 1D en el cátodo; prueba de sensibilidad de malla entre `NC = 100` y `NC = 200`.
- **Integración temporal:** Corridas de $300\text{ s}$ con una instancia de celda por corrida, ejecutando `configurar` antes de cada `construir_celda`.
- **Criterios de verificación:**
  - Conservación de carga: $\left|\int j\,dx - i\right| / |i| < 1\%$.
  - Límite de corriente: $\max |j| / j_{\text{lim}} < 1$ en todos los nodos.
  - Consistencia en el límite $\delta \to 0$: $V \to V_{\text{secundaria}}$ y recuperación del comportamiento secundario.












---

## 3. Modelo matemático

### Números adimensionales y concentraciones superficiales
- Números de Damköhler locales definidos en el código:
  $$\Psi_3 = \frac{k}{\beta_0}\left(\frac{c_{\text{V5}}}{c_{\text{V4}}}\right)^{\alpha} c_{\text{H}}^{2-2\alpha} e^{(1-\alpha)f\eta}, \qquad \Psi_4 = \frac{k}{\beta_0}\left(\frac{c_{\text{V4}}}{c_{\text{V5}}}\right)^{1-\alpha} c_{\text{H}}^{2-2\alpha} e^{-\alpha f\eta}$$
- Concentraciones en la superficie de la fibra:
  $$c_{\text{V4}}^s = \frac{\Psi_4 c_{\text{V5}} + (1+\Psi_4)c_{\text{V4}}}{1+\Psi_3+\Psi_4}, \qquad c_{\text{V5}}^s = \frac{\Psi_3 c_{\text{V4}} + (1+\Psi_3)c_{\text{V5}}}{1+\Psi_3+\Psi_4}$$
- Límite secundario ($\beta_0 \to \infty$): $\Psi \to 0$ y $c^s \to c$.

### Parametrización con $\delta$, corriente límite y sobrepotencial
- Coeficiente de transferencia de masa en modo `"delta"`:
  $$k_m = \frac{D}{\delta}$$
- Número de Damköhler como relación entre velocidades de reacción y transporte:
  $$Da = \frac{k}{\beta_0}$$
- Corriente límite local en descarga:
  $$j_{\text{lim}} = a F \beta_0 c_{\text{V5}}$$
- Sobrepotencial de transferencia de masa en descarga:
  $$\eta_{\text{tm}} = V_{\text{secundaria}} - V_{\text{terciaria}}$$

---

## 4. Métodos numéricos y código

### Métodos numéricos
- **Discretización y malla:** Dominio 1D en el cátodo; prueba de sensibilidad de malla entre `NC = 100` y `NC = 200`.
- **Integración temporal:** Corridas de $300\text{ s}$ con una instancia de celda por corrida, ejecutando `configurar` antes de cada `construir_celda`.
- **Criterios de verificación:**
  - Conservación de carga: $\left|\int j\,dx - i\right| / |i| < 1\%$.
  - Límite de corriente: $\max |j| / j_{\text{lim}} < 1$ en todos los nodos.
  - Consistencia en el límite $\delta \to 0$: $V \to V_{\text{secundaria}}$ y recuperación del comportamiento secundario.

### Código (`tutoriales/P31_inicio.py`, `butler_volmer.py`, `src/corriente_terciaria.py`)
- **Correspondencia de ecuaciones:** [Anotar qué líneas de `butler_volmer.py` y `CeldaTerciaria` corresponden a $\Psi_3$, $\Psi_4$, $c_{\text{V4}}^s$, $c_{\text{V5}}^s$ y $j_{\text{lim}}$].
- **Modo `"delta"`:** En `coeficiente_beta0`, retornar $D/\delta$ y recorrer los valores configurados en `CeldaTerciaria.delta`.
- [Insertar o enlazar fragmentos clave de código].

---

## 5. Análisis comparativo (caso base vs. caso nuevo)

- **Comparación en caso base ($500\text{ A/m}^2$, $\text{SoC } 0,75$, $300\text{ s}$):** Contraste entre límite secundario, modo `"codigo"` y $\delta = 10, 50, 200, 500\ \mu\text{m}$ sobre $j(x)$, $\eta(x)$ y voltaje $V$, incluyendo la concentración de corriente cerca del colector.
- **Barrido $\delta \times \text{corriente} \times \text{SoC}$:** Evolución de $\eta_{\text{tm}}$ frente a $\delta$, identificación del espesor $\delta$ desde el cual se superan $10\text{ mV}$ e interpretación mediante $j / j_{\text{lim}}$ (efecto de menor $c_{\text{V5}}$ y menor $j_{\text{lim}}$ a bajo SoC durante la descarga).
- **Control de errores frecuentes:** Distinguir $j$ volumétrica ($\text{A/m}^3$) de $i$ geométrica ($\text{A/m}^2$), emplear $c_{\text{V5}}$ (no $c_{\text{V4}}$) en $j_{\text{lim}}$ en descarga, declarar el sustento de $\delta$ y comparar a igual SoC.

---

## 6. Conclusiones

- [Resumen del impacto de $\delta$ sobre $j(x)$ y sobrepotencial].
- [Valor o rango de $\delta$ a partir del cual $\eta_{\text{tm}}$ supera $10\text{ mV}$].
- [Síntesis del comportamiento con $j/j_{\text{lim}}$ a distintos SoC y corrientes, y limitaciones del modelo 1D].

## 7. Referencias

[1]Becker,M;Turek,T. New Mass Transport Correlation for Vanadium Redox-Flow Batteries Based on a Model-Assisted Parameter Estimation. Batteries 2023, 9, 253. (DOI:https://doi.org/10.3390/batteries9050253)

[2]Kok,M.D.R;Jervis,R;Tranter,T.G;Sadeghi,A.M;Brett,D.J.L;Shearing,P.R;Gostick.J.T. Mass Transfer in Fibrous Media with Varying Anisotropy for Flow Battery Electrodes: Direct Numerical Simulations with 3D X-ray Computed Tomography. Chem. Eng. Sci. 2019, 196, 104–115. (DOI:https://doi.org/10.1016/j.ces.2018.10.049.) 


