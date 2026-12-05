# Estado de cumplimiento

## Programa preparado y verificado localmente

| Requisito | Implementación y evidencia |
|---|---|
| RF1. Interfaz | Ventanas tkinter con las tres operaciones, símbolos, CSV, historial y pruebas |
| RF2. Lectura | DCG de Prolog, paréntesis, precedencia documentada, rechazo de errores y término interpretado |
| RF3. Tablas | Letras distintas, V antes de F, patrón de mitades, subfórmulas y máximo 32 filas |
| RF4. Clasificación | Tres categorías y números de filas verdaderas |
| RF5. Equivalencia | Asignaciones compartidas y primera fila diferente |
| RF6. Argumentos | Premisas múltiples y contraejemplo con premisas V y conclusión F |
| RF7. CSV e historial | CSV UTF-8 para Excel y registro persistente con fecha, hora y zona del sistema |
| RF8. Pruebas | 41 casos con referencia a diapositivas, resultado esperado y botón de ejecución |
| U1 | Cinco conectivos, clasificación, equivalencia y validez por tablas |
| U4 | Hechos, reglas, listas, recursión, findall/3 y forall/2 en Prolog |
| Entorno | SWI-Prolog 9.2.9, bibliotecas incluidas, archivos .pl sin tildes |

Se conservaron los bytes originales del REQUIREMENTS.md del ZIP. Las fuentes de los temas 04 y 05 son las presentaciones corregidas que suministró el usuario. Los PDF anteriores con ejercicios manuscritos no se usan como fuente de resultados esperados.

## Documentación preparada

- Pendón PDF de una página vertical, con las siete secciones exigidas, tres capturas reales y referencias. Se revisó visualmente el renderizado.
- Diez diapositivas editables para la exposición, con notas del presentador y referencias. Se revisaron las diez imágenes y la estructura del archivo.
- Cinco preguntas de Kahoot con opciones, respuestas y explicaciones.
- Guion de exposición, README y propuesta de distribución de aportes.

## Pendiente para la entrega oficial

1. Acceso al repositorio privado original e incorporación de los avances allí.
2. Revisión del código y del README por ambos integrantes, aportes reales y commits con sus cuentas propias.
3. Publicación del Kahoot en la cuenta del grupo para obtener el enlace.
4. Ensayo del programa en el computador de clase y exposición de cada integrante.
5. Envío del correo al docente con los enlaces y adjuntos indicados. No se ha enviado correo.

Estos pasos pendientes no quedan satisfechos por generar archivos locales. El proyecto no se declara entregado ni calificado.

## Copia local de SWI-Prolog

La carpeta `runtime/swipl` contiene una copia local del runtime oficial para facilitar la ejecución en Windows x64. Se obtuvo del instalador oficial 9.2.9 sin instalar paquetes adicionales. Su licencia se conserva en `runtime/swipl/LICENSE`. Esta carpeta está excluida por `.gitignore` y no se incorpora a los commits del proyecto. En otro computador también puede instalarse SWI-Prolog de la manera habitual.
