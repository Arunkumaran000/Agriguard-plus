# AgriGuard+

### Smart Agriculture Intelligence and Predictive Monitoring System

**Technology that understands the land.**

AgriGuard+ is a smart agriculture system developed to help farmers understand their land, monitor crop health, and make better farming decisions.

The project combines embedded systems, wireless communication, artificial intelligence, and agricultural monitoring into a single platform. It is designed to operate through a local network without depending on continuous internet connectivity.

---

## 1. Inspiration Behind the Project

Agriculture is more than an occupation. For many families, it is their livelihood and the result of generations of hard work.

Farmers understand their land through years of experience and observation. However, changing weather conditions, declining soil fertility, plant diseases, and unpredictable water requirements make farming increasingly challenging.

A farmer may notice that a plant is unhealthy, but identifying the actual reason is not always easy. It could be insufficient water, nutrient deficiency, unsuitable soil conditions, or the early stages of a disease.

This made us think about a simple question:

**What if farmers could understand the condition of their land before visible damage occurs?**

AgriGuard+ was developed with this idea in mind. Rather than replacing traditional farming knowledge, we wanted to support farmers with meaningful information, affordable technology, and practical recommendations.

---

## 2. Problem Statement

Farmers face several challenges in their everyday agricultural activities:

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

AgriGuard+ consists of three major functional units.

| Unit | Purpose |
|---|---|
| Field Monitoring Unit | Collects soil and environmental information |
| Master Control Unit | Receives sensor data and displays agricultural parameters |
| Local AI Processing Unit | Analyses agricultural data and provides recommendations |

These units work together to convert raw sensor readings into meaningful information that farmers can understand and use.

---

## 4. Key Features

- Real-time soil moisture monitoring
- Soil temperature measurement
- Atmospheric temperature and humidity monitoring
- Light sensing
- GPS-based field location capability
- Manual NPK, pH and EC data entry
- AI-based crop recommendations
- Organic and chemical fertilizer recommendations
- Image-based plant disease detection
- Plant disease management guidance
- Environmental trend estimation
- Historical data monitoring
- Tamil and English language support
- Mobile-friendly dashboard
- Local database storage
- Internet-independent operation
- Provision for automated irrigation control

---

## 5. System Architecture

```mermaid
flowchart TD
    A[Field Monitoring Unit] --> B[Wireless Communication]
    B --> C[Master Control Unit]
    C --> D[TFT Display]
    C --> E[Local AI Server]
    F[Manual Soil Parameters] --> E
    G[Plant Leaf Images] --> E
    E --> H[SQLite Database]
    E --> I[Crop Recommendation]
    E --> J[Fertilizer Intelligence]
    E --> K[Plant Disease Detection]
    E --> L[Predictive Monitoring]
    I --> M[Farmer Dashboard]
    J --> M
    K --> M
    L --> M
    H --> M
    C -. Future Integration .-> N[Irrigation Control]
    M --> O[Mobile and Desktop Access]
```

The field monitoring unit collects agricultural parameters and transfers them wirelessly to the master unit.

The local AI server processes the available information, stores historical records, and generates recommendations through a web-based dashboard.

---

## 6. Hardware Architecture

### Field Monitoring Unit - Slave

The slave unit is designed as a portable sensing device that collects soil and environmental information directly from the agricultural field.

| Component | Function |
|---|---|
| ESP8266 NodeMCU | Sensor interfacing and wireless communication |
| Soil Moisture Sensor | Measures relative soil moisture |
| DS18B20 | Measures soil temperature |
| DHT11 | Measures atmospheric temperature and humidity |
| LDR | Detects surrounding light conditions |
| NEO-6M GPS | Provides field location capability |

### Field Monitoring Prototype

![Field Monitoring Prototype](slave_node.jpg)

The prototype demonstrates the integration of multiple agricultural sensors into a portable monitoring unit.

A compact and weather-resistant enclosure is planned for future outdoor deployment.

### Master Control Unit

The master unit receives information from the field monitoring unit and acts as the central monitoring station.

| Component | Function |
|---|---|
| ESP8266 NodeMCU | Central monitoring and communication |
| ST7735 TFT Display | Displays agricultural parameters |
| Relay Module | Intended for irrigation pump switching |
| DC Water Pump | Used for irrigation integration experiments |

The master unit is intended to be installed near the irrigation control station or motor room.

---

## 7. Artificial Intelligence and Data Analysis

### Crop Recommendation

The crop recommendation module uses machine learning to identify suitable crops based on soil nutrients and environmental conditions.

| Parameter | Details |
|---|---|
| Algorithm | Random Forest |
| Dataset Size | 2,200 records |
| Supported Crops | 22 |
| Recorded Test Accuracy | 99.32% |

The model considers nitrogen, phosphorus, potassium, temperature, humidity, pH, and rainfall.

The recorded accuracy represents performance on the selected test dataset. Further validation is required under actual agricultural conditions.

### Fertilizer Intelligence

The fertilizer recommendation module analyses manually entered soil nutrient values to identify possible nutrient deficiencies.

The system provides:

- Nitrogen, phosphorus and potassium assessment.
- Organic fertilizer recommendations.
- Chemical fertilizer alternatives.
- Soil nutrient improvement guidance.
- Crop-related nutrient information.

NPK, pH and EC values are entered manually using available soil test results rather than being directly measured by the current field sensors.

### Plant Disease Detection

The plant health module analyses uploaded leaf images to identify possible plant diseases.

| Parameter | Details |
|---|---|
| Dataset Size | 20,638 images |
| Classification Categories | 15 |
| Plant Categories | Tomato, Potato and Pepper |

The module displays the predicted disease category, confidence score, and available disease management guidance.

![Plant Disease Detection](leaf_disease_detection.png)

The results are intended to support early disease screening and should not replace professional agricultural diagnosis.

### Predictive Monitoring

The predictive monitoring module uses available historical and current readings to estimate environmental trends.

The dashboard presents short-term trend estimates for upcoming hours.

The current forecasting demonstration requires further validation using real agricultural time-series data.

---

## 8. Irrigation Management

AgriGuard+ includes a proposed condition-based irrigation control mechanism using soil moisture and soil temperature.

The intended system uses a relay to control a water pump based on selected environmental conditions.

This approach aims to reduce unnecessary irrigation and improve water management.

Automatic irrigation integration and reliable field operation require further hardware testing.

---

## 9. Web Dashboard

The web dashboard provides a common interface for accessing agricultural information, entering soil parameters, viewing recommendations, and monitoring plant health.

### Main Dashboard

![AgriGuard Dashboard](dashboard.png)

### Soil Analysis

![Soil Analysis](soil_analysis.png)

### Crop and Fertilizer Recommendations

![Crop and Fertilizer Recommendations](fertilizer_and_crop_recommendation.png)

### Plant Disease Management

![Disease Management](disease_management.png)

### Predictive Monitoring

![Predictive Monitoring Demonstration](simulated_forecast.png)

### Historical Records

![Historical Records](historical_records.png)

### Mobile Dashboard

![Mobile Dashboard](mobile_home_screen.png)

The dashboard can be accessed through a smartphone connected to the same local network as the AI server.

Tamil and English language support makes the interface more accessible to local users.

---

## 10. Offline Operation

One of the main objectives of AgriGuard+ is to reduce dependence on internet connectivity.

The system uses a local wireless network to connect the embedded hardware, AI server, and user dashboard.

Once the required software and trained models are installed, the following functions can operate without an active internet connection:

- Sensor data monitoring
- Local data storage
- Crop recommendation
- Fertilizer analysis
- Plant disease classification
- Dashboard access
- Historical data analysis

The laptop or local AI server must remain powered and connected to the local network.

---

## 11. Technology Stack

| Category | Technology |
|---|---|
| Microcontroller | ESP8266 NodeMCU |
| Embedded Programming | C/C++ |
| Development Environment | Arduino IDE |
| Wireless Communication | Wi-Fi and TCP/IP |
| Backend | Python and Flask |
| Machine Learning | Random Forest |
| Computer Vision | Leaf Image Classification |
| Database | SQLite |
| Frontend | HTML, CSS and JavaScript |
| Hardware Display | ST7735 TFT |
| User Interface | Desktop and Mobile Browser |

---

## 12. Installation and Setup

### Requirements

- Python 3.11
- Git
- Arduino IDE
- ESP8266 board support
- Required sensor libraries
- Laptop or PC
- Local Wi-Fi network

### Step 1 - Clone the Repository

```cmd
git clone https://github.com/Arunkumaran000/Agriguard-plus.git
cd Agriguard-plus
```

### Step 2 - Create a Virtual Environment

```cmd
python -m venv venv
```

### Step 3 - Activate the Virtual Environment

For Windows Command Prompt:

```cmd
venv\Scripts\activate
```

### Step 4 - Install Dependencies

```cmd
python -m pip install -r requirements.txt
```

### Step 5 - Start the AI Server

```cmd
python app.py
```

### Step 6 - Access the Dashboard

Open the following address in a web browser:

http://127.0.0.1:5000

For mobile access, connect the smartphone and laptop to the same local network and open the laptop's local IP address with port 5000.

### Hardware Setup

1. Open the master and slave firmware using Arduino IDE.
2. Install the required ESP8266 board support and sensor libraries.
3. Configure the local Wi-Fi credentials and server address.
4. Connect the sensors according to the firmware pin configuration.
5. Upload the corresponding firmware to each ESP8266.
6. Start the local AI server.
7. Establish communication between the hardware and server.

A fresh installation should be verified before deployment.

---

## 13. Training Datasets

| Dataset | Size | Purpose |
|---|---|---|
| Crop Recommendation Dataset | 2,200 records | Crop recommendation |
| Plant Leaf Disease Dataset | 20,638 images | Plant disease classification |

The original training datasets are not included in this repository because of their large file sizes.

The trained models and training scripts are provided to support project execution and further development.

[Dataset Documentation](datasets/README.md)

Original dataset download sources will be added after verification.

---

## 14. Project Documentation

The detailed project report explains the problem statement, system architecture, hardware design, software implementation, artificial intelligence modules, prototype results, limitations, and future development plans.

[View Detailed AgriGuard+ Project Report](docs/AgriGuard_Updated_Report.pdf)

---

## 15. Future Enhancements

AgriGuard+ is designed as a modular platform that can be improved according to different agricultural requirements.

### Long-Range Wireless Communication

Integration of LoRa technology to enable communication between field monitoring units and the master station over larger agricultural areas.

### Drone-Based Monitoring

Development of drone-mounted monitoring units for collecting agricultural information across medium and large farms.

### Autonomous Agricultural Rover

Development of a rugged mobile rover capable of collecting soil and environmental information from different locations within a field.

### Smart Farm Security

Integration of CCTV monitoring and authorized access recognition to improve agricultural field security.

### Automated Irrigation

Development of reliable automatic irrigation control with manual override and safety mechanisms.

### Additional Improvements

- Weather-resistant sensor enclosures.
- Solar-powered field monitoring units.
- Multi-node agricultural monitoring.
- Dedicated mobile application.
- Improved crop-specific prediction models.
- Real-world agricultural field validation.

These features represent proposed future developments and are separate from the current working prototype.

---

## 16. Expected Impact

Through AgriGuard+, we aim to make agricultural monitoring more accessible and practical.

The system is intended to help farmers:

- Understand soil and environmental conditions.
- Make informed crop selection decisions.
- Identify possible nutrient deficiencies.
- Recognize potential plant diseases earlier.
- Improve irrigation planning.
- Reduce dependence on continuous internet connectivity.
- Access agricultural information through a simple interface.

Actual improvements in crop yield, water consumption, and farming costs require further field trials.

---

## 17. Project Status

AgriGuard+ is currently a working engineering prototype developed for agricultural monitoring and AI-assisted decision support.

The project demonstrates the integration of embedded hardware, wireless communication, local AI processing, database management, and agricultural analysis through a common platform.

Further sensor calibration, hardware improvements, irrigation integration, and real-world field testing are planned before commercial deployment.

---

## 18. Team

Developed by engineering students with an interest in embedded systems, artificial intelligence, IoT, and practical agricultural technology.

**Department of Electronics and Communication Engineering**

Coimbatore Institute of Technology

Coimbatore, Tamil Nadu, India

---

## Our Vision

We believe that technology becomes meaningful when it solves real problems.

Through AgriGuard+, we aim to bring affordable hardware, artificial intelligence, and agricultural knowledge together to support farmers in making better decisions.

For a farmer, a crop represents months of hard work, investment, and hope.

AgriGuard+ is our small engineering contribution towards protecting that hope.

**AgriGuard+ — Grow smarter. Harvest better.**
