import datetime as dt
import pandas as pd

def filter_dates(df, start, end):
    """Filtra viajes fuera del rango temporal."""
    return df[(df['pickup_datetime'] >= start) & (df['pickup_datetime'] < end)]


def filter_zones(df, min_trips=1000):
    """Filtra zonas con menos de min_trips viajes."""
    zone_totals = df.groupby('pulocationid').size()
    valid_zones = zone_totals[zone_totals >= min_trips].index
    return df[df['pulocationid'].isin(valid_zones)]


def build_traffic(df):
    """Agrega viajes por zona/hora y construye features."""
    traffic = df.groupby([
        df['pickup_datetime'].dt.floor('h').rename('pickup_hour'),
        'pulocationid'
    ]).size().reset_index(name='trip_count')

    # Agregar nombres de zonas si están disponibles
    if 'puzone_name' in df.columns:
        traffic['puzone_name'] = df['puzone_name']

    traffic['hour'] = traffic['pickup_hour'].dt.hour
    traffic['day_of_week'] = traffic['pickup_hour'].dt.dayofweek
    traffic['is_weekend'] = traffic['day_of_week'].isin([5, 6]).astype('int8')
    
    return traffic


def build_features(df, start_date=pd.Timestamp(2026,3,1), end_date=pd.Timestamp(2026,4,1), min_trips=500):
    """Construye features para predecir trip_count.
    
    Decisiones tomadas en EDA:
    - Filtrar zonas con < 1000 viajes
    - Agregar por zona/hora
    - Derivar hour, day_of_week, is_weekend
    """

    # FIltrar dates
    df = filter_dates(df, start_date, end_date)

    # Filtrar zonas
    df = filter_zones(df, min_trips=min_trips)
    # zone_totals = df.groupby('pulocationid').size()
    # valid_zones = zone_totals[zone_totals >= min_trips].index
    # df = df[df['pulocationid'].isin(valid_zones)]
    
    # Agregar
    traffic = build_traffic(df)
    # traffic = df.groupby([
    #     df['pickup_datetime'].dt.floor('h').rename('pickup_hour'),
    #     'pulocationid'
    # ]).size().reset_index(name='trip_count')
    
    # # Features temporales
    # traffic['hour'] = traffic['pickup_hour'].dt.hour
    # traffic['day_of_week'] = traffic['pickup_hour'].dt.dayofweek
    # traffic['is_weekend'] = traffic['day_of_week'].isin([5, 6]).astype('int8')
    
    return traffic