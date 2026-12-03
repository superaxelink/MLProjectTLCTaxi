# Roadmap completo: Pipeline ETL + ML

Template para proyectos de datos end-to-end. Adaptable a cualquier dominio.

**Estructura general:**
- **Fase 1:** ETL (datos crudos → datos limpios)
- **Fase 2:** Modelado (datos limpios → modelo entrenado)
- **Fase 3:** Despliegue (modelo → producción)

---

# FASE 1: ETL

## 1.0. Setup inicial

**Objetivo:** proyecto vacío pero ejecutable.

- [ ] Crear estructura de proyecto (`src/`, `tests/`, `data/`, `notebooks/`, `docs/`)
- [ ] `pyproject.toml` con metadata y config de pytest
- [ ] `.gitignore` (excluir `.venv/`, `data/`, `logs/`, `.env`)
- [ ] `.env.example` con variables de entorno documentadas
- [ ] `git init` y primer commit
- [ ] Editable install (`pip install -e .`) o `pythonpath` en pytest
- [ ] Verificar imports: `from pipelines.X import ...` (sin `src.`)

**Salida:** `pytest` corre (aunque no haya tests), `python -m pipelines` arranca (aunque falle).

---

## 1.1. Extract

**Archivo:** `src/pipelines/extract.py`

**Objetivo:** descargar los datos crudos de la fuente externa.

- [ ] Función `create_url(cfg, taxi_type, date) -> str`
- [ ] Función `create_filepath(cfg, taxi_type, date) -> Path`
- [ ] Función `download_file(cfg, taxi_type, date) -> tuple[Path, str] | None`
  - [ ] Skip si el archivo ya existe
  - [ ] Descarga con `requests.get(stream=True)`
  - [ ] Escritura atómica (staging + swap: `.tmp` → `rename`)
  - [ ] Validación del parquet descargado con `_validate_parquet`
  - [ ] Manejo de excepciones: `HTTPError`, `ConnectionError`, `Timeout`, `RequestException`
  - [ ] Reintentos con backoff exponencial (opcional: `tenacity`)
- [ ] Función `extract_data(cfg, date, max_workers) -> dict[str, Path]`
  - [ ] `ThreadPoolExecutor` para descarga paralela
  - [ ] Devuelve dict `{tipo: ruta}` (no lista, para evitar dependencia de orden)

**Tests:** `tests/test_extract.py`

- [ ] `create_url` construye la URL correcta
- [ ] `create_filepath` construye la ruta correcta
- [ ] `download_file` skip si existe (con `mock.assert_not_called()`)
- [ ] `download_file` descarga exitosa (con parquet real generado en memoria)
- [ ] `download_file` parquet inválido → `None` + borra archivo
- [ ] `download_file` timeout → `None` (con `side_effect`)
- [ ] `download_file` HTTPError → `None`
- [ ] `download_file` ConnectionError → `None`
- [ ] `extract_data` devuelve dict con N tipos

**Salida:** archivos parquet en `data/raw/`.

---

## 1.2. Transform

**Archivos:** `src/pipelines/config.py`, `src/pipelines/transform.py`

**Objetivo:** limpiar, tipar, y aplicar reglas de negocio al DataFrame.

- [ ] Config con `TAXI_SCHEMAS` (dataclass frozen)
  - [ ] `datetime_cols`, `critical_cols`, `int_cols`, `float_cols`
  - [ ] `categorical_cols`, `fill_defaults`, `exclude_rules`
- [ ] Motor de reglas `OPS` (`eq`, `ne`, `lt`, `le`, `gt`, `ge`, `in`, `not_in`)
- [ ] Función `transform(df, schema) -> pd.DataFrame`
  - [ ] 1. Normalizar nombres de columnas
  - [ ] 2. Parsear datetimes (`errors='coerce'`)
  - [ ] 3. Drop nulos en críticas + duplicados
  - [ ] 4. Aplicar reglas de exclusión
  - [ ] 5. Rellenar defaults
  - [ ] 6. Castear ints (tolerante a columnas ausentes)
  - [ ] 7. Castear floats
  - [ ] 8. Castear categoricals
- [ ] Tolerancia a columnas ausentes (`if col in df.columns`)

**Tests:** `tests/test_transform.py`

- [ ] Dropea filas según reglas de exclusión
- [ ] Rellena defaults correctamente
- [ ] Castea tipos correctamente
- [ ] Tolera columnas ausentes (no rompe)
- [ ] Dropea nulos en columnas críticas
- [ ] Normaliza nombres de columnas

**Salida:** DataFrame limpio, tipado, y con reglas de negocio aplicadas.

---

## 1.3. Load

**Archivo:** `src/pipelines/load.py`

**Objetivo:** persistir el DataFrame transformado de forma atómica e idempotente.

- [ ] Función `load(df, output_path) -> Path`
  - [ ] Validar `df.empty` → `raise ValueError`
  - [ ] Crear directorio (`mkdir(parents=True, exist_ok=True)`)
  - [ ] Escritura atómica (staging + swap)
  - [ ] Idempotente (sobrescribe)
  - [ ] Logging

**Tests:** `tests/test_load.py`

- [ ] `load` escribe archivo con filas correctas
- [ ] `load` crea directorios anidados
- [ ] `load` es idempotente (no duplica al correr dos veces)
- [ ] `load` falla con `ValueError` si `df.empty`
- [ ] `load` no escribe nada si `df` está vacío

**Salida:** parquet en `data/processed/`.

---

## 1.4. CLI y orquestación

**Archivo:** `src/pipelines/__main__.py`

**Objetivo:** pipeline ejecutable desde línea de comandos.

- [ ] `argparse` con `--date` (y opcionalmente `--taxi`, `--force`)
- [ ] Función `main()` que orquesta extract → transform → load
- [ ] Configuración de logging
- [ ] Exit codes: 0 éxito, 1 fallo
- [ ] `if __name__ == "__main__": sys.exit(main())`

**Verificación:**

- [ ] `python -m pipelines --date 2026-03` corre completo
- [ ] `python -m pipelines --help` muestra la ayuda
- [ ] `python -m pipelines` (sin args) usa defaults

**Salida:** pipeline ejecutable end-to-end desde CLI.

---

## 1.5. Infraestructura

**Archivo:** `src/pipelines/config.py`

**Objetivo:** logging robusto y configuración por entorno.

- [ ] `setup_logging()`
  - [ ] Handler a consola
  - [ ] Handler a archivo con `RotatingFileHandler` (maxBytes, backupCount)
  - [ ] Nivel configurable por env var (`LOG_LEVEL`)
- [ ] `PROJECT_ROOT` calculado con `Path(__file__).resolve().parent.parent.parent`
- [ ] Config por env vars (`os.getenv("RAW_DATA_DIR", "data/raw")`)
- [ ] `.env` + `.env.example`
- [ ] `python-dotenv` cargado en `__main__.py`

**Salida:** pipeline listo para producción (local o VPS).

---

## 1.6. Documentación

**Objetivo:** proyecto comprensible para cualquiera que lo abra.

- [ ] `docs/decisions.md` con decisiones de negocio
  - [ ] Por qué se excluyen ciertos datos
  - [ ] Por qué ciertos defaults
  - [ ] Referencias al diccionario oficial
- [ ] `docs/roadmap.md` (este archivo)
- [ ] `notebooks/raw_exploratory.ipynb` con EDA del raw
- [ ] `TODO.md` con deuda técnica priorizada
- [ ] `README.md` con quickstart y arquitectura

**Salida:** proyecto documentado y reproducible.

---

# FASE 2: MODELADO

## 2.0. EDA — Exploración orientada al target

**Archivo:** `notebooks/target_exploratory.ipynb`

**Objetivo:** entender los datos y decidir qué features valen la pena.

- [ ] Cargar dataset procesado (post-ETL)
- [ ] Definir target y ver distribución (`value_counts(normalize=True)`)
- [ ] **Detectar desbalance de clases** (si aplica)
- [ ] Analizar cada feature candidata vs target (`groupby().describe()`)
- [ ] **Detectar data leakage** (features que "saben" el futuro del target)
- [ ] Detectar outliers que distorsionan
- [ ] Detectar features redundantes (correlación alta entre sí)
- [ ] Documentar hallazgos en `docs/decisions.md`

**Salida:** lista justificada de features candidatas.

---

## 2.1. Features

**Archivo:** `src/pipelines/features.py`

**Objetivo:** construir features y target de forma reproducible.

- [ ] Función `build_features(df) -> pd.DataFrame`
- [ ] Función `build_target(df) -> pd.Series`
- [ ] Cada feature con comentario de **por qué** (basado en EDA)
- [ ] Sin data leakage
- [ ] Tipos eficientes (`int8`, `int16`, `float32` donde aplique)

**Tests:** `tests/test_features.py`

- [ ] `build_features` no introduce NaNs inesperados
- [ ] `build_target` produce solo 0s y 1s (clasificación)
- [ ] No hay data leakage (target no está en features)
- [ ] Shapes compatibles entre X e y

**Salida:** DataFrame listo para `train_test_split`.

---

## 2.2. Train

**Archivo:** `src/models/train.py`

**Objetivo:** primer modelo con métricas de referencia.

- [ ] `train_test_split` (o split temporal si es serie de tiempo)
- [ ] **Baseline tonto** (predecir clase mayoritaria / media)
- [ ] Modelo simple: **logistic regression** (o linear regression)
- [ ] Métricas del baseline y del modelo simple
- [ ] Guardar modelo con `joblib`
- [ ] Loguear métricas

**Tests:** `tests/test_train.py`

- [ ] Split produce shapes correctos
- [ ] Baseline predice sin errores
- [ ] Modelo entrena sin errores
- [ ] Modelo predice con shapes correctos

**Salida:** primer modelo + métricas de referencia.

---

## 2.3. Evaluate

**Archivo:** `src/models/evaluate.py`

**Objetivo:** medir el modelo con las métricas correctas.

**Clasificación:**

- [ ] Accuracy, Precision, Recall, F1
- [ ] ROC-AUC
- [ ] Matriz de confusión
- [ ] Classification report (sklearn)

**Regresión:**

- [ ] MAE, RMSE, R²
- [ ] Gráfico de residuos
- [ ] Distribución de errores

**Salida:** reporte de métricas + visualizaciones.

---

## 2.4. Iterar

**Archivo:** `src/models/train.py` (extender)

**Objetivo:** mejorar el modelo, solo si vale la pena.

- [ ] **Random Forest** (o Gradient Boosting)
- [ ] **XGBoost** o **LightGBM**
- [ ] Feature importance (del mejor modelo)
- [ ] Hyperparameter tuning (GridSearch, Optuna, o manual)
- [ ] Comparar contra baseline y modelo simple

**Regla:** cada iteración debe **mejorar** la anterior. Si no mejora, no vale la complejidad.

**Salida:** modelo final con métricas justificadas.

---

## 2.5. Predict

**Archivo:** `src/models/predict.py`

**Objetivo:** aplicar el modelo a datos nuevos.

- [ ] Función `predict(df) -> pd.Series | np.ndarray`
- [ ] Cargar modelo con `joblib.load()`
- [ ] Aplicar mismas features que en training
- [ ] Validar que las columnas coinciden con las de training
- [ ] CLI opcional para predecir sobre archivos nuevos

**Salida:** script que toma datos crudos y devuelve predicciones.

---

## 2.6. Guardar modelo

**Archivo:** `src/models/train.py` (parte final)

**Objetivo:** persistir el modelo para reuso.

- [ ] `joblib.dump(model, 'models/model_v1.joblib')`
- [ ] Guardar metadata en JSON:

```json
{
  "version": "v1",
  "trained_at": "2026-10-09T15:30:00",
  "model_type": "logistic_regression",
  "features": ["hour", "day_of_week", "fare_amount"],
  "metrics": {"accuracy": 0.82, "f1": 0.79, "roc_auc": 0.85},
  "training_rows": 2405362
}
```

- [ ] Versionado (`model_v1`, `model_v2`, o fecha)
- [ ] Cargar y verificar que predice igual que en training

**Salida:** modelo persistido y reutilizable.

---

# FASE 3: DESPLIEGUE

## 3.0. Empaquetado

**Objetivo:** imagen Docker ejecutable.

- [ ] `Dockerfile` mínimo (`python:3.12-slim`)
- [ ] `.dockerignore` (excluir `data/`, `.venv/`, `tests/`, `notebooks/`)
- [ ] Multi-stage build (opcional, para imagen más pequeña)
- [ ] Usuario no-root
- [ ] Variables de entorno por defecto

**Salida:** `docker build` + `docker run` funciona.

---

## 3.1. Orquestación

**Objetivo:** pipeline corriendo automáticamente.

- [ ] Cron job o scheduler (cron, systemd timer, Prefect, Airflow)
- [ ] Script de ejecución con logs a archivo
- [ ] Retry policy a nivel de job
- [ ] Alertas en fallo (Slack, email, PagerDuty)

**Salida:** pipeline corriendo sin intervención manual.

---

## 3.2. Serving (opcional)

**Si es batch:** no hay serving, solo cron.

**Si es API:**

- [ ] FastAPI con endpoint `/predict`
- [ ] Validación de input con Pydantic
- [ ] Carga del modelo al startup
- [ ] Dockerfile con uvicorn
- [ ] Health check

**Salida:** API que sirve predicciones.

---

## 3.3. Dashboard (opcional)

**Objetivo:** visualización pública para LinkedIn / portafolio.

- [ ] Tableau Public, Streamlit, o similar
- [ ] Visualizaciones del EDA
- [ ] Métricas del modelo
- [ ] Predicciones en tiempo real (si aplica)

**Salida:** link público con visualizaciones.

---

## 3.4. CI/CD

**Objetivo:** calidad asegurada por CI.

- [ ] GitHub Actions: correr `pytest` en cada push
- [ ] GitHub Actions: linter (`ruff`, `black`)
- [ ] GitHub Actions: type check (`mypy`)
- [ ] Pre-commit hooks (opcional)
- [ ] Deploy automático al VPS (opcional)

**Salida:** badge verde en el README.

---

## 3.5. Monitoreo (producción)

**Objetivo:** pipeline observable en producción.

- [ ] Métricas de ejecución (tiempos, filas, errores)
- [ ] Data drift detection
- [ ] Model drift detection
- [ ] Alertas de anomalías
- [ ] Logs centralizados (opcional)

**Salida:** pipeline que avisa cuando algo va mal.

---

# Notas finales

- **No saltar pasos.** El EDA informa features. Features informa modelo. Modelo informa iteración.
- **Cada paso con tests.** Aunque sean básicos.
- **Documentar decisiones.** En `docs/decisions.md`, no en la cabeza.
- **No sobre-ingenierizar.** Baseline → simple → complejo. Solo si mejora.
- **Commit frecuente.** Un commit por paso completado.