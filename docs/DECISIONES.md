# El porqué de cada decisión

| Decisión | Por qué | Qué costó / cuándo la cambiaría |
|---|---|---|
| Datos simulados | Se conoce con certeza cuándo y por qué falló cada máquina, y no expone datos de ninguna empresa | No prueba nada sobre una planta real |
| Comparar contra límites fijos | Es lo que muchas plantas ya hacen; un modelo debe ganarle a eso para justificarse | - |
| Restar el efecto de la carga y la temperatura ambiente | Más carga sube la corriente sin que haya falla. Sin esto, el detector avisa por producir más | Supone una relación lineal |
| Quitar el desfase propio de cada máquina | Dos máquinas iguales no miden igual | Supone que sus primeros 5 días son sanos |
| Suavizar antes de alarmar | Un pico suelto no es una falla | Retrasa el aviso |
| Medir episodios, no puntos | A mantención le llega un aviso, no 200 lecturas | La separación de 12 h es un criterio propio |
| Cortar los episodios largos cada 72 h | Una alarma que nunca se apaga acertaría todas las fallas sin contar como falsa | Una alarma falsa de más de 72 h cuenta más de una vez |
| Límite de falsas alarmas primero, detección después | Si hay demasiadas alarmas, la gente deja de mirarlas | El valor correcto depende del costo de parar y revisar |
| Entrenar, validar y probar con semillas distintas | Elegir el umbral con los datos de prueba infla el resultado | - |
| Repetir todo con 12 sorteos | Con uno solo, Isolation Forest daba 0/9 o 9/9 según la suerte, y la conclusión cambiaba | Tarda cerca de un minuto |
| Falla nunca vista en la prueba | En planta aparecen fallas que nadie etiquetó | Fue lo que mostró el punto débil del modelo supervisado |
| No usar redes neuronales | Con pocas decenas de fallas no hay datos para justificarlas, y son más difíciles de explicar | Las probaría con años de historia real |
| No ajustar después de ver la prueba | Si se ajusta, esos datos dejan de ser una prueba | Una mejora necesita una semilla nueva. Sí se corrigieron dos errores después de publicar (el día de la parada semanal y el conteo de alarmas largas), sin tocar detectores ni semillas; los resultados cambiaron y se publican los nuevos |

## Preguntas que te pueden hacer
- **¿Cuál pondrías en producción?** La carta de control: vio 292 de 296 fallas conocidas y las 88 nuevas, y se explica fácil. El supervisado puede sumar en las fallas ya conocidas. Antes la probaría con datos reales, porque el simulador le favorece (la carga afecta en línea recta), y revisaría sus falsas alarmas con quienes mantienen la máquina.
- **¿Por qué el supervisado no vio la fuga?** Aprendió con fallas donde los sensores suben; en la fuga, presión y corriente bajan. Es la explicación más probable, pero no la comprobé.
- **¿Por qué el aviso llega a 72 horas?** Es el tope: la alarma ya estaba encendida 72 horas antes en la mitad o más de las fallas avisadas. Una alarma siempre encendida también lo lograría; por eso los episodios se cortan cada 72 h y los tramos que no preceden a una falla cuentan como falsas alarmas.
