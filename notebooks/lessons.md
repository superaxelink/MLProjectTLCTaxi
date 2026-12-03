## Lección: verificar con value_counts, no con head()

**Problema:** `print(df.head())` puede ocultar información. Pandas trunca 
el display cuando todos los valores son del mismo día.

**Solución:** usar `value_counts()` o filtrar por un valor específico.

**Ejemplo:** `conteo['pickup_hour'].dt.hour.value_counts()` confirma que 
hay 24 horas distintas, aunque `head()` solo muestre `2026-03-01`.