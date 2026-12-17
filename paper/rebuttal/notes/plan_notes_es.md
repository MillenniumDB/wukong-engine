# Notas al plan de experimentos del rebuttal

Sobre `wukong_rebuttal_experiments.md` y `wukong_experiment_review_audit.md` (15 de diciembre de 2026).
La ventana de rebuttal es del 15 al 20 de diciembre según la página oficial de fechas.

El plan E1–E11 coincide con lo que teníamos pensado y sus reglas de trabajo son las correctas: una sola variable
por experimento, artefactos originales intactos, sin agrandar el alcance. Lo que sigue son ajustes menores.
Numeración de esquemas: la del paper, s0–s4; s4 es el esquema completo, que en el repositorio se llama s5.

## 1. Lo que ya está hecho

**E3, QA con un solo intento.** Recontado desde las trazas guardadas de las tres construcciones por sistema
(`paper/uda-nba/m1/results/answers/*/`). Una pregunta cuenta solo si la primera consulta Cypher corrió sin error
y devolvió filas; si no, vale 0, que es lo que haría el evaluador con una respuesta vacía. Ningún sistema se
volvió a correr.

| Grafo | 4 intentos | 1 intento | primera consulta con filas |
|---|---|---|---|
| Wukong | 0.44 | 0.31 | 66% |
| OntoGPT | 0.34 | 0.25 | 50% |
| Neo4j GraphRAG | 0.13 | 0.08 | 44% |
| LlamaIndex | 0.10 | 0.05 | 43% |

Referencias sin cambio: LLM solo 0.25, LightRAG mix 0.18. El orden se mantiene. La retroalimentación al agente
es solo el error de la base o "sin filas", nunca el gold.

**E8, rechazos por campo requerido faltante.** En todos los esquemas que corrimos el único campo requerido de
una entidad es la clave primaria. Contado desde los registros de corrida de Text2KGBench
(`paper/benchmark/results-x2-r*-*/runs/*.json`, bloque `validation`) y desde la base de staging de la
construcción de NBA que viene en el zip compartido (`extraction_rejections`):

| Corrida | entidades devueltas | rechazadas por valor requerido faltante |
|---|---|---|
| Text2KGBench, solo ontología, corrida 1 | 14,198 | 5 |
| Text2KGBench, esquema completo, corridas 1–3 | 12,498–12,559 | 0–11 |
| NBA, una construcción completa del zip compartido (esquema anterior) | 2,137 conservadas | 1 |

Valores opcionales anulados por regex u opciones: 0 en Text2KGBench. Falta correr la misma consulta sobre las
bases de staging de las tres construcciones del paper:

```sql
SELECT rejection_scope, rejection_reason, type_name, field_name, SUM(rejection_count)
FROM extraction_rejections GROUP BY 1, 2, 3, 4;
```

Con estos números el límite superior del efecto sobre la etapa 2 es tan chico que no hace falta la auditoría de
candidatos elegibles que pide E8.

**E2, políticas por defecto en s0–s3.** Verificado en `paper/uda-nba/workspace-x6-s*/knowledge_model.json` y en
el código:

- s0–s3: entidades identificadas por clave primaria (la única política de entidades que el motor implementa);
  relaciones con política `none`, o sea nunca se deduplican.
- s4 agrega solo las políticas de relaciones: PlaysFor por extremos más `tenure`, LocatedIn y Owns por extremos.
  Por eso el paso s3 a s4 mueve las aristas (5,149 a 3,212) y casi nada más: lo de entidades no cambia por
  construcción.
- Estrategia de fusión: ninguna variante la declara; el valor por defecto del motor es `keep`, conservar el
  primer valor.
- El cargador de Kùzu del harness de QA copia los CSV sin deduplicar (`sys_wukong.py`, `sys_typed.py`), así que
  las aristas repetidas de s3 sí llegan a la consulta, como pide E2.

Lo que ya existe de s0 y s3, media de tres corridas (`paper/uda-nba/runs/x6/summary.csv`, tabla 6 del paper):

| Variante | entidades encontradas /216 | partidas | atributos exactos / cualquier forma /955 | valores erróneos | relaciones /148 | aristas | tokens de salida |
|---|---|---|---|---|---|---|---|
| s0, núcleo | 205 | 62 | 449 / 763 | 47 | 133 | 8,919 | 2.44M |
| s3, con validación | 214 | 8 | 870 / 870 | 19 | 136 | 5,149 | 1.10M |
| s4, completo | 214 | 8 | 871 / 871 | 21 | 136 | 3,212 | 1.11M |

Lo que falta y necesita las exportaciones de s0 y s3: las columnas de la tabla 3 (P/R/F1 CEAF, conformidad,
valores sin respaldo) para s0, y el QA de la tabla 5 para s0 y s3.

**Hecho por Juan, 16 de diciembre (`paper/rebuttal/e2_ablation/`, commit `c4fb6ec`).** QA de s0–s3 con el
protocolo del paper (s0 con 1 de 3 construcciones puntuadas; faltan r2 y r3):

| Variante | QA total | paso | pareado por pregunta |
|---|---|---|---|
| s0, núcleo | 0.10 (1 constr.) | | |
| s1, +contextos | 0.17 (0.17–0.18) | s1−s0 | +0.07 [+0.04, +0.10]; Select +0.24 |
| s2, +guía | 0.39 (0.35–0.41) | s2−s1 | +0.21 [+0.16, +0.26]; Agg +0.51, Mixed +0.25, Filter +0.19 |
| s3, +validación | 0.36 (0.36–0.36) | s3−s2 | −0.03 [−0.05, −0.01]; pérdidas chicas en Select y Filter |
| s4, completo (paper) | 0.44 (0.43–0.46) | s4−s3 | +0.09 [+0.05, +0.12]; Join +0.21 [+0.13, +0.29], 12/0/1 |

Tabla 3 de s0: entidades F1 84.8, relaciones F1 9.8 (P 5.2, R 89.1: cada arista repetida cuenta contra la
precisión), atributos F1 85.6, valor único 53.3, conformidad de valores 72.6, exactos 47.0 / 79.9, partidas 62.3,
aristas 8,919. s3 contra s4 con **las mismas consultas Cypher** sobre el otro grafo: las de s4 dan 0.476 en su
grafo y 0.398 en el de s3 (+0.078 [+0.053, +0.105]); las de s3 dan 0.374 en el suyo y 0.458 en el de s4. O sea
la diferencia está en el grafo, no en cómo el agente escribe la consulta, y casi toda en Join: en s3 las mismas
consultas devuelven muchas más filas (mediana de Join 828 contra 98; 341,207 filas duplicadas exactas en las
respuestas de Join). Auditoría: aplicar las políticas de s4 a los grafos de s3 deja 3,336 aristas de media
contra 3,284 de s4, con los mismos pares de extremos (la caída 5,149 → 3,212 son observaciones repetidas del
mismo hecho, hasta 42 copias, no hechos perdidos); las 8 entidades partidas son las mismas variantes de nombre
(nombre legal contra común, guiones); los valores erróneos 19 → 21 son variación entre construcciones (12 comunes
a todas). Nota de Juan: validación (s3) baja un poco el QA respecto de s2; hay que decirlo tal cual.

**Hechos verificados para E11.** Único tipo de dato: `string` (los demás están comentados en `data_type.py`).
La clave primaria debe ser un campo marcado `required` y con modo `extract` o `load`; no hay claves compuestas ni
claves por defecto. Políticas de identidad: entidades `primary_key`; relaciones `none`, `endpoints`,
`primary_key`. Fusión: `keep`, `replace`, `longest`, `shortest`. En el JSON Schema, `identity` es un alias de
`primary_key` en el cargador. La frase de MinHash de la sección 2 describe algo que no existe en el motor.

## 2. E3: incluir los cuatro grafos tipados

El plan pide solo Wukong. Ya está calculado para los cuatro y conviene reportarlo así: muestra que el orden se
mantiene con un intento y que la ventaja de reintentar es parecida para todos los sistemas. Responde mejor a la
queja de a5f6 que el número de Wukong solo.

**Intervalos pareados con un intento, 15 de diciembre** (`paired.py`, mismo bootstrap del paper, Wukong a un
intento menos cada sistema; los RAG y el LLM solo no cambian porque ya respondían una vez):

| Wukong (1 intento) menos | diferencia media [IC 95%] | gana / empata / pierde | en el paper (4 intentos) |
|---|---|---|---|
| OntoGPT (1 intento) | +0.06 [+0.00, +0.11] | 46 / 33 / 22 | +0.10 [+0.04, +0.17] |
| LLM solo | +0.06 [−0.01, +0.13] | 53 / 13 / 35 | +0.20 [+0.14, +0.26] |
| LightRAG mix | +0.13 [+0.06, +0.19] | 64 / 12 / 25 | +0.27 [+0.21, +0.32] |
| GraphRAG local | +0.21 [+0.14, +0.28] | 69 / 12 / 20 | +0.35 [+0.29, +0.41] |
| Neo4j GraphRAG (1 intento) | +0.23 [+0.18, +0.28] | 69 / 30 / 2 | +0.31 [+0.27, +0.35] |
| LlamaIndex (1 intento) | +0.26 [+0.21, +0.31] | 70 / 29 / 2 | +0.35 [+0.30, +0.40] |

Ojo con esto: a un solo intento la ventaja sobre el LLM solo deja de ser significativa y la ventaja sobre OntoGPT
queda al borde. Hay que decirlo tal cual en el rebuttal y argumentar lo que es cierto: el reintento es del agente,
no del grafo; se dispara solo con un error de la base o una respuesta vacía y nunca ve el gold; todos los grafos
tipados lo tienen por igual y el orden entre ellos se mantiene; y los modos RAG no tienen un fallo equivalente
que reintentar. Sobre los RAG y las otras herramientas la ventaja sigue siendo clara con un intento.

## 3. E4: un modelo chico propietario ya corrió; el de pesos abiertos sigue pendiente

El motor llama a la Responses API de OpenAI a través del SDK y tiene una lista cerrada de modelos en
`src/wukong_engine/app/llm/model/registry.py`: `gpt-5.6-luna` y `gpt-4.1-mini`. Un modelo de pesos abiertos
necesita una entrada en esa lista y un servidor compatible con esa API.

Lo corrido hasta ahora usa `gpt-4.1-mini`, que **no es de pesos abiertos**: es un modelo chico propietario de
OpenAI. Responde la pregunta de dqEG ("un modelo de extracción más chico, o el esquema sin corregir; cualquiera
de los dos ayuda") y muestra cuánto trabaja la validación estricta con un modelo más débil, pero no responde la
pregunta de a5f6, que es específicamente sobre pesos abiertos. Hay que presentarlo así en la respuesta.

Para la corrida con pesos abiertos, el camino más corto es `gpt-oss-120b` (o `gpt-oss-20b`), que son los de
pesos abiertos de OpenAI con licencia Apache y están entrenados para la Responses API, servidos por un proveedor
que hable esa API (Groq, OpenRouter) o por vLLM en una máquina con GPU. El cambio en el motor es agregar el nombre
al registro, en una rama aparte; el SDK toma la URL base de `OPENAI_BASE_URL`. Hacer primero una prueba con tres
artículos para confirmar que las salidas estructuradas estrictas funcionan en ese proveedor; recién después la
construcción completa (uno o dos dólares), la tabla 3 y el QA. Falta decidir proveedor o máquina.

Agregar QA a E4: cuesta centavos por corrida y el modelo de QA no cambia.

Cifras de referencia con `gpt-5.6-luna` para comparar:

- Tabla 3, Wukong: entidades P 96 / R 99 / F1 98; relaciones 92 / 92 / 92; valores de atributo 98 / 91 / 94;
  relaciones de valor único 79 / 89 / 84; conformidad de aristas 100.0 y de valores 100; nombres sin respaldo 0.1%,
  valores 0.3%. QA 0.44 (0.43–0.46).
- Costo por construcción: 4,447 llamadas, 6.4M tokens de entrada, 1.1M de salida, 18 min.
- Rechazos de validación por construcción, para el denominador: en NBA (construcción del zip, esquema anterior)
  1 Owner sin nombre, 14 aristas PlaysFor sin `tenure`, 10 aristas con extremos inválidos, 1 valor anulado por
  regex, de 2,137 entidades y 3,390 relaciones conservadas; en Text2KGBench, solo ontología, 5 entidades de
  14,198 devueltas y 69 relaciones de 4,945 (extremos inválidos); esquema completo, 0–11 entidades y 3–17
  relaciones por corrida. Ninguna llamada fallida ni respuesta indecodificable en esas corridas.

**Corrido el 15 de diciembre: tres construcciones de NBA con `gpt-4.1-mini`, esquema s4 del paper,
configuración de la ablación con el modelo como único cambio, motor en `2a94012`.** Puntuadas con el código de
la tabla 3 (`nba_quality.py`) junto a las tres construcciones de luna del paper; se muestra el rango de las tres:

| | gpt-4.1-mini, 3 construcciones | gpt-5.6-luna, 3 construcciones (paper) |
|---|---|---|
| Entidades encontradas /216, partidas | 213, 21–23 | 214, 7–9 |
| Entidades P / R / F1 | 90.3–90.6 / 98.6 / 94.2–94.5 | 96–97 / 99 / 97.5–98 |
| Relaciones P / R / F1 | 82.6–83.2 / 94.8–95.6 / 88.3–89.0 | 90.5–92.6 / 91.9–92.6 / 91.2–92.6 |
| Atributos P / R / F1 | 95.3–95.7 / 92.1–92.6 / 93.7–94.1 | 97.5–97.8 / 90.7–91.4 / 94.0–94.5 |
| Atributos exactos, recall | 92.1–92.6 | 90.7–91.4 |
| Relaciones de valor único P / R / F1 | 50.5–56.5 / 79.0–81.5 / 61.6–66.4 | 77.9–79.7 / 89.1–89.9 / 83.1–84.1 |
| Campo `current_team`: encontrados /119, precisión | 65–68, 100% | 77–78, ≈90% |
| Conformidad aristas / valores | 100 / 100 | 100 / 100 |
| Sin respaldo, nombres / valores | 0.0% / 1.1–1.2% | 0.0–0.3% / 0.2–0.4% |
| Nodos, aristas | 2,676–2,711, 4,000–4,164 | 2,118–2,152, 3,725–3,872 |
| Llamadas, tokens entrada / salida, tiempo | 4,382–4,385, 6.5M / 0.43M, 9–11 min | 4,447, 6.4M / 1.1M, 18 min |

Lectura: con el modelo chico el grafo sigue conforme al 100% y los atributos quedan igual de bien, incluso con
más recall exacto; lo que se pierde es precisión en relaciones y en el equipo actual como relación, y la
deduplicación (21–23 entidades partidas contra 7–9), es decir, la parte que depende de que el modelo elija bien
los extremos y escriba la clave igual en cada mención. El campo `current_team` del jugador sale menos completo
pero sin errores (65–68 de 119 con precisión 100%, contra 77–78 al ≈90%). Las respuestas del modelo son mucho
más cortas (0.43M tokens de salida contra 1.1M) y la construcción tarda la mitad.

Rechazos de validación, que es lo que pregunta a5f6 (observaciones rechazadas / propuestas; rango de las tres
construcciones; los conteos por construcción están en `paper/rebuttal/e8_rejections/`):

| | gpt-4.1-mini, 3 construcciones | luna, construcción del zip (esquema anterior) |
|---|---|---|
| Relaciones rechazadas | 436–476 de 7,270–7,453 (5.8–6.5%): 417–453 PlaysFor con extremos de tipo inválido, 0–9 PlaysFor sin `tenure`, 4–8 LocatedIn y 1–4 Owns con extremo inválido, 3–6 con un extremo que no estaba entre los candidatos | 24 de 5,227 (0.5%) |
| Entidades rechazadas | 11–16 de 14,203–14,248 (0.1%): 6–13 Owner y 1 City sin nombre, 2–4 claves que no normalizan | 1 de 13,919 |
| Valores opcionales anulados | 1–2 (regex de fecha y de número de draft) | 1 |
| Llamadas fallidas o respuestas indecodificables | 0 | 0 |

Es decir, la validación estricta trabaja más con el modelo chico, casi toda en aristas con extremos del tipo
equivocado, y es lo que mantiene la conformidad en 100%. Falta la misma cuenta sobre las tres construcciones de
luna del paper (Juan).

**QA de los grafos de `gpt-4.1-mini` con el protocolo original** (el agente Cypher sigue siendo `gpt-5.6-luna` con
esfuerzo bajo, hasta 4 intentos, las mismas 101 preguntas y el mismo evaluador; solo cambia el modelo que
construyó el grafo; costo del QA $0.12–0.13 por grafo):

| F1 macro | Select (8) | Filter (49) | Agg (10) | Join (13) | Mixed (21) | Total (101) |
|---|---|---|---|---|---|---|
| Wukong con `gpt-4.1-mini`, media de 3 grafos | 0.64 (0.63–0.67) | 0.51 (0.49–0.53) | 0.87 (0.80–0.91) | 0.20 (0.19–0.21) | 0.48 (0.46–0.51) | **0.51** (0.49–0.52) |
| Wukong con `gpt-5.6-luna`, media de 3 grafos (paper) | 0.51 (0.50–0.52) | 0.42 (0.40–0.44) | 0.80 (0.77–0.82) | 0.29 (0.28–0.30) | 0.41 (0.40–0.41) | **0.44** (0.43–0.46) |

Pareado por pregunta (puntaje de cada pregunta promediado sobre los tres grafos de cada modelo, como hace
`paired.py` con las corridas del paper), grafos de mini menos grafos de luna: +0.06, IC 95% [+0.02, +0.11],
gana 52 / empata 6 / pierde 43. Por grafo de mini: +0.03 [−0.02, +0.09], +0.08 [+0.03, +0.12], +0.07 [+0.02,
+0.12]. Contra los demás sistemas del paper: OntoGPT +0.17 [+0.11, +0.22], LLM solo +0.26 [+0.18, +0.33],
LightRAG mix +0.33, Neo4j +0.37, GraphRAG local +0.41, LlamaIndex +0.41 (todos significativos); contra las
herramientas con guía de E1 (Juan): Neo4j+guía +0.18 [+0.14, +0.23], LlamaIndex+guía +0.30 [+0.25, +0.34].
Respuestas que no se pudieron interpretar: 2, 4 y 3 por grafo (4 en la corrida de luna que reproduje).

Lectura: para consultar el grafo, el modelo chico no pierde nada; con tres grafos la diferencia pareada queda a
su favor y fuera del cero, y el grafo sigue muy por encima de todos los demás sistemas. La peor precisión en
las relaciones de valor único (tabla de arriba, 50–57 contra 78–80) no se traslada a las preguntas: en las 23 que
piden el equipo actual (o el último), los grafos de mini dan 0.49 contra 0.35 de luna; en las otras 78, 0.52
contra 0.47. Una hipótesis, no verificada: el agente responde esas preguntas con el campo `current_team`, que en
mini no tiene errores aunque esté menos completo, y el evaluador acepta "equipo actual o último". Join baja
(0.20 contra 0.29), que es donde se cruzan relaciones. Para el rebuttal basta decir "igual o mejor"; no hace
falta explicar la diferencia.

## 4. E1: una construcción por herramienta primero

Los rangos entre las tres construcciones fueron de 0.02 o menos en QA. Con cinco días, una construcción de cada
herramienta da la respuesta; las otras dos se corren si sobra tiempo, y se reporta el número real de corridas.

Sobre el alcance de la guía: la propia auditoría dice que traducir contextos e identidad a texto va más allá de
lo pedido. Dejarlo en instrucciones, ejemplos, valores admitidos, formatos y descripción del dominio, puestos en
las descripciones de propiedades o en el prompt de cada herramienta. Los constructores actuales
(`paper/uda-nba/baselines/neo4j_graphrag_build.py`, `llamaindex_build.py`) solo pasan `description`; el cambio es
anexar el resto del texto a esa descripción.

Cifras actuales de las dos herramientas, para medir lo que E1 recupera:

| | Entidades P/R/F1 | Relaciones | Atributos | Valor único | Conformidad aristas / valores | Sin respaldo nombres / valores | QA |
|---|---|---|---|---|---|---|---|
| Neo4j GraphRAG | 80 / 97 / 88 | 83 / 93 / 88 | 97 / 86 / 91 | 57 / 85 / 68 | 100.0 / 42 | 0.7 / 0.7 | 0.13 (0.11–0.15) |
| LlamaIndex | 91 / 99 / 95 | 93 / 96 / 95 | 96 / 35 / 51 | 61 / 61 / 61 | 98.9 / 36 | 0.9 / 1.5 | 0.10 (0.09–0.11) |
| OntoGPT, que sí recibe la guía | 79 / 98 / 88 | 80 / 93 / 86 | 93 / 81 / 86 | 75 / 87 / 81 | 99.7 / 90 | 0.4 / 7.7 | 0.34 |
| Wukong | 96 / 99 / 98 | 92 / 92 / 92 | 98 / 91 / 94 | 79 / 89 / 84 | 100.0 / 100 | 0.1 / 0.3 | 0.44 |

Valores de atributo en la forma del gold / en cualquier forma, de 955 (`runs/x6/summary.csv`): Neo4j 589 / 817,
LlamaIndex 242 / 340, OntoGPT 618 / 770, Wukong 871 / 871. En Wukong la guía sola sube los exactos de 467 a 861
(s1 a s2); ese es el techo razonable de lo que E1 puede mover en las herramientas. Lo que la guía no les da:
sujeto del documento (registran solo el chunk de la mención) ni identidad por tipo, que son lo que rompe el QA
según el README de M1.


**Hecho por Juan, 15–16 de diciembre (`paper/rebuttal/e1_guidance/`, commit `508967d`).** Neo4j GraphRAG y
LlamaIndex con el texto del XSchema (dominio, instrucciones, ejemplos, valores admitidos, regex, aplicabilidad, y
por decisión de los autores el tipo de artículo de cada chunk) en sus descripciones de propiedades y prompts,
sin cambiar sus pipelines; tres construcciones cada uno; prompts efectivos guardados y congelados.

| Sistema | Entidades F1 | Relaciones F1 | Atributos F1 | Valor único F1 | Conf. valores | Exactos / cualquiera | Partidas | QA (rango) |
|---|---|---|---|---|---|---|---|---|
| Wukong | 97.6 | 91.9 | 94.3 | 83.6 | 100 | 91.2 / 91.2 | 8.0 | 0.445 (0.43–0.46) |
| Neo4j GraphRAG | 88.1 | 87.8 | 90.8 | 68.5 | 66.4 | 62.8 / 85.6 | 50.7 | 0.134 |
| Neo4j GraphRAG + guía | 97.0 | 94.5 | 92.7 | 72.5 | 100 | 88.3 / 88.3 | 8.7 | 0.323 (0.31–0.34) |
| LlamaIndex | 94.7 | 94.6 | 51.3 | 60.9 | 66.7 | 24.6 / 35.0 | 20.7 | 0.096 |
| LlamaIndex + guía | 98.5 | 97.1 | 45.8 | 46.5 | 99.9 | 30.1 / 30.1 | 4.7 | 0.211 (0.20–0.22) |
| OntoGPT (paper) | 87.6 | 85.8 | 86.5 | 80.5 | 91.6 | 65.4 / 81.1 | 55.7 | 0.341 |

Pareado: Wukong − Neo4j+guía +0.12 [+0.08, +0.16], 74/12/15; Wukong − LlamaIndex+guía +0.23 [+0.18, +0.28];
Neo4j+guía − Neo4j +0.19; Neo4j+guía − OntoGPT −0.02 [−0.09, +0.05] (iguales). Costo: Neo4j+guía 8.6M tokens de
entrada (+40%), 0.57M de salida; LlamaIndex+guía 7.8M / 1.13M; Wukong 6.4M / 0.40M. Lectura de Juan: con el texto
igualado, Neo4j cierra casi toda la brecha de calidad del grafo (supera a Wukong en relaciones, 94.5 contra 91.9)
y un 60% de la de QA; lo que queda (+0.12) es el diseño de ejecución, no el texto. LlamaIndex mejora en todo menos
atributos, porque su almacén sobreescribe las propiedades de un nodo con cada mención posterior del mismo nombre.
**Hallazgo que corrige el paper:** OntoGPT 1.2.0 descarta las anotaciones `prompt` del esquema; a su prompt solo
llegan las descripciones de campo y los enumerados, así que la afirmación de que OntoGPT recibe los mismos
elementos del esquema (tabla 8) hay que matizarla en el rebuttal y corregirla en la versión final.
## 5. E5: no correr el borrador sin corregir aunque E4 se bloquee

`paper/uda-nba/make_schema_variants.py` documenta que los ejemplos del esquema original filtraban respuestas del
gold (fechas de nacimiento de LeBron James y Antonius Cleveland, estados de Denver y Toronto, el dueño de los
Hawks, nombres de sujetos). Una corrida del borrador crudo estaría contaminada y un revisor lo notaría. La
comparación entre borrador y esquema final es la respuesta correcta para P7tZ Q3 y basta para dqEG Q1 junto con E4.

Pendiente confirmar si `paper/uda-nba/workspace/knowledge_model.json` es el borrador del LLM tal cual o ya tiene
correcciones. Diferencias con s4: un campo nuevo (`current_team`), 4 de 12 campos de Player cambiados, 2 de 5 de
City, 2 de 3 de Owner, 1 de 3 de Team; mismas políticas de identidad.

Cobertura ya calculada bajo el protocolo E1 (`paper/uda-nba/runs/e1/*_facts.csv`, 990 celdas del gold y 185
relaciones, incluidas las que apuntan fuera de las tablas del gold; no es el protocolo de la tabla 3):

| Esquema | entidades /216 | partidas | atributos /990 | relaciones /185 |
|---|---|---|---|---|
| original (`workspace/`) | 213 | 11 | 889 | 139 |
| v1, ejemplos con fuga reemplazados | 214 | 7 | 888 | 143 |
| v2, + nombre común del dueño | 214 | 2 | 900 | 140 |
| v3, + ejemplos en todos los campos | 213 | 3 | 898 | 141 |
| completo de octubre, tres corridas (`Wukong-r*`, `Wukong-s4-r*`) | 213–214 | 7–10 | 893–901 | 139–142 |

Es decir, el borrador ya cubría casi lo mismo; las correcciones humanas fueron quitar las fugas, el nombre del
dueño, los ejemplos y el campo `current_team`, cuyo efecto está en la precisión del equipo actual (46% con el
campo en la arista, 90% con el campo en el jugador, según `runs/x6/summary.csv`).

**Diff campo por campo, 15 de diciembre** (`workspace/` contra `workspace-x6-s5/`, que es el s4 del paper):
descripciones, instrucciones, regex, campos requeridos, políticas de identidad, contextos y dominio son
idénticos. Lo único que cambia es (1) los ejemplos de 9 campos, reemplazados porque los originales eran valores
del gold (LeBron James, 1984/12/30, Denver, Jeanie Buss, Los Angeles Lakers...), con la instrucción de Team.name
cambiada solo en el ejemplo que cita, y (2) el campo nuevo `Player.current_team`. Si `workspace/` es el borrador
del LLM, la respuesta a P7tZ Q3 es que la revisión humana no tocó ninguna definición: quitó ejemplos que
filtraban el gold y agregó un campo que el borrador no tenía. Confirmar con Juan.

## 6. E7: fijar la métrica ahora

Para no bloquear la codificación, reportar tres niveles sobre los mismos 955 valores del gold:

1. valor en un campo tipado: Wukong y las herramientas guiadas; cero por construcción para LightRAG y GraphRAG;
   contable en KGGen cuando el triple nombra el atributo;
2. valor en la forma que prescribe el gold, dentro del texto del nodo o del triple: lo que una consulta por
   cadena podría recuperar;
3. cualquier forma: lo que está en el paper.

Cifras actuales del nivel 3, de 955 valores (tabla 3 y `runs/e1/summary.csv`): LightRAG 714 (75%), GraphRAG 729
(76%), KGGen 488 (51%); Wukong en campo tipado 871 (91%). Los niveles 1 y 2 están por calcular.

**Calculado el 15 de diciembre (niveles 2 y 3, LightRAG y GraphRAG, grafos del zip compartido; el nivel 3
reproduce exactamente los 714 y 729 del paper, lo que valida el recuento).** Nivel 2 = el valor aparece en la
forma que prescribe el esquema, que es la del gold: fechas `YYYY/M/D`, Frontcourt/Backcourt, números como dígitos
sin separadores, cuentas en dígitos junto a lo que cuentan; las cadenas igual que en el nivel 3.

| Grafo | cualquier forma | forma del gold | campo tipado |
|---|---|---|---|
| LightRAG | 714 (75%) | 469 (49%) | 0 por construcción |
| GraphRAG | 729 (76%) | 477 (50%) | 0 por construcción |
| Wukong | 871 | 871 (91%) | 871 |

Dónde se pierde la forma: fechas de nacimiento 0 de 141 en ambos, posición 4 y 9 de 76, número de draft 7 de 107,
población 0 de 29 (el texto escribe 715,522 y el esquema pide dígitos), medallas olímpicas 2 de 26; nacionalidad,
universidad, año de draft, estado y año de compra se conservan. KGGen queda pendiente de su grafo.

Sin extensión a relaciones, como dice el plan. Si se quiere, las etiquetas derivadas por arista ya existen en
`paper/uda-nba/runs/labels/` y permitirían un recuento estricto sin llamadas nuevas.

## 7. E6: el desglose de errores ya existe para la primera corrida

`wukong-engine/paper/benchmark.md`, secciones 7.4 y 7.5, analiza la corrida de solo ontología del 25 de
septiembre (misma compilación de la ontología, mismo modelo y esfuerzo; F1 0.26, igual que la del paper). Las
corridas del paper son `results-x2-r1..3-primary`; para recalcular sobre ellas hace falta el corpus del
benchmark (`text2kg_report.py --benchmark`), que está en el iMac del trabajo y se recupera estos días. Mientras
tanto, estas son las cifras:

Por qué se pierden los triples del gold cuyos dos argumentos aparecen en la oración (4,482 alcanzables, 1,883
acertados, 42%):

| Causa | Triples | Parte de las pérdidas |
|---|---|---|
| Un argumento no extraído como entidad | 945 | 36% |
| Ambos extraídos, pero con tipos que la relación no admite | 798 | 31% |
| Ambos encontrados, ninguna relación emitida | 403 | 16% |
| Ningún argumento extraído | 246 | 10% |
| Par correcto, relación distinta | 207 | 8% |

Los 798 bloqueados por tipos son el 11% de todo el gold; ejemplo, `6_computer:platform`: los objetos se
extrajeron como `ComputerModel` (143) y `OperatingSystem` (11) y la relación solo admite `Computer` (1). Un
prompt sin tipos no paga este costo, y eso explica buena parte de la diferencia con el prompting sin ejemplo.

Objetos literales (fechas, cantidades) que el benchmark obliga a modelar como nodos: 1,730 triples, 24% del gold,
con recall 0.13, contra 0.32 cuando el objeto es una entidad tipada. Con las propiedades literales del paper
este es el salto de 0.27 a 0.38 en F1 corregido.

Otras dos causas menores: 192 triples con sujeto igual a objeto (3.6%), casi todos en `3_sport:occupation` y
`8_politics:position_held`, y 187 por elegir otra extensión del mismo span (`comedy` contra `Comedy film`).

Para el denominador: 38% de las 4,062 oraciones no produjeron ningún triple en esa corrida; esas puntúan 0 en
P/R/F1 pero 1.0 en conformidad.

**Recalculado el 15 de diciembre sobre las tres corridas de solo ontología del paper** (`results-x2-r1..3-primary`;
workspaces verificados por hash contra los registros de corrida; bases de staging del respaldo X2; benchmark clonado
de GitHub). Las cifras de septiembre se sostienen:

| Corrida | alcanzables acertados | un argumento no extraído | bloqueados por tipos | ambos sin relación | ninguno extraído | relación distinta |
|---|---|---|---|---|---|---|
| 1 | 1,860 de 4,482 (41.5%) | 930 (35.5%) | 808 (30.8%) | 418 (15.9%) | 260 (9.9%) | 206 (7.9%) |
| 2 | 1,900 (42.4%) | 934 (36.2%) | 793 (30.7%) | 402 (15.6%) | 248 (9.6%) | 205 (7.9%) |
| 3 | 1,872 (41.8%) | 951 (36.4%) | 798 (30.6%) | 411 (15.7%) | 252 (9.7%) | 198 (7.6%) |

Recall según cómo hubo que modelar el objeto: entidad tipada 0.318–0.323 (5,406 triples), literal forzado a nodo
0.105–0.120 (1,730 triples), relación fuera de la ontología 0 (96). Relaciones más bloqueadas por tipos en la
corrida 1: `2_music:performer` 102, `6_computer:platform` 102, `3_sport:sport` 67, `member_of_sports_team` 51,
`league` 49. Ninguna llamada fallida en las tres corridas. Los reportes completos están en
`~/wukong-rebuttal/e6_report_r{1,2,3}_primary.md` de la máquina de Sebastián.

## 8. E10: no hay razón registrada

En `outline.tex` y `outline-v2.tex` KARMA e iText2KG aparecen solo como candidatos en la lista de sistemas. No
hay ninguna nota con la razón de dejarlos fuera. Hay que decidirlo entre los autores y no inventar una.

Hechos verificados el 15 de diciembre en sus repositorios, por si ayudan a la respuesta:

- **KARMA** (`YuxingLu613/KARMA`, MIT): código ejecutable, `pip install karma-nlp`, nueve agentes, solo OpenAI.
  Construye un grafo desde documentos, pero con un conjunto de tipos biomédico fijo (Drug, Disease, Gene...)
  normalizado a UMLS y MeSH; el README no muestra forma de darle un esquema o una ontología propios.
- **iText2KG** (`AuvaLab/itext2kg`, Apache-2.0): `pip install itext2kg`, cualquier modelo de LangChain. Extrae
  entidades, luego relaciones, y fusiona por similitud coseno de embeddings (umbral 0.7 por defecto). Su único
  esquema es el modelo pydantic del destilador de documentos, que da forma al texto de entrada, no a los tipos de
  salida; no acepta una ontología objetivo.

Es decir, ninguno de los dos puede recibir el XSchema de NBA ni una ontología de Text2KGBench: no entran en la
categoría guiada por esquema del paper. Si se quisiera, iText2KG podría correr como sistema libre de esquema
más, con el mismo modelo.


**Hecho el 16 de diciembre.** KARMA: inspeccionado el código publicado (`paper/rebuttal/e10_academic_baselines/KARMA_inspection.md`,
con archivo y línea). No se puede correr sobre NBA tal cual: los cinco prompts son para literatura biomédica, con
siete categorías de entidad (fármaco, enfermedad, gen, proteína, química, ruta, anatomía) y ocho relaciones (trata,
inhibe, activa, causa...) fijas sin parámetro para cambiarlas; la ingesta borra los saltos de línea y el resumidor
reduce cada documento a 100 palabras antes de extraer; manda temperatura fija, que el modelo del paper rechaza, y
cuando una llamada falla cae en silencio a reglas (cualquier sigla pasa a ser "Gene"); la salida no tiene tipos,
atributos, evidencia ni documento de origen. Reescribir los prompts y la segmentación sería otro sistema. Se reporta
como no ejecutable con esas razones. iText2KG: sí corre (versión 1.1.0, mismo algoritmo que las de 2024, importado sin
cambios; constructor `scripts/e10/itext2kg_build.py`): secciones de ~800 tokens por párrafos sin solape, incremental
documento a documento, umbrales 0.7/0.7 por defecto, luna a esfuerzo bajo con salida estructurada por json_schema
(la API rechaza function calling con esfuerzo de razonamiento para este modelo), embeddings text-embedding-3-small;
procedencia reconstruida por diferencia del grafo porque la herramienta no guarda ninguna. Piloto de 3 artículos: 17
llamadas, 23k/11k tokens, 95 entidades, 135 relaciones, 1 min por documento sin fallas. Construcción completa
lanzada el 16 (se iba a puntuar con las columnas sin esquema de la tabla 3, la cobertura del apéndice B y el
recall de tres niveles de E7, `scripts/e10/score_untyped_run.py`).

**Hecho el 17 de diciembre: construcción completa detenida; se reporta la estimación.** La corrida del 16 quedó
colgada un día (el notebook se durmió a las 17:07 y LangChain no pone timeout a las llamadas; arreglado en el
constructor con timeouts por llamada y `caffeinate`). Retomada el 17, chocó con el límite de gasto del proyecto
(subido por Sebastián) y se detuvo tras 12 de los 216 artículos al ver el costo: iText2KG hace unas 6.4 llamadas
al LLM por sección de ~800 tokens y un matching contra todo el grafo en cada una, y el corpus tiene 2,539
secciones (player/12 solo tiene 45: 30 min, ~200 llamadas). Con 12 artículos (60 secciones): 384 llamadas, 657k
tokens de entrada, 214k de salida, 40 min. Proyección lineal al corpus (cota inferior, porque el matching se
encarece con el grafo): ~16,250 llamadas, 27.8M de entrada, 9.1M de salida, más de 28 h secuenciales; Wukong en
el paper: 4,447 llamadas, 6.4M/1.1M, 18 min (3.7x llamadas, 4.3x entrada, 8x salida). El grafo de 12 artículos:
619 entidades con 49 etiquetas y 1,577 relaciones con 358 nombres de predicado (172 usados una vez; jugador-equipo
aparece como played_for, plays_for y signed_with), más mucha metadata de los artículos (autores, medios). Decisión
de Sebastián: no gastar más; en el rebuttal va la estimación y se ofrece la corrida completa upon acceptance. Todo
en `paper/rebuttal/e10_academic_baselines/` (`itext2kg_partial/`, README con la cronología).
## 9. Los números borrados en la reseña de a5f6

El texto pegado perdió las cifras. Son las del paper: Wukong solo ontología F1 corregido 0.27, prompting sin
ejemplo 0.34, EDC 0.30, EDC+R 0.37; en la tabla de ablación, de s3 a s4 las aristas bajan de 5,149 a 3,212,
atributos exactos 870 a 871, valores erróneos 19 a 21, entidades partidas 8 y 8; el corpus de QA son 216
artículos; el agente Cypher tiene hasta 4 intentos contra 1 de los modos RAG.
