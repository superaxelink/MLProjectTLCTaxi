import pandas as pd
import datetime as dt
import pytest

from pipelines.features import filter_dates, filter_zones, build_traffic, build_traffic, build_features

def test_filter_dates():

    starting_data = [['a',dt.datetime(2025,3,1)],
             ['b',dt.datetime(2026,2,28)],
             ['c',dt.datetime(2026,3,1)],
             ['d',dt.datetime(2026,3,2)],
             ['e',dt.datetime(2026,3,31)],
             ['f',dt.datetime(2026,4,1)]]

    expected_data = [
            ['c',dt.datetime(2026,3,1)],
            ['d',dt.datetime(2026,3,2)],
            ['e',dt.datetime(2026,3,31)]
    ]

    df = pd.DataFrame(starting_data, columns=["name","pickup_datetime"])

    expected = pd.DataFrame(expected_data, columns=["name","pickup_datetime"])

    # Act
    result = filter_dates(df,dt.datetime(2026,3,1),dt.datetime(2026,4,1)).reset_index(drop=True)

    # Assert
    assert expected.equals(result) 

def test_filter_dates_empty():
    """Si no hay viajes en el rango, devuelve DataFrame vacío."""
    df = pd.DataFrame({
        'name': ['a', 'b'],
        'pickup_datetime': pd.to_datetime(['2025-01-01', '2025-02-01'])
    })
    
    result = filter_dates(df, pd.Timestamp('2026-03-01'), pd.Timestamp('2026-04-01'))
    
    assert len(result) == 0

def test_filter_dates_edges():
    """El inicio es inclusivo, el fin es exclusivo."""
    df = pd.DataFrame({
        'name': ['a', 'b', 'c'],
        'pickup_datetime': pd.to_datetime([
            '2026-03-01 00:00:00',   # ← incluir
            '2026-03-31 23:59:59',   # ← incluir
            '2026-04-01 00:00:00',   # ← excluir
        ])
    })
    
    result = filter_dates(df, pd.Timestamp('2026-03-01'), pd.Timestamp('2026-04-01'))
    
    assert len(result) == 2
    assert 'c' not in result['name'].values

def test_filter_zones():
    """Zonas con menos de min_trips viajes se eliminan."""
    # Zona 1: 3 viajes (>= 2, se mantiene)
    # Zona 2: 1 viaje (< 2, se elimina)
    # Zona 3: 2 viajes (>= 2, se mantiene)
    df = pd.DataFrame({
        'pulocationid': [1, 1, 1, 2, 3, 3],
        'trip_id': ['a', 'b', 'c', 'd', 'e', 'f'],
    })
    
    result = filter_zones(df, min_trips=2)
    
    # Zona 1 (3 viajes) y zona 3 (2 viajes) se mantienen
    # Zona 2 (1 viaje) se elimina
    assert set(result['pulocationid'].unique()) == {1, 3}
    assert len(result) == 5   # 3 de zona 1 + 2 de zona 3
    assert 'd' not in result['trip_id'].values  # el viaje de zona 2

def test_filter_zones_edge():
    """Una zona con exactamente min_trips viajes se mantiene."""
    df = pd.DataFrame({
        'pulocationid': [1, 1, 2, 2, 2, 3],
        'trip_id': ['a', 'b', 'c', 'd', 'e', 'f'],
    })
    # Zona 1: 2 viajes (== min_trips, se mantiene)
    # Zona 2: 3 viajes (>= min_trips, se mantiene)
    # Zona 3: 1 viaje (< min_trips, se elimina)
    
    result = filter_zones(df, min_trips=2)
    
    assert set(result['pulocationid'].unique()) == {1, 2}

def test_filter_zones_empty():
    """Si todas las zonas tienen < min_trips, devuelve vacío."""
    df = pd.DataFrame({
        'pulocationid': [1, 2, 3],
        'trip_id': ['a', 'b', 'c'],
    })
    
    result = filter_zones(df, min_trips=1000)
    
    assert len(result) == 0

def test_build_traffic():
    """Agrupa por zona/hora, cuenta viajes y deriva features temporales."""
    # Arrange: 4 viajes en 2 zonas, 2 horas
    df = pd.DataFrame({
        'pickup_datetime': pd.to_datetime([
            '2026-03-02 08:15:00',   # lunes 8 AM, zona 1
            '2026-03-02 08:45:00',   # lunes 8 AM, zona 1
            '2026-03-02 09:10:00',   # lunes 9 AM, zona 1
            '2026-03-02 08:20:00',   # lunes 8 AM, zona 2
        ]),
        'pulocationid': [1, 1, 1, 2],
    })
    
    # Act
    result = build_traffic(df)
    
    # Assert: estructura
    assert list(result.columns) == [
        'pickup_hour', 'pulocationid', 'trip_count',
        'hour', 'day_of_week', 'is_weekend'
    ]
    
    # Assert: conteos
    assert len(result) == 3   # (8 AM, zona 1), (9 AM, zona 1), (8 AM, zona 2)
    
    # Zona 1 a las 8 AM: 2 viajes
    zona1_8am = result[(result['pulocationid'] == 1) & (result['hour'] == 8)]
    assert len(zona1_8am) == 1
    assert zona1_8am['trip_count'].iloc[0] == 2
    
    # Zona 1 a las 9 AM: 1 viaje
    zona1_9am = result[(result['pulocationid'] == 1) & (result['hour'] == 9)]
    assert zona1_9am['trip_count'].iloc[0] == 1
    
    # Zona 2 a las 8 AM: 1 viaje
    zona2_8am = result[(result['pulocationid'] == 2) & (result['hour'] == 8)]
    assert zona2_8am['trip_count'].iloc[0] == 1
    
    # Assert: features temporales
    assert (result['day_of_week'] == 0).all()   # 2026-03-02 es lunes
    assert (result['is_weekend'] == 0).all()    # lunes no es fin de semana

def test_build_traffic_fin_de_semana():
    """is_weekend es 1 para sábado y domingo."""
    df = pd.DataFrame({
        'pickup_datetime': pd.to_datetime([
            '2026-03-07 10:00:00',   # sábado
            '2026-03-08 10:00:00',   # domingo
        ]),
        'pulocationid': [1, 2],
    })
    
    result = build_traffic(df)
    
    assert (result['is_weekend'] == 1).all()
    assert set(result['day_of_week'].unique()) == {5, 6}   # sábado, domingo

def test_build_traffic_redondea_hora():
    """pickup_hour redondea al inicio de la hora."""
    df = pd.DataFrame({
        'pickup_datetime': pd.to_datetime([
            '2026-03-02 08:15:00',
            '2026-03-02 08:45:00',
            '2026-03-02 08:59:59',
        ]),
        'pulocationid': [1, 1, 1],
    })
    
    result = build_traffic(df)
    
    # Los 3 son de la misma hora (8 AM)
    assert len(result) == 1
    assert result['trip_count'].iloc[0] == 3
    assert result['pickup_hour'].iloc[0] == pd.Timestamp('2026-03-02 08:00:00')

def test_build_features():
    """build_features aplica filtros y construye features."""
    # Arrange: df con fechas fuera de rango, zonas con pocos viajes, y viajes válidos
    df = pd.DataFrame({
        'pickup_datetime': pd.to_datetime([
            '2025-12-31 23:00:00',   # ← fuera de rango (antes)
            '2026-03-01 00:30:00',   # ← válido
            '2026-03-01 00:45:00',   # ← válido
            '2026-04-01 00:00:00',   # ← fuera de rango (después, exclusivo)
            '2026-03-15 08:00:00',   # ← válido
        ]),
        'pulocationid': [1, 1, 1, 1, 1],
        # Zona 1: 3 viajes válidos (>= min_trips=2)
    })
    
    # Act
    result = build_features(df, min_trips=1)
    
    # Assert: filas esperadas
    # Zona 1: 2 horas distintas (00:00 con 2 viajes, 08:00 con 1 viaje)
    # Zona 2: eliminada
    print(result)
    assert len(result) == 2
    assert set(result['pulocationid'].unique()) == {1}
    
    # Assert: trip_count correcto
    hora_0 = result[result['hour'] == 0]
    assert hora_0['trip_count'].iloc[0] == 2   # 2 viajes a las 00:00
    
    hora_8 = result[result['hour'] == 8]
    assert hora_8['trip_count'].iloc[0] == 1   # 1 viaje a las 08:00

# def test_build_traffic():
#     df = pd.DataFrame({
#         'pulocationid': [1, 1, 1, 2, 3, 3],
#         'trip_id': ['a', 'b', 'c', 'd', 'e', 'f'],
#     })