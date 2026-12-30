# R1.3 · Diccionario de datos y especificación de las 49 variables

**Corte técnico verificado:** 30-12-2026 (`cccc75e`, contraste directo con `src/tfg/evaluation/matriz_hm.py`, `src/tfg/features/hm_derived.py`, `src/tfg/data/scoring.py`, `src/tfg/data/target_candidates.py`, `src/tfg/custodia/flujo_test.py` y `FORMULARIO_A_SPEC_V1.json` v1.2).  
**Sustituye como referencia vigente a:** `FLUJO_HM_TEST.md` (que documentaba la versión E3 de 46 columnas).  
**Estado metodológico:** matriz `X` de **49 columnas provisionales** y objetivo `M05_025` provisional pendientes de ratificación formal con el tutor (`q_sem = None`, `ratified = False`).

---

## 1. Explicación sencilla: de las respuestas del formulario a `X` e `y`

Cada relación elegible nace de **dos respuestas privadas** del Formulario A v1.2 (una del hombre `H` y otra de la mujer `M`, cada una con 80 preguntas organizadas en 27 secciones). El procesamiento sigue una separación estricta en dos mitades que nunca se mezclan:

- **Bloque T0 (antes de empezar la relación) → entra en `X`:** personalidad (`TIPI-SPA v2`), apego previo (`ECR-12`), valores, proyecto vital, intereses, rutinas, estilo de conflicto y preferencias. A partir de esos dos perfiles individuales se calculan primero **50 derivados de pareja** (`hm_derived.py`), se eligen **29 predictores relacionales** y se proyectan exactamente en **49 columnas en `matriz/X.csv`**.
- **Bloque T1 (cómo fue la relación en conjunto) → entra solo en `y` y `M01`:** la escala de satisfacción `RAS-7` (`A73`–`A79`) sirve únicamente para calcular el objetivo provisional **`M05_025`** (`matriz/y.csv`) y la referencia **`M01`** (`matriz/M01.csv`). **Ninguna variable de T1, ninguna fecha ni ningún identificador entra jamás en `X`.**

### Por qué son 49 columnas (`46 + 3`) y cómo se reparten

La proyección en `src/tfg/evaluation/matriz_hm.py` (`X_COLUMNAS`) parte de las **46 columnas canónicas** de la Entrega 3 (`00..45`) y añade **3 indicadores explícitos** incorporados en `P2.01` (`DISC-02`/`DISC-03`, índices `46..48`) para no confundir nunca una indecisión o una primera relación sin bloque de apego con una omisión accidental:

| Grupo en `X.csv` | Índices | Cantidad | Tratamiento en `desarrollo/pliegue_k/` |
| --- | --- | ---: | --- |
| Diferencias absolutas T0 (5 Big Five + 2 Apego + 8 Valores) | `00`–`14` | 15 | **En `CONTINUAS`:** estandarizadas por pliegue (`(x − media) / pstdev`). `05` y `06` se imputan antes con la mediana del train si `ausente_apego_bloque = 1`. |
| Acuerdos confirmados de proyecto vital | `15`–`17` | 3 | **Binarias `{0, 1}`:** no se estandarizan. |
| Ajustes y semejanzas T0 (Jaccard, edad, distancia, ocio, mascotas, rutina, familia, ritmo) | `18`–`27` | 10 | **En `CONTINUAS`:** estandarizadas por pliegue. `18` (`jaccard_intereses`) se imputa antes con la mediana del train si `ausente_jaccard = 1`. *(Nota técnica: `22` `ajuste_mascotas` toma `{0, 1}` en `matriz/X.csv` pero se incluye en el bloque `CONTINUAS` al estandarizar pliegues.)* |
| Combinación simétrica de estilos de conflicto (`bl_*`, one-hot) | `28`–`42` | 15 | **Binarias `{0, 1}`:** no se estandarizan; suman exactamente `1` por fila. |
| Indicadores base de indecisión / ausencia (E3) | `43`–`45` | 3 | **Binarias `{0, 1}`:** `indecision_hijos`, `indecision_matrimonio`, `ausente_jaccard`. No se estandarizan. |
| Indicadores explícitos `P2.01` (`DISC-02`/`DISC-03`) | `46`–`48` | 3 | **Binarias `{0, 1}`:** `indecision_modelo_relacion`, `indecision_mascotas`, `ausente_apego_bloque`. No se estandarizan. |
| **Total `X_COLUMNAS`** | **`00`–`48`** | **49** | **25 columnas en `CONTINUAS` + 24 binarias.** |

---

## 2. Reglas previas de puntuación individual T0 (`scoring.py`)

Antes de construir los derivados de pareja, las dos escalas psicométricas T0 se puntúan **sin imputar ítems faltantes y sin redondeo intermedio** (`src/tfg/data/scoring.py`):

- **TIPI-SPA v2 (10 ítems, escala 1–7, `A19`–`A28`):** cada rasgo promedia 2 ítems (invirtiendo los negativos con $8 - x$). Si falta cualquiera de los 2 ítems, la dimensión queda en `None` y el episodio pasa a `REVISION_T0`.
  - `big_five_e` (Extraversión): `tipi_01` (`A19`) y $8 - \text{tipi\_06}$ (`A24`).
  - `big_five_a` (Afabilidad): $8 - \text{tipi\_02}$ (`A20`) y `tipi_07` (`A25`).
  - `big_five_c` (Responsabilidad): `tipi_03` (`A21`) y $8 - \text{tipi\_08}$ (`A26`).
  - `big_five_n` (Neuroticismo): `tipi_04` (`A22`) y $8 - \text{tipi\_09}$ (`A27`).
  - `big_five_o` (Apertura): `tipi_05` (`A23`) y $8 - \text{tipi\_10}$ (`A28`).
- **Spanish ECR-12 orden 2023 (12 ítems, escala 1–7, `A29`–`A40`):**
  - `apego_ansiedad`: media de `ecr12_02, 03, 07, 08, 10, 12` (`A30, A31, A35, A36, A38, A40`).
  - `apego_evitacion`: media de `ecr12_01, 04, 05, 06, 09` y $8 - \text{ecr12\_11}$ (`A29, A32, A33, A34, A37, A39`).
  - **Regla `DISC-02` (primera relación):** si al menos uno de los dos miembros deja **vacío el bloque S08 completo (0/12 ítems)** y el otro lo tiene completo (12/12) o también vacío (0/12), el episodio **no** se descarta: `dif_abs_apego_ansiedad` y `dif_abs_apego_evitacion` quedan en `None` en `matriz/X.csv` y `ausente_apego_bloque = 1`. En cambio, una omisión **parcial** (p. ej. 10/12 ítems) bloquea el episodio como `REVISION_T0`.

---

## 3. Diccionario completo de las 49 columnas de `X.csv`

Verificado directamente sobre `X_COLUMNAS`, `CONTINUAS`, `linaje()` y `codificar_t0()` en `src/tfg/evaluation/matriz_hm.py` y `src/tfg/features/hm_derived.py`.

| # | Columna en `X.csv` | Tipo (`pliegue`) | Preguntas Formulario A v1.2 (H y M) | Transformación / fórmula exacta | Dominio en `X.csv` | Valores ausentes | Pruebas |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 00 | `dif_abs_big_five_o` | Continua (escalada) | `A23` (`tipi_05`), `A28` (`tipi_10`) | $|O_H - O_M|$ desde medias exactas TIPI Apertura | `[0, 6]` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 01 | `dif_abs_big_five_c` | Continua (escalada) | `A21` (`tipi_03`), `A26` (`tipi_08`) | $|C_H - C_M|$ desde medias exactas TIPI Responsabilidad | `[0, 6]` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 02 | `dif_abs_big_five_e` | Continua (escalada) | `A19` (`tipi_01`), `A24` (`tipi_06`) | $|E_H - E_M|$ desde medias exactas TIPI Extraversión | `[0, 6]` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 03 | `dif_abs_big_five_a` | Continua (escalada) | `A20` (`tipi_02`), `A25` (`tipi_07`) | $|A_H - A_M|$ desde medias exactas TIPI Afabilidad | `[0, 6]` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 04 | `dif_abs_big_five_n` | Continua (escalada) | `A22` (`tipi_04`), `A27` (`tipi_09`) | $|N_H - N_M|$ desde medias exactas TIPI Neuroticismo | `[0, 6]` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 05 | `dif_abs_apego_ansiedad` | Continua (escalada) | `A30, A31, A35, A36, A38, A40` (`ecr12_02,03,07,08,10,12`) | $|\text{Anx}_H - \text{Anx}_M|$ desde medias ECR-12 | `[0, 6]` o vacío | Vacío solo si `ausente_apego_bloque=1`; mediana train en pliegues | `test_flujo_hm`, `test_p2_06_p2_07` |
| 06 | `dif_abs_apego_evitacion` | Continua (escalada) | `A29, A32, A33, A34, A37, A39` (`ecr12_01,04,05,06,09,11`) | $|\text{Evi}_H - \text{Evi}_M|$ desde medias ECR-12 | `[0, 6]` o vacío | Vacío solo si `ausente_apego_bloque=1`; mediana train en pliegues | `test_flujo_hm`, `test_p2_06_p2_07` |
| 07 | `dif_abs_valor_familia` | Continua (escalada) | `A50` (`valor_familia`, 1–5) | $|v_H - v_M|$ | `{0, 1, 2, 3, 4}` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 08 | `dif_abs_valor_independencia` | Continua (escalada) | `A51` (`valor_independencia`, 1–5) | $|v_H - v_M|$ | `{0, 1, 2, 3, 4}` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 09 | `dif_abs_valor_aventura` | Continua (escalada) | `A52` (`valor_aventura`, 1–5) | $|v_H - v_M|$ | `{0, 1, 2, 3, 4}` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 10 | `dif_abs_valor_crecimiento_personal` | Continua (escalada) | `A53` (`valor_crecimiento_personal`, 1–5) | $|v_H - v_M|$ | `{0, 1, 2, 3, 4}` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 11 | `dif_abs_valor_estabilidad` | Continua (escalada) | `A54` (`valor_estabilidad`, 1–5) | $|v_H - v_M|$ | `{0, 1, 2, 3, 4}` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 12 | `dif_abs_valor_salud` | Continua (escalada) | `A55` (`valor_salud`, 1–5) | $|v_H - v_M|$ | `{0, 1, 2, 3, 4}` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 13 | `dif_abs_valor_situacion_economica` | Continua (escalada) | `A56` (`valor_situacion_economica`, 1–5) | $|v_H - v_M|$ | `{0, 1, 2, 3, 4}` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 14 | `dif_abs_valor_vida_social` | Continua (escalada) | `A57` (`valor_vida_social`, 1–5) | $|v_H - v_M|$ | `{0, 1, 2, 3, 4}` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 15 | `coincide_modelo_relacion` | Binaria (fija) | `A41` (`modelo_relacion`) | `1` si ambos responden la misma opción definida; `0` si discrepan o si alguno marca `no_decidido` (activando col. `46`) | `{0, 1}` | Omisión (`None`) → `REVISION_T0` | `test_flujo_hm`, `test_p2_06_p2_07` |
| 16 | `acuerdo_confirmado_hijos` | Binaria (fija) | `A42` (`deseo_hijos`) | `1` si ambos coinciden (`si`/`si` o `no`/`no`); `0` si discrepan o si alguno marca `no_decidido` (activando col. `43`) | `{0, 1}` | Omisión (`None`) → `REVISION_T0` | `test_flujo_hm` |
| 17 | `acuerdo_confirmado_matrimonio` | Binaria (fija) | `A43` (`actitud_matrimonio`) | `1` si ambos coinciden sin indecisión; `0` si discrepan o si alguno marca `no_decidido` (activando col. `44`) | `{0, 1}` | Omisión (`None`) → `REVISION_T0` | `test_flujo_hm` |
| 18 | `jaccard_intereses` | Continua (escalada) | `A58` (filtro) y `A59` (13 intereses binarios, incl. mascotas) | $\frac{|I_H \cap I_M|}{|I_H \cup I_M|}$ sobre los 13 intereses | `[0, 1]` o vacío | Vacío si unión `0/0` (activa col. `45`); mediana train en pliegues. Falta de dato → `REVISION_T0` | `test_flujo_hm`, `test_contract_hm` |
| 19 | `ajuste_edad` | Continua (escalada) | `A13` (`edad`), `A64` (`preferencia_edad_min`), `A65` (`preferencia_edad_max`) | $\exp\left(-\frac{(d_H + d_M)/2}{2{,}0}\right)$, donde $d$ son los años fuera del intervalo `[min, max]` de la otra persona (`0` si sin límite) | `(0, 1]` | Falta `edad` → `REVISION_T0`. `min`/`max` en blanco = sin límite (`d=0`) | `test_flujo_hm`, `test_contract_hm` |
| 20 | `ajuste_distancia` | Continua (escalada) | `A16` (`distancia_declarada`, 0–4), `A66` (`distancia_maxima_km`, 0–5; `5`=sin límite) | $\exp\left(-0{,}7 \cdot \frac{e_H + e_M}{2}\right)$ con $e = \max(0, \text{tramo} - \text{límite})$ (`0` si límite `5`) | `(0, 1]` | Desacuerdo en `A16` → `REVISION_CONCORDANCIA`; falta límite → `REVISION_T0` | `test_flujo_hm`, `test_contract_hm` |
| 21 | `ajuste_ocio_nocturno` | Continua (escalada) | `A61` (`frecuencia_ocio_nocturno`, 0–4), `A68` (`preferencia_ocio_nocturno_pareja`, 0–4) | $\sqrt{i_H \cdot i_M}$ con $i_H = 1 - \frac{|\text{real}_M - \text{pref}_H|}{4}$ (análogo $i_M$) | `[0, 1]` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 22 | `ajuste_mascotas` | Continua* (escalada en pliegue) | `A69` (`preferencia_mascotas`) | `1` si coinciden o alguno es `indiferente`; `0` si discrepan o alguno es `no_decidido` (activando col. `47`) | `{0, 1}` en bruto | Omisión (`None`) → `REVISION_T0` | `test_flujo_hm`, `test_p2_06_p2_07` |
| 23 | `ajuste_rutina` | Continua (escalada) | `A60` (`horario_vital`, 0–4), `A70` (`preferencia_rutina_pareja`, 0–4) | $\sqrt{i_H \cdot i_M}$ con $i = 1 - \frac{|\text{real} - \text{pref}|}{4}$ | `[0, 1]` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 24 | `ajuste_valor_familia` | Continua (escalada) | `A50` (`valor_familia`, 1–5), `A71` (`preferencia_valor_familia_pareja`, conjunto de niveles 1–5) | $\sqrt{i_H \cdot i_M}$ usando la distancia ordinal al nivel aceptado más próximo ($1 - \min_{p \in P}|\text{val} - p|/4$) | `[0, 1]` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 25 | `semejanza_ritmo_relacion` | Continua (escalada) | `A44` (`ritmo_relacion`: lento `0`, moderado `1`, rápido `2`) | $1 - \frac{|r_H - r_M|}{2}$ | `{0, 0.5, 1}` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 26 | `semejanza_ocio_nocturno` | Continua (escalada) | `A61` (`frecuencia_ocio_nocturno`, 0–4) | $1 - \frac{|o_H - o_M|}{4}$ | `{0, 0.25, 0.5, 0.75, 1}` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 27 | `semejanza_rutina` | Continua (escalada) | `A60` (`horario_vital`, 0–4) | $1 - \frac{|h_H - h_M|}{4}$ | `{0, 0.25, 0.5, 0.75, 1}` | No permitidos (`REVISION_T0`) | `test_flujo_hm`, `test_contract_hm` |
| 28 | `bl_colaborador__colaborador` | Binaria (fija) | `A63` (`estilo_conflicto`) | `1` si par ordenado alfabéticamente = `colaborador__colaborador` | `{0, 1}` | Falta `A63` → `REVISION_T0` | `test_flujo_hm`, `test_contract_hm` |
| 29 | `bl_colaborador__competitivo` | Binaria (fija) | `A63` (`estilo_conflicto`) | `1` si par simétrico = `colaborador__competitivo` | `{0, 1}` | Falta `A63` → `REVISION_T0` | `test_flujo_hm`, `test_contract_hm` |
| 30 | `bl_colaborador__complaciente` | Binaria (fija) | `A63` (`estilo_conflicto`) | `1` si par simétrico = `colaborador__complaciente` | `{0, 1}` | Falta `A63` → `REVISION_T0` | `test_flujo_hm`, `test_contract_hm` |
| 31 | `bl_colaborador__comprometido` | Binaria (fija) | `A63` (`estilo_conflicto`) | `1` si par simétrico = `colaborador__comprometido` | `{0, 1}` | Falta `A63` → `REVISION_T0` | `test_flujo_hm`, `test_contract_hm` |
| 32 | `bl_colaborador__evitativo` | Binaria (fija) | `A63` (`estilo_conflicto`) | `1` si par simétrico = `colaborador__evitativo` | `{0, 1}` | Falta `A63` → `REVISION_T0` | `test_flujo_hm`, `test_contract_hm` |
| 33 | `bl_competitivo__competitivo` | Binaria (fija) | `A63` (`estilo_conflicto`) | `1` si par simétrico = `competitivo__competitivo` | `{0, 1}` | Falta `A63` → `REVISION_T0` | `test_flujo_hm`, `test_contract_hm` |
| 34 | `bl_competitivo__complaciente` | Binaria (fija) | `A63` (`estilo_conflicto`) | `1` si par simétrico = `competitivo__complaciente` | `{0, 1}` | Falta `A63` → `REVISION_T0` | `test_flujo_hm`, `test_contract_hm` |
| 35 | `bl_competitivo__comprometido` | Binaria (fija) | `A63` (`estilo_conflicto`) | `1` si par simétrico = `competitivo__comprometido` | `{0, 1}` | Falta `A63` → `REVISION_T0` | `test_flujo_hm`, `test_contract_hm` |
| 36 | `bl_competitivo__evitativo` | Binaria (fija) | `A63` (`estilo_conflicto`) | `1` si par simétrico = `competitivo__evitativo` | `{0, 1}` | Falta `A63` → `REVISION_T0` | `test_flujo_hm`, `test_contract_hm` |
| 37 | `bl_complaciente__complaciente` | Binaria (fija) | `A63` (`estilo_conflicto`) | `1` si par simétrico = `complaciente__complaciente` | `{0, 1}` | Falta `A63` → `REVISION_T0` | `test_flujo_hm`, `test_contract_hm` |
| 38 | `bl_complaciente__comprometido` | Binaria (fija) | `A63` (`estilo_conflicto`) | `1` si par simétrico = `complaciente__comprometido` | `{0, 1}` | Falta `A63` → `REVISION_T0` | `test_flujo_hm`, `test_contract_hm` |
| 39 | `bl_complaciente__evitativo` | Binaria (fija) | `A63` (`estilo_conflicto`) | `1` si par simétrico = `complaciente__evitativo` | `{0, 1}` | Falta `A63` → `REVISION_T0` | `test_flujo_hm`, `test_contract_hm` |
| 40 | `bl_comprometido__comprometido` | Binaria (fija) | `A63` (`estilo_conflicto`) | `1` si par simétrico = `comprometido__comprometido` | `{0, 1}` | Falta `A63` → `REVISION_T0` | `test_flujo_hm`, `test_contract_hm` |
| 41 | `bl_comprometido__evitativo` | Binaria (fija) | `A63` (`estilo_conflicto`) | `1` si par simétrico = `comprometido__evitativo` | `{0, 1}` | Falta `A63` → `REVISION_T0` | `test_flujo_hm`, `test_contract_hm` |
| 42 | `bl_evitativo__evitativo` | Binaria (fija) | `A63` (`estilo_conflicto`) | `1` si par simétrico = `evitativo__evitativo` | `{0, 1}` | Falta `A63` → `REVISION_T0` | `test_flujo_hm`, `test_contract_hm` |
| 43 | `indecision_hijos` | Binaria (fija) | `A42` (`deseo_hijos`) | `1` si H o M eligió `no_decidido` (nunca por `None`); fuerza col. `16 = 0` | `{0, 1}` | Siempre informado (`0` o `1`) | `test_flujo_hm` |
| 44 | `indecision_matrimonio` | Binaria (fija) | `A43` (`actitud_matrimonio`) | `1` si H o M eligió `no_decidido` (nunca por `None`); fuerza col. `17 = 0` | `{0, 1}` | Siempre informado (`0` o `1`) | `test_flujo_hm` |
| 45 | `ausente_jaccard` | Binaria (fija) | `A58`, `A59` (13 intereses) | `1` si y solo si `jaccard_intereses` es `None` por unión vacía `0/0` | `{0, 1}` | Siempre informado (`0` o `1`) | `test_flujo_hm` |
| 46 | `indecision_modelo_relacion` | Binaria (fija, `P2.01`) | `A41` (`modelo_relacion`) | `1` si H o M eligió `no_decidido` (`DISC-03`); fuerza col. `15 = 0` | `{0, 1}` | Siempre informado (`0` o `1`) | `test_flujo_hm`, `test_p2_06_p2_07` |
| 47 | `indecision_mascotas` | Binaria (fija, `P2.01`) | `A69` (`preferencia_mascotas`) | `1` si H o M eligió `no_decidido` (`DISC-03`); fuerza col. `22 = 0` | `{0, 1}` | Siempre informado (`0` o `1`) | `test_flujo_hm`, `test_p2_06_p2_07` |
| 48 | `ausente_apego_bloque` | Binaria (fija, `P2.01`) | `A29`–`A40` (bloque S08 ECR-12) | `1` si y solo si al menos uno dejó vacío S08 completo (0/12) por primera relación (`DISC-02`) | `{0, 1}` | Siempre informado (`0` o `1`) | `test_flujo_hm`, `test_p2_06_p2_07` |

**Comprobaciones de coherencia interna en cada fila (`_validar_fila` en `matriz_hm.py`):**
- La suma de las 15 columnas `bl_*` (`28..42`) es exactamente `1`.
- Si `ausente_jaccard == 1`, `jaccard_intereses` debe ser `None` (y viceversa).
- Si `ausente_apego_bloque == 1`, tanto `dif_abs_apego_ansiedad` como `dif_abs_apego_evitacion` deben ser `None` (y viceversa).
- Ningún acuerdo confirmado (`15`, `16`, `17`, `22`) puede valer `1` a la vez que su indicador de indecisión (`46`, `43`, `44`, `47`) vale `1`.

---

## 4. Qué queda explícitamente fuera de `X` (y por qué)

`matriz_hm.auditar_columnas()` y `hm_derived.assert_hm_t0_contract()` bloquean cualquier columna que no tenga linaje 100 % `T0_RAW`/`T0_SCORE`. Quedan fuera de `X`:

1. **Identificadores y control:** `person_id`, `relationship_id`, `response_id`, códigos, huellas HMAC, versiones de aviso/consentimiento, fechas de respuesta, estado (`vigente`/`finalizada`), duración y ruptura (evita fugas de identidad y de resultado futuro).
2. **Todo T1 (`A72`–`A79`):** la ruta T1 y los 7 ítems RAS-7 nunca entran como predictores.
3. **Campos individuales descriptivos no proyectados en `BASE`:** contexto sociodemográfico (`zona`, `estudios`, `situacion_laboral`, `sector_profesional`), cercanía/disponibilidad (`contacto_deseado`, `encuentros_deseados`, `independencia_deseada`, `A48` `contacto_habitual` confirmada descriptiva fuera de `X` en `PEND-07`, `encuentros_disponibles`, `necesidad_autonomia`) y `preferencia_hijos`. Se conservan en `t0_persona` para análisis descriptivo, sesgos (`F5`) o eventuales ampliaciones futuras.
4. **21 derivados auxiliares de `hm_derived.py`:** desviaciones separadas por rol (`desviacion_edad_H/M`, `exceso_distancia_H/M`, `desviacion_abs/signo_*_H/M`, `cumple_exacto_valor_familia_H/M`, `semejanza_interes_mascotas`, `coincide_ritmo_relacion`, `dif_abs_ritmo_relacion`). Se conservan disponibles fuera de `X` para diagnóstico y sensibilidad.

---

## 5. Construcción provisional del objetivo `Q` (`M05_025`) y referencia `M01`

Por decisión del investigador (`DEC-073`, confirmada en `PEND-06`, pendiente de ratificación del tutor):

1. **Entrada T1 obligatoria (`scoring.score_ras7`):** ambos miembros deben haber elegido valorar la relación (`ruta_t1 = "valora"`) y haber respondido **los 7 ítems RAS-7 (`A73`–`A79`)** en escala entera `1..5`. Los ítems `4` (`A76`) y `7` (`A79`) se invierten una sola vez mediante $6 - x$. Nunca se imputan ítems RAS faltantes.
2. **Transformación a escala 0–100:** para cada media orientada $R_H, R_M \in [1, 5]$, se lleva a $0\text{–}100$ mediante $x = 25 \cdot (R_H - 1)$ e $y = 25 \cdot (R_M - 1)$.
3. **Objetivo principal provisional `M05_025` (`matriz/y.csv`):** combina un **75 % de la media** y un **25 % del mínimo**, penalizando suavemente las parejas asimétricas donde uno está muy satisfecho y el otro no:
   $$Q_{\text{M05\_025}} = 0{,}75 \cdot \frac{x + y}{2} + 0{,}25 \cdot \min(x, y) = 0{,}625 \cdot \min(x, y) + 0{,}375 \cdot \max(x, y)$$
   En el código (`target_candidates.compute_primary_q_from_items`), se calcula de forma racional exacta desde las sumas enteras orientadas $a, b \in [7, 35]$:
   $$Q_{\text{M05\_025}} = \frac{25 \cdot \bigl(5 \cdot (\min(a,b) - 7) + 3 \cdot (\max(a,b) - 7)\bigr)}{56}$$
4. **Baseline `M01` (`matriz/M01.csv`):** media aritmética bilateral $50/50$: $Q_{\text{M01}} = \frac{x + y}{2}$.
   - *Ejemplo de contraste:* si un miembro puntúa `100` y el otro `25`, **`M01 = 62,5`** mientras que **`M05_025 = 53,125`**. Intercambiar `H` y `M` produce exactamente el mismo resultado.
5. **Alternativa exploratoria (`PLS-SEM`):** sigue abierta para evaluación posterior (`DEC-055`/`DEC-073`), siempre manteniendo `q_sem = None` y `ratified = False` en `resumen.json` hasta la ratificación formal del tutor.

---

## 6. Criterios de elegibilidad, `Q14` y causas de exclusión

Un episodio pasa a `matriz/X.csv` solo si supera **todos** los filtros en cascada (`custodia_piloto.sql` + `flujo_test.py`):

1. **Cribado individual de entrada (`forms_hm.py` + `temporal.py`):** 18+ años al inicio y al responder, respuesta desde España, pareja heterosexual con roles explícitos `H` y `M` (`DEC-072`), consentimiento vigente, duración mínima de **3 meses de calendario** y, si la relación terminó, máximo **12 meses de calendario** desde la ruptura hasta la fecha local de cada respuesta (`DEC-039`). Las fechas aproximadas (`AAAA` o `AAAA-MM`) se evalúan por extremos de intervalo sin inventar días medios.
2. **Precedencia de control en custodia (`control_episodio`):**
   - `RETIRADA`: bloquea siempre (por retirada de episodio o global de persona).
   - `REVISION_Q14`: si un mismo par no ordenado `(person_a_id, person_b_id)` tiene **más de un episodio**, ambos episodios quedan apartados en `REVISION_Q14` sin fusionarlos ni elegir uno automáticamente. Esta regla **no** afecta a otras parejas independientes (como se verificó en P4 con 2 episodios `Q14` excluidos sin alterar los 6 elegibles).
   - `REVISION`: cualquier edición en cuarentena, reenvío o incidencia activa bloquea el episodio (y el cierre administrativo de incidencias no rehabilita `EDICION` ni `Q14`).
3. **Filtros del flujo de exportación (`flujo_test._seleccionar` y `_evaluar`):**
   - `AUSENTE_EN_BARRIDO` o `SIN_DOS_INFORMES_AUTORIZADOS`: si falta un informe en el barrido completo o uno no está autorizado.
   - `REVISION_CONCORDANCIA`: si H y M discrepan en estado (`vigente`/`finalizada`), en tramo de distancia (`A16`) o tienen intervalos de inicio/ruptura que no solapan.
   - `SIN_RECUERDO`, `OMISION_T1` o `RAS_INCOMPLETA`: si falta T1 o alguno no completó los 7 ítems RAS-7.
   - `REVISION_T0`: si falta algún campo T0 obligatorio (distinto de los casos legítimos `ausente_jaccard` o `ausente_apego_bloque`).
   - `ELEGIBLE_TEST`: supera todos los filtros y entra en `X.csv`, `y.csv` y `M01.csv`.

---

## 7. Particiones por componentes y prevención de fugas

El paquete exportado garantiza cero fugas de datos (*data leakage*) con cuatro reglas verificadas en `matriz_hm.py` y `flujo_test.py`:

1. **Componentes conexas antes del filtro por `Q`:** `compute_hm_components()` agrupa relaciones en componentes conexas compartiendo personas (`person_h_id`, `person_m_id`) usando **todos los episodios con dos informes autorizados**, antes de descartar los que no tienen `Q`. Así, si una persona conecta dos parejas elegibles a través de un episodio sin `Q`, ambas siguen en la misma componente. Nunca se usan episodios retirados para reconstruir el grafo.
2. **4 pliegues de desarrollo + 1 bloque de reserva (~20 %):** `GroupKFold(n_splits=5, shuffle=False)` reparte las componentes en 5 bloques sin dividir jamás una componente y comprobando con `assert_disjoint()` que **ninguna persona aparece en dos bloques distintos**. El bloque cuyo tamaño se aproxima más al 20 % se guarda como **bloque `0` (reserva final)** y queda excluido de `desarrollo/pliegue_1..4`. Si hay menos de 5 componentes elegibles, el paquete se marca `COMPONENTES_INSUFICIENTES` y no fabrica pliegues falsos.
3. **Imputación y escalado solo con entrenamiento:** en cada pliegue `k = 1..4`, la mediana de `jaccard_intereses`, `dif_abs_apego_ansiedad` y `dif_abs_apego_evitacion`, y la media y desviación típica poblacional (`pstdev`, o `1.0` si una columna es constante) de las 25 columnas `CONTINUAS` se calculan **exclusivamente sobre el entrenamiento del pliegue `k`** (`control/ajuste_k.json`) y luego se aplican a su validación. Si falta por completo alguno de los tres campos imputables en el entrenamiento, se marca `JACCARD_SIN_AJUSTE` y no se publican pliegues.
4. **Trazabilidad y sellado del paquete exportado:** cada exportación genera `matriz/{X,y,M01}.csv`, `desarrollo/pliegue_1..4/{X,y}_{ajuste,validacion}.csv` y `control/{elegibilidad.csv,particiones.csv,linaje.json,ajuste_k.json,resumen.json,sello}`. Alterar un dato T1 cambia `y` sin tocar `X`, alterar validación o reserva no cambia los parámetros de ajuste de entrenamiento, y una retirada posterior invalida `control/sello` ante `vigente_test`.
