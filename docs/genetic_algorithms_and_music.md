# Algoritmos genéticos y cromosomas musicales

> **Music Suruba — Guía conceptual aplicada al prototipo actual**
>
> ¿Podemos combinar las características musicales de las canciones que más nos gustan para descubrir una nueva idea de composición?

## 1. ¿Qué es un algoritmo genético?

Un algoritmo genético (AG) es un método de búsqueda inspirado en la evolución biológica. En lugar de construir una única solución desde cero, trabaja con una población de posibles soluciones, selecciona algunas según su calidad estimada, combina sus características y realiza pequeños cambios. El proceso se repite durante varias generaciones.

Los algoritmos genéticos trasladan los principios de la herencia biológica al cómputo evolutivo para resolver problemas de optimización y búsqueda. Mientras los métodos clásicos de optimización suelen avanzar desde un único punto mediante gradientes o reglas deterministas rígidas, un AG mantiene simultáneamente una población de soluciones candidatas y las somete a competencia, recombinación y variación aleatoria a lo largo de generaciones sucesivas.
La fuerza de este paradigma radica en la equivalencia directa entre conceptos biológicos y estructuras de datos computacionales. Cada solución potencial se codifica internamente como un genotipo manipulable por el algoritmo, el cual debe mapearse posteriormente hacia un fenotipo observable para medir su desempeño real frente al problema.

En esta aplicación, las soluciones son **descriptores de canciones**, o también cromosomas musicales, que actúan como semillas melódicas, rítmicas y armónicas que se combinan, mutan y evalúan hasta ensamblar una canción nueva que preserve rasgos estilísticos. Partimos de un repertorio que el usuario calificó y buscamos nuevas combinaciones de sus características musicales, sin mezclar los archivos de audio de las canciones originales.

Por ejemplo, imaginemos dos canciones que nos gustan: una tiene un tempo de 100 BPM y la otra un ritmo de bajo interesante. Un descendiente podría heredar el tempo de la primera y el ritmo de la segunda.

### El proceso completo

```mermaid
flowchart TD
    A["Repertorio calificado por el usuario"] --> B["Extracción y preparación de descriptores"]
    B --> C["JSON · Generación 0"]
    C --> D["Calcular fitness"]
    D --> E["Seleccionar padres y élites"]
    E --> F["Cruzar bloques y aplicar mutaciones"]
    F --> G["Reparar, validar y evaluar hijos"]
    G --> H{"¿10 generaciones?"}
    H -->|No| E
    H -->|Sí| I["Sorteo ponderado de un hijo de la última generación"]
    I --> J["Descriptor final en JSON"]
    J -.-> K["Composición musical con IA · etapa posterior"]
```

**Lectura del diagrama:** preparamos las canciones, evolucionamos sus descriptores y obtenemos una idea musical para una etapa posterior de composición. El motor actual empieza leyendo el JSON preparado y termina devolviendo otro JSON.

## 2. De la biología a nuestro proyecto

Los conceptos de la evolución pueden traducirse a estructuras de datos y operaciones concretas.

| Concepto | Significado en un AG | En Music Suruba |
| --- | --- | --- |
| Población | Conjunto de soluciones candidatas | Colección de descriptores que participan en una generación |
| Individuo | Una solución candidata | Registro de una canción semilla o de un descendiente |
| Cromosoma o genotipo | Representación de una solución | Los cuatro bloques de características musicales |
| Gen | Característica del cromosoma | Tempo, compás, densidad de ataques, brillo del sonido, etc. |
| Alelo | Valor de un gen | Por ejemplo, 100 BPM o compás 4/4 |
| Fenotipo | Expresión observable del genotipo | La canción que podría realizarse a partir del descriptor, en una etapa posterior |
| Fitness o aptitud | Puntuación que guía la búsqueda | Estimación de preferencia, validez y similitud con favoritos |
| Generación | Una ronda de evolución | Una nueva población de descriptores |

La diferencia entre individuo y cromosoma es importante: el individuo también guarda información sobre su origen, identificador y generación. El genotipo contiene las características que podemos heredar o modificar.

## 3. ¿Cómo representamos una canción?

No necesitamos representar cada detalle de una canción para explorar combinaciones interesantes. El genotipo funciona como una descripción de alto nivel que se puede comparar, cruzar y modificar.

El esquema actual organiza cada cromosoma en cuatro bloques:

| Bloque real | ¿Qué representa? | Ejemplo conceptual de un gen |
| --- | --- | --- |
| `macro` | Tempo, centro tonal, modo, compás, registro, forma y evolución de la intensidad | Tempo: 100 BPM; forma: AABA |
| `harmony` | Nivel de simplicidad o complejidad armónica | Armonía relativamente simple |
| `rhythm` | Patrones de ataques de melodía y bajo, subdivisión y síncopa | 4 ataques en 16 posiciones |
| `contour_timbre` | Densidad, preferencia por tonos del acorde y características del sonido | Sonido brillante, densidad moderada |

```mermaid
flowchart TD
    G["Genotipo · descriptor musical"]
    G --> A["macro<br/>Tempo · tonalidad · compás · forma"]
    G --> B["harmony<br/>Complejidad armónica"]
    G --> C["rhythm<br/>Ataques · subdivisión · síncopa"]
    G --> D["contour_timbre<br/>Densidad · brillo · textura"]
    classDef macro fill:#dceafe,color:#173b70,stroke:#86a9d8
    classDef harmony fill:#fce7c7,color:#603800,stroke:#dcac63
    classDef rhythm fill:#d5efe4,color:#14513a,stroke:#75b49c
    classDef timbre fill:#eadff8,color:#4b307a,stroke:#ab91d1
    class A macro
    class B harmony
    class C rhythm
    class D timbre
```

Cada bloque agrupa características relacionadas. Así podemos, por ejemplo, heredar la sección rítmica de un padre como una unidad, en lugar de combinar sus valores de forma arbitraria.

### Generación cero: las canciones semilla

En el dataset actual, `data/songs_genotypes.json`, tenemos **74 registros**. Cada uno incluye:

- Un identificador único, generación 0 y lista de padres vacía.
- Título, artista y calificación real del usuario entre 1 y 10.
- Un `genotype` con los cuatro bloques musicales.
- Un resumen numérico de doce valores (`feature_vector_12d`) y datos de sonoridad normalizada.

El vector de doce valores se calcula a partir del genotipo: no es un cromosoma adicional ni sustituye los cuatro bloques. Se actualiza después de modificar el genotipo. El cargador verifica que sea consistente y rechaza registros inválidos.

**Ejemplo conceptual** (valores ilustrativos, no un registro JSON completo):

| Característica | Canción A | Canción B |
| --- | --- | --- |
| Calificación real | 9 | 8 |
| Tempo | 100 BPM | 124 BPM |
| Compás | 4/4 | 4/4 |
| Forma | AABA | ABAB |
| Armonía | Simple | Compleja |
| Ritmo del bajo | Regular | Sincopado |
| Timbre | Suave | Brillante |

## 4. ¿Cómo evoluciona una generación?

El algoritmo mantiene el tamaño de la población durante toda la ejecución. En cada generación aplica los siguientes operadores.

### 4.1. Evaluación y selección de padres

Primero evaluamos los individuos con una función de aptitud. Mientras mayor sea el fitness, mayor será la posibilidad de que un individuo sea seleccionado como padre.

Usamos **selección por ruleta ponderada**, donde cada candidato obtiene una probabilidad proporcional a su fitness:

```text
P(i) = fitness(i) / suma de fitness de toda la población
```

Ejemplo simplificado con tres candidatos:

| Candidato | Fitness | Probabilidad por sorteo |
| --- | ---: | ---: |
| A | 0,8 | 50% |
| B | 0,6 | 37,5% |
| C | 0,2 | 12,5% |

```mermaid
pie showData
    title Probabilidad de seleccionar un padre (ejemplo)
    "A" : 50
    "B" : 37.5
    "C" : 12.5
```

Cada sorteo es independiente y permite repetir candidatos. El mejor individuo puede no ser sorteado y el de menor fitness todavía tiene una oportunidad. Si todos los fitness son cero, la selección es uniforme.

### 4.2. Elitismo: preservar buenas soluciones

Antes de crear hijos, el motor reserva hasta dos lugares para los individuos elegibles con mayor fitness. Estos pasan a la siguiente generación sin cambios y conservan su evaluación.

En nuestro proyecto, cada individuo puede conservarse como élite durante un máximo de tres generaciones consecutivas. Después puede seguir siendo seleccionado como padre, pero no continuar indefinidamente protegido como élite bajo esa racha.

El objetivo es equilibrar dos necesidades: aprovechar buenas soluciones y evitar que toda la población se transforme demasiado rápido en unas pocas variantes.

### 4.3. Cruza (crossover): heredar características

Se crean copias de los padres seleccionados y se intercambian entre uno y tres bloques completos por pareja cuando el operador de cruza se activa. La probabilidad de cruza es del **80% por pareja**.

En este ejemplo, intercambiamos los bloques de ritmo y contorno/timbre:

```mermaid
flowchart TB
    subgraph P["Padres"]
      direction LR
      PA["Padre A<br/>Macro A · Armonía A<br/>Ritmo A · Timbre A"]
      PB["Padre B<br/>Macro B · Armonía B<br/>Ritmo B · Timbre B"]
    end
    PA --> X["Intercambiar ritmo y contorno/timbre"]
    PB --> X
    X --> C1["Hijo 1<br/>Macro A · Armonía A<br/>Ritmo B · Timbre B"]
    X --> C2["Hijo 2<br/>Macro B · Armonía B<br/>Ritmo A · Timbre A"]
```

| Bloque | Padre A | Padre B | Hijo 1 | Hijo 2 |
| --- | --- | --- | --- | --- |
| Macro | 100 BPM | 124 BPM | 100 BPM (A) | 124 BPM (B) |
| Armonía | Simple | Compleja | Simple (A) | Compleja (B) |
| Ritmo | Regular | Sincopado | Sincopado (B) | Regular (A) |
| Contorno/timbre | Suave | Brillante | Brillante (B) | Suave (A) |

El primer hijo combina el marco musical del padre A con el ritmo y el timbre del padre B. Es una combinación de descriptores que podemos seguir evaluando.

### 4.4. Mutación: introducir cambios

La mutación aplica una variación controlada en un descendiente. En nuestro proyecto, se activa con una probabilidad del **5% por hijo**, no por cada gen.

Por ejemplo, un hijo de 100 BPM podría pasar a un tempo cercano o cambiar la rotación de un patrón rítmico. Las modificaciones deben respetar los dominios y pasos permitidos por el proyecto.

La mutación ayuda a explorar valores nuevos que no resultarían simplemente de intercambiar bloques. Un hijo también puede ser una copia sin cruza ni mutación; de todos modos recibe un nuevo ID, generación y evaluación.

### 4.5. Reparación: mantener la coherencia entre bloques

Al combinar dos descriptores pueden aparecer incompatibilidades. Supongamos que el bloque macro aporta un compás de 3/4, pero el bloque rítmico heredado todavía utiliza una rejilla binaria de 16 posiciones correspondiente a 4/4.

| Estado | Compás | Rejilla | Patrón ilustrativo |
| --- | --- | --- | --- |
| Antes de la reparación | 3/4 | 16 | ●··· ●··· ●··· ●··· |
| Después de la reparación | 3/4 | 12 | ●··● ··●· ·●·· |

Cada punto representa una posición sin ataque y cada círculo una posición con ataque. El segundo patrón es una ilustración de cómo se podrían distribuir cuatro ataques en la nueva rejilla, no una traza exacta del operador.

La reparación ajusta los parámetros dependientes del compás y la subdivisión, reescala y acota los patrones rítmicos; después valida el genotipo y vuelve a calcular sus características derivadas.

### 4.6. Reemplazo de la población

Las copias protegidas como élites y los hijos evaluados forman la siguiente generación. En una ejecución con 74 individuos y dos élites protegidas:

```text
Población anterior:                 74 individuos
                          │
            ┌─────────────┴─────────────┐
            │                           │
       2 élites                    72 hijos
       sin cambios                 seleccionados y variados
            │                           │
            └─────────────┬─────────────┘
                          ▼
Nueva población:                    74 individuos
```

Los hijos se evalúan aunque no hayan experimentado una variación. En la ejecución de ejemplo documentada se realizaron 74 evaluaciones iniciales y 72 en cada generación posterior porque las dos élites conservaron sus puntuaciones.

## 5. ¿Cómo sabe el algoritmo qué idea es mejor?

El usuario calificó las canciones originales, pero todavía no escuchó los descendientes. Necesitamos una manera automática de orientar la evolución sin pedirle una nueva valoración de cada candidato.

El prototipo implementa una **función de aptitud híbrida** con tres componentes normalizados entre 0 y 1:

```text
fitness = 0.70 × preferencia + 0.10 × validez + 0.20 × imitación
```

```mermaid
pie showData
    title Pesos del fitness actual
    "Preferencia del usuario" : 70
    "Validez del descriptor" : 10
    "Imitación de favoritos" : 20
```

| Componente | Peso | ¿Cómo se obtiene? |
| --- | ---: | --- |
| Preferencia | 70% | Estimación de la calificación del usuario mediante vecinos musicales cercanos |
| Validez | 10% | Verificación de las restricciones del descriptor; un candidato válido recibe 1 |
| Imitación | 20% | Similitud con el descriptor favorito más cercano |

### 5.1. Preferencia: estimar el gusto del usuario

Comparamos el descriptor del candidato con las canciones semilla utilizando una distancia musical que considera los cuatro bloques. El estimador selecciona los vecinos más cercanos y utiliza sus calificaciones, dando mayor influencia a los que se parecen más.

El número de vecinos se elige mediante una evaluación exploratoria que deja fuera una canción por vez. Durante la evolución, el conjunto de calificaciones reales sigue siendo el repertorio original; las predicciones de los hijos no se convierten en nuevas calificaciones humanas.

Una vez estimada una calificación entre 1 y 10, se normaliza:

```text
preferencia = (calificación estimada - 1) / 9
```

### 5.2. Validez: comprobar las reglas

Verificamos los campos, tipos, límites y relaciones del genotipo. Por ejemplo, la cantidad de posiciones de una rejilla debe ser compatible con el compás y su subdivisión.

Este componente es actualmente una comprobación de validez estructural, no una medida de calidad perceptiva. Todos los candidatos válidos reciben la misma contribución de 0,10.

### 5.3. Imitación: conservar características de los favoritos

Seleccionamos las semillas calificadas con al menos 7/10 o pertenecientes al cuarto superior de calificaciones, incluyendo empates.

Comparamos cada candidato con estas referencias mediante la distancia musical y utilizamos la referencia más cercana:

```text
imitación = 1 - distancia al favorito más cercano
```

Se recompensa la proximidad al perfil musical preferido, pero no se comprueba automáticamente que el resultado sea novedoso.

### 5.4. Ejemplo de fitness final

Supongamos que un descendiente recibe una calificación estimada de 8,2/10, es válido y tiene una similitud de 0,75 con su favorito más cercano.

| Componente | Valor | Peso | Aporte al fitness |
| --- | ---: | ---: | ---: |
| Preferencia | 0,80 | 70% | 0,56 |
| Validez | 1,00 | 10% | 0,10 |
| Imitación | 0,75 | 20% | 0,15 |
| **Total** | | **100%** | **0,81** |

```text
Fitness: 0,81 puntos de un máximo de 1,00

Preferencia  0,56   ████████████████████████████
Validez      0,10   █████
Imitación    0,15   ███████▌
```

Un fitness alto aumenta las posibilidades de ser elegido. No significa que una persona haya escuchado el resultado ni que lo calificará con una puntuación determinada.

## 6. Configuración del prototipo actual

| Parámetro | Valor por defecto | Interpretación |
| --- | --- | --- |
| Población | Número de semillas (74 en el dataset incluido) | Se mantiene constante |
| Generaciones | 10 | Rondas completas posteriores a la generación 0 |
| Cruza | 0,80 | Probabilidad por pareja de hijos |
| Mutación | 0,05 | Probabilidad por hijo |
| Elitismo | Hasta 2 | Individuos elegibles conservados por generación |
| Protección consecutiva de élite | Máximo 3 | Límite de la racha de protección |
| Fitness | 70% / 10% / 20% | Preferencia / validez / imitación |

Aumentar la mutación puede favorecer la exploración, mientras que conservar élites favorece el aprovechamiento de las mejores soluciones. No hay garantía de que diez generaciones sean óptimas: es la configuración actual para experimentar.

## 7. El resultado después de la última generación

Cuando termina la generación 10, el programa filtra la población para quedarse con los hijos nacidos en esa última ronda. Luego realiza un sorteo separado, ponderado por fitness.

Esto significa que el resultado **no es necesariamente el individuo con mayor puntuación**: queremos obtener una de las ideas evolucionadas, priorizando las que tienen mejor aptitud.

```mermaid
flowchart LR
    F["Población final"] --> E["Élites nacidas antes"]
    F --> C["Hijos nacidos en generación 10"]
    E --> N["No participan en el sorteo final"]
    C --> R["Ruleta ponderada"]
    R --> O["Un descriptor seleccionado"]
```

El registro seleccionado contiene su identificador, generación, padres, genotipo, características derivadas, calificación predicha y componentes de fitness. La calificación real del usuario y la sonoridad medida del hijo permanecen sin valor: todavía no existe una grabación evaluada.

Nuestro siguiente objetivo es utilizar este descriptor como guía para que una IA genere una canción. Esa etapa no forma parte del motor evolutivo actual.

## 8. ¿Cómo se traduce esto al código?

La separación principal del proyecto evita que el algoritmo genético dependa directamente del dominio musical.

| Capa | Responsabilidad | Archivos principales |
| --- | --- | --- |
| Entrada | Cargar y validar los registros | `main.py`, `music/ingest.py`, `music/validators.py` |
| Motor genérico | Seleccionar, clonar, evolucionar y reemplazar individuos | `GA/ga.py`, `GA/steps.py`, `GA/helpers.py`, `GA/fitness.py` |
| Adaptador musical | Definir la cruza, mutación, reparación y resumen de rasgos | `music/musicGA.py`, `music/steps.py`, `music/transform.py` |
| Evaluación musical | Calcular distancias, predicciones y fitness | `music/distance.py`, `music/fitness/`, `music/types.py` |
| Configuración | Restricciones y parámetros de evolución | `DataContraints.py`, `config/ga_config.py` |

El motor genérico decide **cuándo y a qué individuo** aplicar cada operación. El adaptador musical decide **cómo** cambia y se evalúa su descriptor.

Para ejecutar el prototipo desde la raíz del repositorio:

```bash
PYTHONPATH=src python -m main data/songs_genotypes.json
```

En PowerShell:

```powershell
$env:PYTHONPATH = 'src'
python -m main data/songs_genotypes.json
```

La CLI imprime el descriptor seleccionado en JSON. Para seguir las llamadas del motor, consultar `walkthrough.md` y `PROJECT_STRUCTURE.md`.

## 9. ¿Qué hemos demostrado y qué queda por validar?

El proyecto actual demuestra el flujo computacional completo de evolución de descriptores, validación de restricciones y trazabilidad de los descendientes. Todavía debemos comprobar si las características evolucionadas se traducen en canciones que realmente prefiera el usuario.

En una evaluación exploratoria sobre las 74 semillas se comparó el estimador de preferencias con una referencia sencilla: predecir la media de calificaciones de las demás canciones.

| Método | Error absoluto medio (puntos sobre 10) |
| --- | ---: |
| Media de las demás calificaciones | 1,70 |
| Estimador por vecinos musicales | 1,82 |

```text
Error promedio en puntos (menor es mejor)

Media de las demás notas   █████████████████    1,70
Vecinos musicales          ██████████████████   1,82
```

El estimador actual no superó esa referencia. Además, la evaluación se usó para elegir el número de vecinos, por lo que no constituye una prueba independiente. Esto no invalida el motor evolutivo, pero sí limita las conclusiones sobre la calidad de sus predicciones.

Como continuación del trabajo proponemos:

- Medir la diversidad de los descriptores durante las generaciones, además del fitness.
- Revisar la distancia musical y contrastar el estimador con modelos alternativos usando una evaluación independiente.
- Generar canciones a partir de descriptores seleccionados, escuchar los resultados y obtener nuevas calificaciones reales para comprobar si el método refleja el gusto del usuario.
- Comparar variantes del algoritmo antes de adoptar mecanismos más complejos como escalado sigma o muestreo universal estocástico.

## 10. Recursos para estudiar el proceso

- [Simulador interactivo](simulador-musical.html): ajustar los pesos de selección, intercambiar bloques entre padres y experimentar con los componentes del fitness. Descargar ambos archivos en la misma carpeta y abrir el simulador en un navegador. Sus valores son didácticos; no ejecuta el motor de Python ni usa las canciones reales.
- `evolution.md`: visión general del funcionamiento y decisiones de diseño.
- `walkthrough.md`: recorrido técnico de una ejecución.
- `PROJECT_STRUCTURE.md`: responsabilidades de los módulos.
- `Composición Musical Evolutiva Híbrida`: investigación de diseño que inspiró el uso de descriptores de alto nivel y la evaluación híbrida. Sus propuestas no deben confundirse con funcionalidades implementadas.

Los diagramas Mermaid se pueden visualizar en GitHub o en un editor Markdown compatible. Las tablas y ejemplos permiten seguir la explicación incluso sin renderizar los diagramas.

---

**En resumen:** Music Suruba toma 74 descriptores calificados, utiliza selección, cruza, mutación y reparación para explorar nuevas combinaciones durante diez generaciones, y entrega un descriptor descendiente como propuesta para una futura composición musical. El fitness guía la búsqueda, pero la validación definitiva de la preferencia pertenece al oyente.
