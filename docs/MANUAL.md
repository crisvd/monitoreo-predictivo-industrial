# Manual de uso

## 1. Para qué sirve
Para comparar formas de avisar fallas de máquinas **antes** de que ocurran, y medir el costo de cada una en falsas alarmas. Sirve como plantilla: hoy usa datos simulados.

## 2. Qué hace
1. Genera lecturas de 12 máquinas durante 60 días, con fallas conocidas.
2. Entrena cuatro detectores y elige el umbral de cada uno.
3. Los prueba con datos nuevos.
4. Calcula el OEE diario por máquina.
5. Entrega un reporte, una gráfica y archivos CSV para Power BI.

## 3. Instalación
Necesitas [Python 3.12 o 3.13](https://www.python.org/downloads/) y [Git](https://git-scm.com/).

```bash
git clone https://github.com/crisvd/monitoreo-predictivo-industrial
cd monitoreo-predictivo-industrial
python -m venv .venv
.venv\Scripts\activate          # Windows (PowerShell o CMD)
source .venv/bin/activate       # Linux o macOS
pip install -r requirements.txt
```

## 4. Puesta en marcha
```bash
python -m monitor
```
Tarda alrededor de un minuto. Para repetir el experimento con 12 sorteos, que es el resultado del README, usa `python -m monitor.draws` (`reports/draws.md`). Al terminar tendrás:

| Archivo | Contenido |
|---|---|
| `reports/results.md` | Tablas de validación y prueba |
| `reports/example.png` | Una falla y su alarma |
| `data/powerbi/sensors_hourly.csv` | Sensores promediados por hora (datos de prueba) |
| `data/powerbi/oee_daily.csv` | Disponibilidad, rendimiento, calidad y OEE |
| `data/powerbi/failures.csv` | Fallas reales de la simulación |
| `data/powerbi/alarms.csv` | Alarmas de cada detector |

## 5. Cómo leer el reporte
- **Fallas avisadas:** con alarma entre 72 horas y 1 hora antes.
- **Aviso (mediana):** cuántas horas antes, con tope de 72.
- **Falsas alarmas:** episodios que no preceden a ninguna falla. Alarmas separadas por menos de 12 horas cuentan como una; una alarma continua se cuenta de nuevo cada 72 horas.
- **0/9** en una columna: ninguna de las 9 fallas de ese tipo se avisó.

## 6. Cambiar la configuración
| Qué | Dónde |
|---|---|
| Límite de falsas alarmas | `MAX_FALSE_PER_MACHINE_MONTH` en `monitor/score.py` |
| Ventana de aviso | `USEFUL`, `MIN_LEAD` en `monitor/score.py` |
| Máquinas y días | `fit_all()` y `test_set()` en `monitor/run.py` |
| Fallas simuladas | `GRADUAL`, `UNSEEN` en `monitor/simulate.py` |

## 7. Usarlo con datos reales
Necesitas un archivo con las columnas `machine, time, state, load, ambient, vibration, temperature, current, pressure, units, ideal_units, scrap` (cada 5 minutos, ordenado por máquina y hora; `state` es `running`, `failure` o `planned_stop`) y otro con `machine, time, kind` de las fallas pasadas. Cambia `simulate()` por tu lectura de datos. Antes revisa: que los sensores estén calibrados, que las fechas de falla sean confiables y que tengas permiso para usar los datos.

## 8. Pruebas
```bash
pip install -r requirements-dev.txt
python -m pytest
```

## 9. Problemas comunes
| Síntoma | Solución |
|---|---|
| PowerShell no deja activar el entorno | Usa `.venv\Scripts\python -m monitor`, sin activar |
| `No module named monitor` | Ejecuta desde la carpeta del proyecto |
| Falla al instalar paquetes | Revisa que sea Python 3.12 o 3.13 |
