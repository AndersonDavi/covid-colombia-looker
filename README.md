# COVID-19 en Colombia 2020-2021

Proyecto final de Análisis de Datos. Tablero en Looker Studio con los casos de COVID-19 del INS (corte 31 de diciembre de 2021).

Tablero: https://lookerstudio.google.com/reporting/b06ee90a-b792-4a9a-8323-3f601bcbea49

## Datos

[Casos positivos de COVID-19 en Colombia](https://www.datos.gov.co/Salud-y-Protecci-n-Social/Casos-positivos-de-COVID-19-en-Colombia-/gt2j-8ykr), datos.gov.co. Son 5.157.440 casos y 129.942 muertes.

El CSV original pesa casi 1 GB, no está aquí. En `datos/casos_agregados.csv` está la versión limpia y agrupada que usa el tablero.

## Pasos

1. `scripts/normalizar_columnas.py`: pasa el archivo a UTF-8 y los nombres de columna a snake_case.
2. `scripts/limpieza_y_agregacion.py`: limpia textos, fechas y edades, y agrupa por mes, departamento, rango de edad y sexo (12.931 filas). Revisa que los totales sigan iguales.

```
pip install duckdb
python scripts/limpieza_y_agregacion.py datos_normalizados_db.csv datos/casos_agregados.csv
```

El CSV se sube a Google Sheets y la hoja se conecta a Looker.

Algunas decisiones:
- Muertes por COVID = `recuperado` "Fallecido". `fecha_muerte` incluye unas 22 mil muertes por otras causas.
- Edades en meses o días (menores de 1 año) quedan en 0.
- Días de síntomas a diagnóstico solo entre 0 y 60.
- Barranquilla, Cartagena y Santa Marta se suman a su departamento en el tablero.

## Qué muestra el tablero

Indicadores: 5.157.440 casos, letalidad 2,52 %, 8,7 días promedio de síntomas a diagnóstico.

Preguntas:
1. ¿Cuándo fueron las olas? El pico fue junio de 2021 (834.525 casos).
2. ¿Dónde hubo más casos? Bogotá, 28,7 %.
3. ¿A quiénes afectó más? Mayores de 80: letalidad de 26,8 %.
4. ¿Hombres o mujeres? Hombres 3,24 %, mujeres 1,87 %.
5. ¿Dónde fue más mortal? Norte de Santander, 4,6 %.

Historias:
1. La edad: 1 de cada 4 mayores de 80 que se contagió murió.
2. El tiempo: la letalidad pasó de 6,2 % (abril 2020) a 1,9 % (agosto 2021).
3. El territorio: Norte de Santander tuvo más del doble de letalidad que Bogotá.

Colores del manual del INS (#E43012, #2FB4A8, #235779) y letra Montserrat.
