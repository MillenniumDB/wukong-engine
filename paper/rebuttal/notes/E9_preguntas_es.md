# E9: preguntas nuevas para el QA, escritas por una persona

## Qué pide el revisor y por qué

dqEG, debilidad 4: "Wukong's XSchema was written for the content of the gold tables (Sec. 4.4) [...] it is not
clear whether the QA advantage holds for questions the schema author did not anticipate." Pregunta 2: "Could you
report QA on a few held-out questions written without looking at the gold tables (or with a more generic NBA
schema)?" a5f6, debilidad 3, suma que el corpus tiene un artículo por entidad de las tablas de oro, lo que
favorece la extracción a nivel de documento.

La crítica no es quién escribió las 132 preguntas del benchmark. Es que el esquema se diseñó sabiendo qué hay en
las tablas de oro, o sea sabiendo de qué van las preguntas, así que la ventaja en QA podría venir de haber
anticipado las preguntas. Lo que se necesita son preguntas que el autor del esquema no pudo anticipar: escritas
a partir de los artículos, sin mirar las tablas de oro, la lista de preguntas del benchmark ni el esquema.

## Reglas al escribirlas

1. **Fuente: solo los artículos.** Son 216 textos: 141 jugadores, 30 equipos, 29 ciudades, 16 dueños, en
   `wukong-engine/paper/uda-nba/data/docs/<player|team|city|owner>/`. Todo lo que pregunte una pregunta tiene que
   estar escrito en esos textos, porque los grafos se construyeron solo con ellos. Nada de memoria propia de la NBA.
2. **No abrir mientras se escriben:** las tablas de oro (`data/ground_truth/*.csv`), las preguntas del benchmark
   (`m1/results/questions.md`) ni el esquema (`workspace-x6-s4/knowledge_model.json`, el s4 del paper). Tampoco
   pedírselas a un LLM: el punto es que las escribió una persona de forma independiente. Si las escribe alguien que
   no ha leído el paper (un estudiante), el argumento es más fuerte todavía; si las escribes tú, lo decimos tal cual.
3. **No dirigirlas al esquema ni contra él.** Escribir lo que a alguien le interesaría preguntar sobre estos
   artículos. Después clasificamos cuántas son expresables en el esquema entregado y lo reportamos; esa cuenta
   es parte de la respuesta (el plan de Juan lo pide). Lo natural es que varias pregunten por cosas que el esquema
   no tiene (entrenadores, estadios, números de camiseta, premios distintos del MVP, lesiones, traspasos, récords,
   universidades, conferencias y divisiones, estadios y aforos, alcaldes, etc.) y otras por cosas que sí tiene.
   Las dos clases sirven.
4. **Mismo estilo que el benchmark**, para que el agente Cypher y el puntaje funcionen sin cambios:
   - En inglés, una sola oración, que diga qué columnas tiene la respuesta ("For each, give the player's full name
     and the team's name").
   - La respuesta es un conjunto de filas comprobable en el texto; nada de "por qué" ni opiniones.
   - Mejor respuestas con varias filas (el puntaje es F1 sobre filas) que una sola fila; evitar respuestas vacías o
     que sean "todos".
   - Mezclar los cinco tipos del benchmark: Select (listar un dato de todas las entidades de un tipo), Filter
     (con condición), Agg (contar, máximo, promedio), Join (cruzar dos tipos: jugador y equipo, equipo y ciudad),
     Mixed (condición más cruce o agregación).
   - Si una pregunta depende de la fecha (edad, "actual"), decir "as described in the article"; el corpus es de
     2024 y los grafos no saben qué día es.
5. **Cuántas:** el revisor dice "a few". Con 20 ya se puede mostrar una diferencia pareada; 10 es el mínimo
   útil; más de 30 no hace falta.
6. **Congeladas:** una vez revisadas las respuestas, no se cambian después de ver los resultados.

## Qué entregar por pregunta

Para que yo arme la tabla de oro y pueda verificar cada fila contra el texto:

```
### Q01
- Tipo: Filter
- Pregunta: Which players were born outside the United States? For each, give the player's full name and the country.
- Columnas: the player's full name; the player's country of birth
- Respuesta (una fila por línea, columnas separadas por " | "):
  Luka Dončić | Slovenia
  Giannis Antetokounmpo | Greece
- Evidencia (artículo y frase, al menos para las filas dudosas):
  player/Luka Dončić.txt: "born in Ljubljana, Slovenia"
```

(Es un ejemplo de forma, no de contenido.)

Con eso: construyo la tabla de oro, corro el mismo protocolo del paper sobre los grafos que ya existen (Wukong,
OntoGPT, Neo4j, LlamaIndex, el LLM solo; LightRAG y GraphRAG si queremos, cuestan algo más) y reporto Wukong
contra cada uno, pareado por pregunta, más cuántas preguntas son expresables en el esquema del paper.
