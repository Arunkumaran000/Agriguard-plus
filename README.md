
# AgriGuard+

### Smart Agriculture Intelligence and Predictive Monitoring System

AgriGuard+ is an intelligent farming solution developed to help farmers understand their land, monitor crop health, and make better agricultural decisions using embedded systems, wireless communication, and artificial intelligence.

The system is designed to operate locally without depending on an active internet connection, making it suitable for agricultural areas with limited network connectivity.

---

## 1. Inspiration Behind the Project

Agriculture has always depended on the experience, observation, and knowledge of farmers. However, changing weather conditions, declining soil fertility, crop diseases, and unpredictable water requirements make farming increasingly challenging.

A farmer may notice that a plant is unhealthy, but identifying the actual reason is not always easy. It could be insufficient water, nutrient deficiency, unsuitable soil conditions, or the early stages of a disease.

This led us to explore a simple question:

**What if farmers could understand the condition of their land before visible damage occurs?**

AgriGuard+ was developed with this idea in mind. Rather than replacing traditional farming knowledge, the project aims to support farmers with meaningful data, timely recommendations, and accessible technology.

---

## 2. Problem Statement

Farmers face several practical challenges in everyday agricultural activities:

- Limited access to real-time soil and environmental information.
- Difficulty in identifying nutrient deficiencies.
- Improper fertilizer selection and usage.
- Delayed identification of plant diseases.
- Inefficient irrigation and water management.
- Limited internet connectivity in rural areas.
- Lack of affordable and integrated agricultural monitoring solutions.

AgriGuard+ brings these requirements together into a single monitoring and decision-support platform.

---

## 3. Proposed Solution

AgriGuard+ combines three major functional units:

| Unit | Purpose |
|---|---|
| Field Monitoring Unit | Collects soil and environmental data |
| Master Control Unit | Receives sensor data, displays information, and manages irrigation |
| Local AI Processing Unit | Analyses agricultural data and generates predictions and recommendations |

These units work together to convert raw sensor readings into useful information that farmers can understand and act upon.

---

## 4. Key Features

- Real-time soil moisture monitoring
- Soil temperature measurement
- Atmospheric temperature and humidity monitoring
- Light intensity monitoring
- GPS-based field location identification
- Manual NPK, pH, and EC data entry
- AI-based crop recommendations
- Fertilizer recommendations
- Image-based plant disease detection
- Environmental trend prediction
- Automated irrigation control
- Tamil and English language support
- Local data storage and historical analysis
- Internet-independent operation through a local network

---

## 5. System Architecture

```mermaid
flowchart TD
    A[Field Monitoring Unit] --> B[Wireless Communication]
    B --> C[Master Control Unit]
    C --> D[TFT Display]
    C --> E[Irrigation Control]
    C --> F[Local AI Server]
    G[Manual Soil Parameters] --> F
    H[Plant Leaf Images] --> F
    F --> I[Crop Recommendation]
    F --> J[Fertilizer Intelligence]
    F --> K[Plant Disease Detection]
    F --> L[Predictive Analysis]
    I --> M[Farmer Dashboard]
    J --> M
    K --> M
    L --> M
```

---

## 6. Hardware Architecture

### Field Monitoring Unit - Slave

The field monitoring unit collects agricultural and environmental parameters directly from the field.

| Component | Function |
|---|---|
| ESP8266 NodeMCU | Sensor data acquisition and communication |
| Soil Moisture Sensor | Measures soil moisture conditions |
| DS18B20 | Measures soil temperature |
| DHT11 | Measures atmospheric temperature and humidity |
| LDR | Monitors surrounding light intensity |
| NEO-6M GPS | Provides geographical location information |

### Master Control Unit

The master unit receives field data and acts as the central monitoring and control station.

| Component | Function |
|---|---|
| ESP8266 NodeMCU | Central monitoring and communication |
| ST7735 TFT Display | Displays agricultural parameters |
| Relay Module | Controls the irrigation pump |
| DC Water Pump | Demonstrates automated irrigation |

The master unit is intended to be installed near the irrigation control or motor room.

---

## 7. Artificial Intelligence and Data Analysis

### Crop Recommendation

A machine learning model analyses soil nutrients and environmental conditions to recommend suitable crops.

- Algorithm: Random Forest
- Dataset size: 2,200 records
- Supported crops: 22
- Recorded test accuracy: 99.32%

### Plant Disease Detection

The plant health module analyses uploaded leaf images and identifies possible diseases using an image classification model.

- Dataset size: 20,638 images
- Supported classification categories: 15
- Includes tomato, potato, and pepper leaf categories

The results are intended to support early identification of possible plant health problems.

### Fertilizer Intelligence

The system analyses manually entered soil nutrient values to identify potential nutrient deficiencies and provide suitable fertilizer recommendations.

Both organic and chemical fertilizer options are presented where applicable.

### Predictive Monitoring

Historical and current sensor readings are analysed to identify environmental trends and estimate possible changes in upcoming hours.

---

## 8. Automated Irrigation

The irrigation module uses soil moisture and soil temperature conditions to control a water pump through a relay.

The prototype demonstrates condition-based irrigation rather than operating the pump continuously or relying entirely on manual intervention.

This approach aims to improve water management and reduce unnecessary irrigation.

---

## 9. Offline Operation

One of the primary design objectives of AgriGuard+ is to reduce dependence on internet connectivity.

The system uses a local wireless network to connect the embedded hardware and AI processing server.

Sensor monitoring, local data storage, AI inference, and dashboard access can operate without an active internet connection once the required software and models are installed.

---

## 10. Technology Stack

| Category | Technology |
|---|---|
| Microcontroller | ESP8266 NodeMCU |
| Embedded Development | Arduino IDE, Embedded C/C++ |
| Wireless Communication | Wi-Fi, TCP/IP |
| Backend | Python, Flask |
| Machine Learning | Random Forest |
| Computer Vision | Leaf Image Classification |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Display | ST7735 TFT |

---

## 11. Prototype and Dashboard

This section will contain photographs of the developed hardware prototype, sensor integration, master control unit, AI dashboard, and testing results.

---

## 12. Future Enhancements

AgriGuard+ is designed with opportunities for further development.

- Long-range LoRa-based field communication.
- Rugged and weather-resistant sensor enclosures.
- Drone-assisted agricultural monitoring.
- Autonomous soil sampling rover.
- Multi-node monitoring for larger agricultural fields.
- Mobile application and progressive web application.
- AI-based farm security and CCTV monitoring.
- Solar-powered field monitoring units.
- Field validation and crop-specific irrigation optimisation.

These features represent proposed future developments and are separate from the current prototype.

---

## 13. Expected Impact

AgriGuard+ aims to make agricultural monitoring more accessible and practical by helping farmers:

- Understand soil and environmental conditions.
- Make informed crop selection decisions.
- Identify possible nutrient deficiencies.
- Detect potential plant diseases earlier.
- Improve irrigation management.
- Reduce dependence on continuous internet connectivity.

---

## 14. Project Status

Working prototype under development and validation.

The project demonstrates the integration of embedded hardware, wireless communication, local AI processing, agricultural monitoring, and decision-support technologies.

Further field testing is required before commercial agricultural deployment.

---

## 15. Team

Developed by students with an interest in embedded systems, artificial intelligence, IoT, and practical agricultural technology.

Coimbatore Institute of Technology
Coimbatore, Tamil Nadu, India

---

### Our Vision

To make intelligent agricultural technology accessible to farmers by combining affordable hardware, meaningful data, and practical artificial intelligence.

**AgriGuard+ — Technology that understands the land.**

## Installation and Setup

### Requirements

- Python 3.11
- ESP8266 NodeMCU
- Arduino IDE
- Laptop or PC
- Local Wi-Fi network

### Running the AI Server

Clone the repository:

```bash
git clone https://github.com/Arunkumaran000/Agriguard-plus.git
cd Agriguard-plus
```

Create a Python virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Start the application:

```bash
python app.py
```

Open the dashboard:

http://127.0.0.1:5000

For mobile access, connect the phone and laptop
to the same local network and use the laptop's
local IP address with port 5000.

## Hardware Prototype

![Field Monitoring Unit](images/slave_node.jpg)

## Web Dashboard

![Dashboard](images/dashboard.png)

## Plant Disease Detection

![Plant Health AI](images/leaf_disease_detection.png)

## Project Documentation

[View Detailed Project Report](docs/AgriGuard_Updated_Report.pdf)

## Datasets

The original training datasets are excluded due
to their large file sizes. Trained models and
training scripts are included in the repository.

## Future Enhancements

- Long-range LoRa communication
- Automated irrigation control
- Weatherproof field monitoring unit
- Drone and rover-based agricultural monitoring
- Smart farm surveillance

## Project Status

Working prototype developed for agricultural
monitoring and AI-assisted decision support.
Further field validation and hardware
improvements are planned.
