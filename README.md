# Calculadora de tablas de verdad

Proyecto del segundo corte de Lógica y Representación del Conocimiento (167405), grupo 1, Universidad de Pamplona, 2026-II. Docente: Ing. Juan Sebastián Galindo Lizcano.

Integrantes: Cristhian Andrés Mantilla Suárez (Cristhian1011) y Jesús Sebastián Delgado Sierra (Chevistar2).

## Qué hace

Construye tablas completas con hasta cinco letras distintas y columnas intermedias. Clasifica fórmulas, compara equivalencias y busca contraejemplos de argumentos. Permite exportar CSV, consultar el historial y ejecutar 41 casos de las guías de la Unidad 1 desde un botón.

Toda la lectura y evaluación de fórmulas se realiza en Prolog. Python presenta las ventanas, transporta JSON, guarda el historial y escribe el CSV. No hay paquetes adicionales en Prolog ni dependencias externas en Python para ejecutar la aplicación.

## Instalación y apertura

1. Instalar Python 3.11 o posterior, incluyendo Tcl/Tk y el lanzador `py` en Windows: https://www.python.org/downloads/
2. Instalar SWI-Prolog 9.2 o posterior: https://www.swi-prolog.org/download/stable
3. Abrir `ABRIR.bat` en Windows. También se puede ejecutar `python app.py` dentro de esta carpeta.
4. Si no se detecta Prolog, pulsar **Configurar Prolog** y elegir `swipl.exe` dentro de la carpeta `bin` de SWI-Prolog. La aplicación recuerda esa ruta.

En Linux o macOS, instalar Python con tkinter y SWI-Prolog, y ejecutar `python3 app.py`. La verificación realizada para esta entrega corresponde a Windows con SWI-Prolog 9.2.9.

## Uso

- **Tabla y clasificación:** escribir, por ejemplo, `(P ∨ Q) ∧ ¬P` y pulsar Construir tabla.
- **Equivalencia:** escribir dos fórmulas. La aplicación usa las mismas letras para ambas y señala la primera diferencia, cuando existe.
- **Validez de argumentos:** escribir una premisa por línea y la conclusión en su campo. El rojo identifica una fila con todas las premisas V y la conclusión F.
- **Exportar CSV:** guarda la tabla visible con codificación UTF-8 con BOM para Excel. Si Excel muestra una sola columna, usar Datos > Desde texto/CSV y seleccionar coma como separador.
- **Historial:** guarda consultas correctas con la fecha y hora del sistema, incluyendo la zona horaria, y las conserva al cerrar la aplicación.
- **Ejecutar pruebas:** ejecuta los 41 casos de `tests/casos.json` y presenta el total y los resultados individuales.

Se admiten letras A-Z en mayúscula, `¬ ∧ ∨ → ↔` y paréntesis. Los botones insertan símbolos en el último campo seleccionado. Las letras se presentan en el orden de primera aparición. Las filas comienzan en todas V, siguen el patrón de mitades de la guía 02 y terminan en todas F. La estrella marca las columnas principales. Las subfórmulas repetidas comparten columna.

La precedencia implementada es negación, conjunción, disyunción, condicional y bicondicional. Las flechas encadenadas se asocian a la derecha. La guía 04, diapositiva 16, recomienda escribir paréntesis al mezclar conectivos: conviene seguir esa indicación en todas las entradas. El término de Prolog y los encabezados permiten revisar la interpretación. Corchetes de algunas guías se escriben como paréntesis. Las letras con subíndices se renombran mediante una clave con letras A-Z, de acuerdo con RF2.

El límite de cinco letras se aplica a la unión de todas las fórmulas de una comparación o argumento. Una tabla decide validez formal, pero no demuestra la verdad de las premisas ni detecta falacias informales.

## Organización

| Archivo | Función |
|---|---|
| `prolog/conectivos.pl` | Hechos con las tablas de los cinco conectivos |
| `prolog/motor.pl` | Lectura DCG, evaluación recursiva, tablas y razonamiento |
| `prolog/puente.pl` | Peticiones y respuestas JSON con bibliotecas incluidas en SWI-Prolog |
| `app.py` | Ventanas, botones, tablas, mensajes y acciones |
| `servicio.py` | Comunicación con Prolog, CSV, historial y ejecución de casos |
| `tests/casos.json` | 41 casos con fuente y resultado esperado |
| `tests/verificar.py` | Verificación de casos, límite de letras, errores, testigos y CSV |
| `prolog/pruebas.pl` | Pruebas de conectivos, evaluación y orden de filas |
| `REQUIREMENTS.md` | Documento original del profesor, conservado sin cambios |

Los archivos `.pl` no llevan tildes, tampoco en comentarios. Las gramáticas DCG y las bibliotecas `lists` y `http/json` forman parte de SWI-Prolog.

## Verificación

Ejecuta estos comandos desde la carpeta principal del proyecto.

```sh
python tests/verificar.py
swipl -q -s prolog/pruebas.pl -g run_tests -t halt
```

El primer comando comprueba los 41 casos de la Unidad 1 y revisa entradas inválidas, una tabla de 32 filas, equivalencias, contraejemplos y exportación CSV. El segundo ejecuta las 11 pruebas de Prolog sobre conectivos, evaluación y orden de filas. El botón **Ejecutar pruebas** de la aplicación muestra los resultados de los 41 casos.

En Windows, el historial y la configuración se guardan en `%LOCALAPPDATA%/TablasVerdadGrupo1`.

## Referencias

1. Galindo Lizcano, J. S. (2026). Unidad 1, temas 01 a 06. Material de clase suministrado por el docente, Universidad de Pamplona. Cada caso de prueba indica diapositiva y ejercicio.
2. SWI-Prolog. DCG Grammar rules. https://www.swi-prolog.org/pldoc/man?section=DCG
3. SWI-Prolog. JSON support. https://www.swi-prolog.org/pldoc/man?section=json
4. Python Software Foundation. tkinter. https://docs.python.org/3/library/tkinter.html
5. Python Software Foundation. subprocess. https://docs.python.org/3/library/subprocess.html
