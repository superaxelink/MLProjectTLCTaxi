    """
        Remove rows with missing values in the pickup and dropoff datetime columns in critical columns. 
        This is important because these columns are essential for any analysis related to trip duration, 
        time of day, etc. If these values are missing, it can lead to incorrect calculations and insights.
    """

    """
        **Observation**
        In the NYC Taxi dataset, we found 945748 NaN values simultaneously in the columns 
        passeenger_count, congestion_surcharge, store_and_fwd_flag, RatecodeID, Airport_fee for 03-2026. 
        
        **Analysis**
        After analyzing the data, we found that all those rows have payment_type = 0. And as per the NYC Taxi dataset documentation, fields describe
            - passenger_count is the number of passengers in the vehicle
            - congestion_surcharge is the total amount collected in trip for NYS congestion surcharge.
            - store_and_fwd_flag This flag indicates whether the trip record was held in vehicle memory before
                sending to the vendor, aka “store and forward,” because the vehicle did not
                have a connection to the server.
                Y = store and forward trip
                N = not a store and forward trip    
            - RatecodeID is the final rate code in effect at the end of the trip.
                1 = Standard rate
                2 = JFK
                3 = Newark
                4 = Nassau or Westchester
                5 = Negotiated fare
                6 = Group ride
                99 = Null/unknown
            - Airport_fee is the fee for pick up only at LaGuardia and John F. Kennedy Airports.
            - payment_type is a numeric code signifying how the passenger paid for the trip, where 
                0 = Flex Fare trip
                1 = Credit card
                2 = Cash
                3 = No charge
                4 = Dispute
                5 = Unknown
                6 = Voided trip

        **Reference:**
        NYC TLC Data Dictionary, yellow_tripdata. 
        https://www.nyc.gov/assets/tlc/downloads/pdf/data_dictionary_trip_records_yellow.pdf

        
        From the above, description of the data and noting that all those rows have payment_type = 0, 
        this information may suggest that these rows come from the same type of service. And we can confirm it 
        by checking the unique values of the columns mentioned above.

        **Decision**
        So we choose to exclude those rows from the dataset, due to this analysis focus on metered taxi trips.

        
        **Impact**
        We will lose 945748 rows, which is 23.93% of the total rows.
    """

    """
        After dropping rows with payment_type = 0, we still may found rows with Nan values. For those values we cannot discard 
        them happily. But we can note if thats due to some data entry error, non reported or some other issue lead us to the same
        result: I dont know the payment_type so it keeps being unknown. 

        Due to this analysis we can choose to substitute the NaN values for 5 in our process to transform the data.
    """

    """
    Se implementó un motor de reglas genérico en lugar de una lista simple 
    de valores. Aunque hoy solo se usa para una regla (payment_type == 0), 
    se eligió por:
    - Extensibilidad futura (añadir reglas sin tocar lógica)
    - Reutilización en otros pipelines del proyecto
    - Patrón común en ETLs de producción
    """

    """
        Looking at yellow and green datasets we can notice that the yellow one has the
        definitions:
            - Y = store and forward trip
            - N = not a store and forward trip
        and the gree one lacks from them but if we explore both datasets we can see that both fields have 
        the same values. So this is just an omission from the data field description, not a true difference in data. 
    """


    """ 
        **Contexto:** Yellow tiene `airport_fee`. Green no.

            **Análisis:**
            - Imputar con 0 para Green → inventa datos. El modelo aprendería una 
            correlación falsa entre `airport_fee` y el tipo de taxi.
            - Desaechar `airport_fee` sin derivar nada → no inventa, no asume.

            **Decisión:** desechar `airport_fee`. No derivar `is_airport`.

            **Justificación:** no sabemos si Green opera en aeropuertos. Asumirlo 
            sería introducir información no verificada.
    """

    ## Decisiones del EDA

    ### Dataset
    - Rango: 2026-03-01 a 2026-03-31
    - Filtros: excluidas fechas fuera de rango (2008, 2009)

    ### Target
    - `trip_count`: conteo por zona/hora
    - 15.5% de ceros (después de filtrar zonas < 1000 viajes)

    ### Features candidatas
    - `hour`: patrón claro (pico 6 PM)
    - `day_of_week`: patrón claro (martes/jueves)
    - `is_weekend`: a verificar redundancia
    - `pulocationid`: distribución desigual

    ### Problemas detectados
    - 47% de ceros → filtrado a 15.5%
    - Fechas fuera de rango → filtradas

    ### Data leakage
    - `dropoff_datetime` → excluido (es parte del target si el target es duración)
    - `trip_distance` → excluido para tráfico (no aplica a nivel zona/hora)