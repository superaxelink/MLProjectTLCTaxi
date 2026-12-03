import os 
import numpy as np
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
from pathlib import Path
from sklearn import metrics, svm
# Reduccion de dimensionalidad 
from sklearn.decomposition import PCA
from xgboost import XGBClassifier
# Facilita la divisoin de datos
from sklearn.model_selection import train_test_split

# Metodos basados en ensamblaje
#from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
# Algoritmos de regresion lineal (tamhien regularizaciones), clasificaion lineal y modelos bayesianos
#from sklearn.linear_model import LinearRegression, LogisticRegression, SGDOneClassSVM, SGDClassifier, SGDRegressor
# Algoritmos de aprendizaje no supervisado
#from sklearn.cluster import k_means, dbscan
# Herramientas para limpieza y transformacion de datos como escaladores y codificadores.
#from sklearn.preprocessing import StandardScaler, MinMaxScaler, OneHotEncoder
# Metricas para evaluar el rendimiento de clasificaion (exactitud, F1-score, AUC-ROC) y regresion (MAE, MSE, R2)
# Algoritmos basados en vecinos mas cercanos para clasificacion y regresion
#from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor, KNeighborsTransformer

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

aggregated_data_dir = Path( f'{PROJECT_ROOT}/{os.getenv("AGGREGATED_DATA_DIR","data/aggregated")}/traffic_2026-03.parquet')

print(aggregated_data_dir)

df = pd.read_parquet(aggregated_data_dir)

train, test = train_test_split(df)


print(train.head())
print(test.head())
#train = train_test_split()