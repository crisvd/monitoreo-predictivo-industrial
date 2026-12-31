# El porqué de cada decisión

| Decisión | Por qué | Qué costó / cuándo la cambiaría |
|---|---|---|
| Datos simulados | Se conoce con certeza cuándo y por qué falló cada máquina, y no expone datos de ninguna empresa | No prueba nada sobre una planta real |
| Comparar contra límites fijos | Es lo que muchas plantas ya hacen; un modelo debe ganarle a eso para justificarse | - |
| Restar el efecto de la carga y la temperatura ambiente | Más carga sube la corriente sin que haya falla. Sin esto, el detector avisa por producir más | Supone una relación lineal |
| Quitar el desfase propio de cada máquina | Dos máquinas iguales no miden igual | Supone que sus primeros 5 días son sanos |
| Suavizar antes de alarmar | Un pico suelto no es una falla | Retrasa el aviso |
| Medir episodios, no puntos | A mantención le llega un aviso, no 200 lecturas | La separación de 12 h es un criterio propio |
| Límite de falsas alarmas primero, detección después | Si hay demasiadas alarmas, la gente deja de mirarlas | El valor correcto depende del costo de parar y revisar |
| Entrenar, validar y probar con semillas distintas | Elegir el umbral con los datos de prueba infla el resultado | Una sola semilla por conjunto es poco |
| Falla nunca vista en la prueba | En planta aparecen fallas que nadie etiquetó | Fue lo que mostró el punto débil de dos detectores |
| No usar redes neuronales | Con pocas decenas de fallas no hay datos para justificarlas, y son más difíciles de explicar | Las probaría con años de historia real |
| No ajustar después de ver la prueba | Si se ajusta, esos datos dejan de ser una prueba | Una mejora necesita una semilla nueva |

## Preguntas que te pueden hacer
- **¿Cuál pondrías en producción?** Ninguno solo. Partiría con la carta de control, que se explica fácil, y revisaría sus falsas alarmas con quienes mantienen la máquina.
- **¿Por qué falló Isolation Forest con la fuga?** No lo investigué. Se puede revisar comparando su puntaje durante la fuga con el de un periodo sano.
- **¿Por qué el aviso llega a 67 horas?** La mediana está topada en 72 y una alarma encendida de forma casi permanente también puede sumar; por eso se mira junto a las falsas alarmas.
