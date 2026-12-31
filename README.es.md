# Monitoreo predictivo industrial

[English version](README.md)

**¿Se puede avisar que una máquina va a fallar, con tiempo para actuar y sin dar falsas alarmas a cada rato?**

Doce máquinas simuladas reportan vibración, temperatura, corriente y presión cada 5 minutos. Se comparan cuatro detectores con la misma regla: como máximo una falsa alarma por máquina al mes, con umbrales elegidos en un conjunto de datos y congelados antes de la prueba.

![Vibración antes de una falla de rodamiento](reports/example.png)

## Resultado en datos nuevos

La prueba usa otra semilla y agrega un tipo de falla (`seal_leak`, fuga de sello) que ningún detector vio.

| Detector | Fallas avisadas | Aviso (mediana) | Falsas alarmas por máquina-mes | Falla nueva |
|---|---|---|---|---|
| Límites fijos (lo habitual) | 32/37 | 29,5 h | 1,54 | 9/9 |
| Carta de control (EWMA) | 34/37 | 67,1 h | 1,88 | 9/9 |
| Isolation Forest | 23/37 | 22,3 h | 0,12 | **0/9** |
| Supervisado (¿falla en 48 h?) | 25/37 | 49,6 h | 0,71 | **0/9** |

**Qué dice**
- En validación, Isolation Forest parecía el mejor: 33/38 sin falsas alarmas. En la prueba no vio **ninguna** falla nueva. Elegir el modelo solo con validación habría sido un error.
- Los dos que sí la vieron **rompieron el límite de falsas alarmas** con el que se ajustaron.
- Las fallas repentinas, sin síntomas previos, casi nunca se avisaron (a lo más 1 de 4).
- Ningún detector gana. El paso siguiente sería combinar un modelo silencioso con una red estadística simple y probarlo con una semilla **nueva**.

## Documentación

- [Manual de uso, de la instalación a la puesta en marcha](docs/MANUAL.md)
- [El porqué de cada decisión](docs/DECISIONES.md)
- [Cómo armar el tablero en Power BI](docs/POWERBI.md)

## Límites

Los datos son **simulados** y el mismo autor escribió el simulador y los detectores: muestra el método, no el rendimiento en una planta real. Se asume que los primeros 5 días de cada máquina son sanos. No se incluye un archivo `.pbix`.
