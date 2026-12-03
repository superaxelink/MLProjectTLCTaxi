# Template de EDA

## 1. Dataset (30 min)
- Shape, columnas, tipos
- Rango temporal
- Filtros iniciales

Preguntas:

¿Cuántas filas y columnas?
¿Qué tipo tiene cada columna?
¿Qué rango temporal cubre?
¿Hay datos que no deberían estar (fechas fuera de rango)?

Decisión: ¿filtro algo? (fechas basura, duplicados)

## 2. Target (30 min)
- Distribución
- Balance / sesgo
- Outliers, ceros
- ¿Transformación?

Bloque 2: Entender el target
Preguntas:

¿Cómo se distribuye?
¿Está balanceado? (clasificación) o ¿está sesgado? (regresión)
¿Hay outliers?
¿Hay muchos ceros?
Output: distribución del target.

Decisión: ¿el target es viable? ¿Necesita transformación (log)? ¿Necesita filtrar outliers?

## 3. Features candidatas (1 hora)
- Cada feature vs target
- Patrones claros
- ¿Lineal o no lineal?

Bloque 3: Entender las features candidatas
Preguntas:

Para cada feature: ¿cómo se relaciona con el target?
¿Hay patrones claros?
¿La relación es lineal o no lineal?
Output: visualizaciones de cada feature vs target.

Decisión: ¿qué features son candidatas? ¿Cuáles descarto ya?

## 4. Problemas (30 min)
- Nulos, duplicados
- Valores fuera de rango
- Inconsistencias

Preguntas:
¿Hay nulos? ¿Dónde? ¿Por qué?
¿Hay duplicados?
¿Hay valores fuera de rango?
¿Hay inconsistencias?
Output: lista de problemas.

Decisión: ¿cómo manejo cada problema? (drop, fill, flag)

## 5. Data leakage (30 min)
- Features que "saben" el futuro
- Target disfrazado

Preguntas:

¿Alguna feature "sabe" el futuro del target?
¿Alguna feature es el target disfrazado?
¿Alguna feature solo está disponible después del evento?
Output: lista de features con leakage.

Decisión: ¿qué features excluyo por leakage?

## 6. Documentar (30 min)
- Decisiones en docs/decisions.md
- Features candidatas para entrenamiento

## Regla: 2-3 horas máximo. Decidir con lo que tengas.


Insights
1. Tiempo limitado
2-3 horas máximo. Si no has decidido features en 3 horas, decide con lo que tienes.

2. Cada análisis responde una pregunta
No hagas gráficos "porque sí". Cada gráfico debe responder: ¿esta feature aporta al target?

3. Documenta mientras exploras
No dejes la documentación para el final. Anota decisiones cuando las tomas.

4. No decidas features en el EDA
El EDA propone features candidatas. El entrenamiento decide cuáles usar.

5. No te obsesiones con cada detalle
Si algo no rompe el pipeline, anótalo y sigue.


Ejemplo de este acso

1. Dataset	✅ Yellow + Green, 3M filas, 20 columnas
2. Target	✅ trip_count, 15.5% ceros
3. Features	✅ hour, day_of_week, is_weekend, pulocationid
4. Problemas	✅ Fechas basura, 47% ceros iniciales
5. Leakage	✅ airport_fee excluida
6. Documentar	⏳ Pendiente en docs/decisions.md