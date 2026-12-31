# Monitoreo predictivo industrial

[English version](README.md)

**¿Se puede avisar que una máquina va a fallar, con tiempo para actuar y sin dar falsas alarmas a cada rato?**

Doce máquinas simuladas reportan vibración, temperatura, corriente y presión cada 5 minutos. Se comparan cuatro detectores con la misma regla: como máximo una falsa alarma por máquina al mes, con umbrales elegidos en un conjunto de datos y congelados antes de la prueba.

![Vibración antes de una falla de rodamiento](reports/example.png)

## Resultado: 12 sorteos independientes

Cada sorteo tiene sus propios datos de entrenamiento, validación y prueba. La prueba agrega una falla (`seal_leak`, fuga de sello) que ningún detector vio.

| Detector | Fallas conocidas | Falla nueva | Sorteos sobre el límite de falsas alarmas |
|---|---|---|---|
| Límites fijos (lo habitual) | 218/296 | 74/88 | 2 de 12 |
| **Carta de control (EWMA)** | **292/296** | **88/88** | 1 de 12 (1,04 contra un límite de 1) |
| Isolation Forest | 293/296 | 26/88 | 0 de 12 |
| Supervisado (¿falla en 48 h?) | 296/296 | **1/88** | 0 de 12 |

**Qué dice**
- **El método estadístico más simple fue el mejor en conjunto:** igualó a los modelos en las fallas conocidas y fue el único que vio todas las nuevas.
- **El supervisado es perfecto en lo que le enseñaron y ciego al resto.**
- **Isolation Forest es todo o nada:** vio todas las fallas nuevas en 4 sorteos y ninguna en los otros 8.
- Las fallas repentinas, sin síntomas, prácticamente nunca se avisaron (a lo más 1 de 57).

**Un error que vale la pena leer.** La primera versión usó un solo sorteo y concluyó que ningún detector ganaba. Al corregir un error sin relación (el día de la parada semanal) cambió el sorteo, e Isolation Forest pasó de 0/9 a 9/9 fallas nuevas. Por eso ahora el experimento se repite 12 veces.

Tablas completas: [12 sorteos](reports/draws.md) · [un sorteo en detalle](reports/results.md).

## Documentación

- [Manual de uso, de la instalación a la puesta en marcha](docs/MANUAL.md)
- [El porqué de cada decisión](docs/DECISIONES.md)
- [Cómo armar el tablero en Power BI](docs/POWERBI.md)

## Límites

Los datos son **simulados** y el mismo autor escribió el simulador y los detectores: muestra el método, no el rendimiento en una planta real. Se asume que los primeros 5 días de cada máquina son sanos. Todos los detectores, incluso los no supervisados, usan las fechas de fallas pasadas para excluir de sus datos "sanos" los días previos a cada una. El simulador hace que la carga afecte a los sensores en línea recta, justo lo que supone la carta de control: en una planta real su ventaja podría ser menor. No se incluye un archivo `.pbix`.
