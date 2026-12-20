
import json

from database.db_manager import (

    initialize_database,

    save_sensor_data,

    get_latest_reading,

    get_sensor_history,

    get_database_stats

)

print("=" * 60)
print("AGRISENSE AI - DATABASE TEST")
print("=" * 60)

# Initialize SQLite database

initialize_database()

# Demonstration sensor readings

data = {

    "temperature": 28,

    "humidity": 65,

    "moisture": 45,

    "soil_temperature": 26,

    "N": 20,

    "P": 15,

    "K": 40,

    "ph": 6.5,

    "ec": 0.8,

    "rainfall": 120,

    "crop": "Tomato",

    "soil_type": "Loamy"

}

# Use a separate field ID for test data

FIELD_ID = "DEMO_FIELD"

record_id = save_sensor_data(
    data,
    field_id=FIELD_ID
)

print("\nSensor data saved successfully")

print("Record ID:", record_id)

# Latest reading

latest = get_latest_reading(
    field_id=FIELD_ID
)

print("\nLATEST SENSOR READING:")

print(json.dumps(latest, indent=4))

# Historical readings

history = get_sensor_history(
    limit=10,
    field_id=FIELD_ID
)

print("\nHISTORICAL RECORDS:", len(history))

# Database statistics

stats = get_database_stats()

print("\nDATABASE STATISTICS:")

print(json.dumps(stats, indent=4))

print("\nDATABASE TEST COMPLETED")

print("=" * 60)
