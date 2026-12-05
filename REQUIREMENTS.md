# Calculadora de tablas de verdad

**Proyecto del segundo corte · Lógica y Representación del Conocimiento (167405) · Grupo BR · 2026-II**
Universidad de Pamplona · Docente: Ing. Juan Sebastián Galindo Lizcano

| Integrante | Usuario de GitHub |
|---|---|
| Cristhian Andrés Mantilla Suárez | Cristhian1011 |
| Jesús Sebastián Delgado Sierra | se invita por correo: shevidel200@gmail.com |

**Entrega final:** martes 10 de noviembre de 2026. El programa se presenta funcionando en clase y la documentación se envía al correo del docente.

---

## 1. Descripción

El grupo desarrollará una calculadora de lógica proposicional: el usuario escribe una fórmula con los conectivos de la Unidad 1 y el programa construye su tabla de verdad completa, dice si es tautología, contradicción o contingencia, compara dos fórmulas para saber si son equivalentes y revisa si un argumento es válido. La lógica se programa en Prolog, que está hecho justamente para razonar con fórmulas, y la interfaz gráfica la escoge el grupo. Es la herramienta que cualquier estudiante de Lógica querría tener para revisar sus ejercicios, y en la feria el visitante puede escribir su propia fórmula y ver la tabla al instante.

## 2. Requerimientos funcionales

- **RF1. Interfaz gráfica.** Todo el programa se maneja desde ventanas, no desde la consola: escribir una fórmula (con botones para los símbolos ¬, ∧, ∨, → y ↔), ver su tabla de verdad, ver la clasificación, comparar dos fórmulas, revisar un argumento y exportar la tabla. La lógica (lectura de la fórmula, evaluación, tabla, clasificación, equivalencia y validez) se programa en Prolog; la interfaz la escoge el grupo, en el lenguaje que prefiera (por ejemplo, Python con tkinter o PySide6, o una página web), y lo que hace es llamar al programa de Prolog y mostrar lo que este devuelve. El grupo justifica la elección en el pendón.
- **RF2. Lectura de la fórmula.** El programa acepta las letras proposicionales en mayúscula (`P`, `Q`, `R`, `S`, …), los cinco conectivos y los paréntesis. La fórmula se convierte en un término de Prolog (por ejemplo, `y(o(p, q), no(p))` para `(P ∨ Q) ∧ ¬P`), respetando la precedencia de los conectivos que se usa en clase y los paréntesis. Si la fórmula está mal escrita (un paréntesis sin cerrar, dos conectivos seguidos), el programa lo dice con un mensaje claro.
- **RF3. Tabla de verdad.** El programa cuenta las letras distintas (no las apariciones), genera las 2ⁿ filas en el orden de la guía 02 de la Unidad 1 (la primera columna mitad V y mitad F, y la última alternando V, F) y muestra una columna por cada subfórmula, de adentro hacia afuera, hasta el conectivo principal. Funciona con fórmulas de hasta cinco letras (32 filas).
- **RF4. Clasificación.** El programa dice si la fórmula es tautología, contradicción o contingencia, y en el último caso muestra las filas en que es verdadera. Para comprobarlo: `((P → Q) ∧ P) → Q` es tautología; `P ∧ ¬P` es contradicción, y `(P ∨ Q) ∧ ¬P` es contingencia.
- **RF5. Equivalencia.** Con dos fórmulas, el programa construye las dos tablas sobre las mismas letras y dice si son equivalentes; si no lo son, muestra la primera fila en que difieren. Para comprobarlo: `¬(P ∧ Q)` es equivalente a `¬P ∨ ¬Q` (De Morgan), y `P → Q` es equivalente a `¬Q → ¬P` (contrarrecíproca) pero no a `Q → P` (recíproca).
- **RF6. Validez de argumentos.** El usuario escribe las premisas y la conclusión, y el programa dice si el argumento es válido, buscando una fila con todas las premisas verdaderas y la conclusión falsa (un contraejemplo). Si lo encuentra, lo muestra. Para comprobarlo: el modus ponens (`P → Q`, `P`, luego `Q`) es válido, y la afirmación del consecuente (`P → Q`, `Q`, luego `P`) es inválida, con el contraejemplo `P = F`, `Q = V`.
- **RF7. Exportar e historial.** La tabla se puede guardar como CSV, para abrirla en Excel, y el programa guarda un historial de las fórmulas revisadas con la fecha y la hora del sistema.
- **RF8. Casos de prueba.** El repositorio trae un archivo con como mínimo veinte fórmulas y argumentos tomados de las guías de la Unidad 1, cada uno con el resultado esperado, y la interfaz tiene un botón que los revisa todos y muestra cuántos salen bien.

## 3. Lo que debe verse en el código

| Tema | Qué se exige |
|---|---|
| U1. Lógica proposicional | Los cinco conectivos con sus tablas, el conteo de letras, el orden de las filas, la clasificación, la equivalencia y la validez por contraejemplo |
| U4. Programación lógica | Hechos para las tablas de los conectivos, reglas para evaluar una fórmula dada una asignación, recursión sobre la estructura de la fórmula, listas para las letras y las filas, y `findall/3`, `forall/2` o `\+` para recorrer todas las filas |

La lógica se escribe en Prolog con reglas declarativas: el programa describe qué es una tautología o un argumento válido, y Prolog busca las filas. En el pendón se explica la diferencia entre ese estilo y el de un programa escrito con ciclos.

## 4. Entorno de trabajo

Se trabaja con SWI-Prolog instalado en el computador, porque la interfaz tiene que poder llamarlo. En la parte de Prolog solo se usa lo que trae SWI-Prolog; no se instalan paquetes adicionales. La interfaz puede usar las librerías que necesite su lenguaje (por ejemplo, `pyswip` para llamar a Prolog desde Python, o ejecutar `swipl` como un proceso aparte). Los archivos `.pl` van sin tildes, ni siquiera en los comentarios. Lo que no se vio en clase (leer una fórmula escrita como texto, la interfaz gráfica y cómo comunicarla con Prolog) el grupo lo investiga y cita sus fuentes en las referencias del pendón.

## 5. Avances esperados

El docente suministra el repositorio de GitHub del grupo, y todo el trabajo se sube a ese repositorio y a ningún otro. Esta tabla indica lo que se espera que el repositorio tenga en cada fecha. El proyecto se construye por partes y cada avance se sube a medida que se hace. Los avances deben cumplirse, porque de ellos pueden salir notas de actividades del corte. Cada integrante sube sus propios commits, con mensajes que digan qué se hizo (por ejemplo, "Agrega la búsqueda de contraejemplos").

| Fecha | Avance esperado en el repositorio |
|---|---|
| Martes 3 de noviembre | Este documento de requerimientos, la evaluación de fórmulas en Prolog y la tabla de verdad con el orden de filas de la guía |
| Viernes 6 de noviembre | Lectura de la fórmula escrita como texto, clasificación, equivalencia y una primera ventana que muestra la tabla |
| Martes 10 de noviembre | Validez de argumentos, exportación, historial y los veinte casos de prueba, todo desde la interfaz, y programa completo; documentación final: pendón, diapositivas y Kahoot |

## 6. Entregables

1. **Programa funcionando**, presentado en clase el martes 10 de noviembre. Cada integrante explica una parte del código.
2. **Repositorio de GitHub suministrado por el docente**, con el código, el archivo de casos de prueba, este `REQUIREMENTS.md`, un `README.md` propio del grupo y los commits de los dos integrantes. El `README.md` lo escribe el grupo y explica qué hace el programa, qué hay que instalar y cómo se abre la interfaz.
3. **Correo a sebastian.galindo@unipamplona.edu.co**, con el asunto "Proyecto Corte 2 - 167405 - Grupo 1", que contenga el enlace al repositorio, el pendón en PDF, las diapositivas de presentación y el enlace del Kahoot.
4. **Pendón**, que no se imprime: se entrega en PDF y se elabora con base en los ejemplos compartidos en el grupo de WhatsApp. Lleva estas secciones: introducción, marco teórico, metodología, gráficos y visualizaciones (capturas de la interfaz con una tabla, una equivalencia y un contraejemplo), análisis y discusión, conclusiones y recomendaciones, y referencias.
5. **Diapositivas de presentación**, que el grupo usa para exponer el proyecto en clase.
6. **Kahoot de 5 preguntas**, que se juega con el curso al terminar la exposición. Las preguntas tienen que ver con que los compañeros presten atención cuando ustedes estén exponiendo.

## 7. Exposición

La exposición se hace en clase el martes 10 de noviembre y la nota es grupal. La clase se graba.

## 8. Calificación

| Componente | Valor |
|---|---|
| Calculadora de tablas de verdad: programa funcionando, documentación y exposición | 3,5 |
| Respuestas a los Kahoot de los compañeros | 1,5 |
| **Total** | **5,0** |

La nota del proyecto es **0** y **no se permite presentar el parcial** en cualquiera de estos casos:

- el programa no se presenta funcionando;
- se presenta un proyecto distinto del asignado;
- los avances están en un repositorio distinto del que suministra el docente.
