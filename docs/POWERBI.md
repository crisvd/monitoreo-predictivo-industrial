# Tablero en Power BI

Ejecuta antes `python -m monitor`.

## Cargar datos
Obtener datos → Texto/CSV → los cuatro archivos de `data/powerbi/`. Revisa que `time` y `day` queden como fecha.

## Modelo
Crea una tabla de máquinas y relaciónala (1 a varios) con las cuatro:

```
Maquinas = DISTINCT(oee_daily[machine])
```

## Medidas
```
Disponibilidad = DIVIDE(SUM(oee_daily[run]), SUM(oee_daily[planned]))
Rendimiento    = DIVIDE(SUM(oee_daily[units]), SUM(oee_daily[ideal_units]))
Calidad        = DIVIDE(SUM(oee_daily[units]) - SUM(oee_daily[scrap]), SUM(oee_daily[units]))
OEE            = [Disponibilidad] * [Rendimiento] * [Calidad]
Fallas         = COUNTROWS(failures)
Alarmas        = COUNTROWS(alarms)
```

Las medidas suman antes de dividir: promediar el OEE de cada día daría el mismo peso a un día corto que a uno completo.

## Páginas sugeridas
1. **Resumen:** tarjetas de OEE y sus tres partes, barras por máquina y tendencia diaria.
2. **Máquina:** líneas de vibración, temperatura, corriente y presión, con la fecha de sus fallas.
3. **Detectores:** alarmas por detector y máquina, con un segmentador de detector.
