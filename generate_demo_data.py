
from datetime import datetime, timedelta

from database.db_manager import (
    initialize_database,
    get_connection
)

initialize_database()

FIELD_ID = "FORECAST_DEMO"

conn = get_connection()

now = datetime.now()

try:

    # Remove previous simulation records only

    conn.execute(

        "DELETE FROM sensor_readings WHERE field_id = ?",

        (FIELD_ID,)

    )

    print("\nGenerating simulated historical data...\n")

    for i in range(12):

        timestamp = now - timedelta(
            hours=11 - i
        )

        temperature = 25 + i * 0.5

        humidity = 80 - i * 1.2

        moisture = 78 - i * 3

        soil_temperature = 23 + i * 0.3

        conn.execute("""

            INSERT INTO sensor_readings (

                timestamp,
                field_id,
                temperature,
                humidity,
                moisture,
                soil_temperature,
                nitrogen,
                phosphorus,
                potassium,
                ph,
                ec,
                rainfall,
                crop,
                soil_type

            )

            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)

        """, (

            timestamp.isoformat(),

            FIELD_ID,

            temperature,

            humidity,

            moisture,

            soil_temperature,

            20,

            15,

            40,

            6.5,

            0.8,

            120,

            "Tomato",

            "Loamy"

        ))

        print(

            timestamp.strftime("%H:%M"),

            "| Temperature:", round(temperature, 2),

            "| Moisture:", round(moisture, 2),

            "| Humidity:", round(humidity, 2)

        )

    conn.commit()

    print("\n12 simulated records saved successfully")

    print("Field ID:", FIELD_ID)

finally:

    conn.close()
