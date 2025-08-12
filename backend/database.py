import psycopg2
import pandas as pd
from datetime import datetime

# Fungsi: Load data berdasarkan sensor_id
def load_sensor_data(sensor_id=[2, 3], limit=100):
    import psycopg2
    import pandas as pd

    conn = psycopg2.connect(
        host="localhost",
        port=6543,
        database="sf_main_db",
        user="sf_backend",
        password="agrilink_be"
    )

    # Buat placeholder sebanyak jumlah sensor_id
    placeholders = ', '.join(['%s'] * len(sensor_id))

    query = f""" 
        SELECT 
            (payload->>'soilTemperature')::float AS soil_temperature,
            (payload->>'soilHumidity')::float AS soil_humidity,
            (payload->>'soilConductivity')::float AS soil_conductivity,
            sensor_id,
            created_at
        FROM 
            public.sensor_readings
        WHERE 
            sensor_id IN ({placeholders})
        ORDER BY 
            created_at DESC
        LIMIT %s;
    """

    params = sensor_id + [limit]  # Gabungkan list sensor_ids dengan limit
    df = pd.read_sql(query, conn, params=params)
    conn.close()

    df['created_at'] = pd.to_datetime(df['created_at'], errors='coerce')
    df['watering_label'] = df['soil_conductivity'].apply(lambda x: 1 if x < 400 else 0)
    return df

# Fungsi: Load data berdasarkan nama tanaman (plant_name / bed.public_name)
def load_sensor_data_by_plant(plant_name, limit=100):
    conn = psycopg2.connect( 
        host="localhost",
        port=6543,
        database="sf_main_db",
        user="sf_backend",
        password="agrilink_be"
    )

    query = """
        SELECT 
            (payload->>'soilTemperature')::float AS temperature,
            (payload->>'soilHumidity')::float AS humidity,
            (payload->>'soilConductivity')::float AS conductivity,
            sensor_readings.created_at
        FROM sensor_readings
        JOIN sensors ON sensors.id = sensor_readings.sensor_id
        JOIN bed_locations ON bed_locations.id = sensors.bed_location_id
        WHERE bed_locations.public_name = %(plant_name)s
        ORDER BY sensor_readings.created_at DESC
        LIMIT %(limit)s;
    """

    df = pd.read_sql(query, conn, params={"plant_name": plant_name, "limit": limit})
    conn.close()

    df['created_at'] = pd.to_datetime(df['created_at'], errors='coerce')
    return df
