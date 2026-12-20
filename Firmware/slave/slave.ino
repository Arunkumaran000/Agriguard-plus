#include <ESP8266WiFi.h>
#include <ArduinoJson.h>
#include <DHT.h>
#include <OneWire.h>
#include <DallasTemperature.h>
#include <TinyGPS++.h>
#include <SoftwareSerial.h>

const char* ssid = "AGRI_MASTER";
const char* password = "CHANGE_ME_123";
IPAddress masterIP(192, 168, 4, 1);
WiFiClient client;
DHT dht(D2, DHT11);
OneWire wire(D1);
DallasTemperature soil(&wire);
SoftwareSerial gpsSerial(D6, D5);
TinyGPSPlus gps;
unsigned long lastSend = 0, lastConnect = 0;
unsigned long sequence = 0;
const int dryValue = 1023, wetValue = 300;

void setup() {
  Serial.begin(115200);
  pinMode(D7, INPUT);
  dht.begin();
  soil.begin();
  soil.setResolution(10);
  soil.setWaitForConversion(false);
  soil.requestTemperatures();
  gpsSerial.begin(9600);
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);
  WiFi.setAutoReconnect(true);
}

void loop() {
  while (gpsSerial.available()) gps.encode(gpsSerial.read());
  unsigned long now = millis();
  if (now - lastConnect >= 5000) {
    lastConnect = now;
    if (WiFi.status() != WL_CONNECTED) WiFi.reconnect();
    else if (!client.connected()) {
      client.stop();
      client.connect(masterIP, 5000);
    }
  }
  if (now - lastSend < 2000) return;
  lastSend = now;
  long sum = 0;
  for (int i = 0; i < 10; i++) { sum += analogRead(A0); delay(2); }
  int raw = sum / 10;
  float moisture = constrain(map(raw, dryValue, wetValue, 0, 100), 0, 100);
  float air = dht.readTemperature();
  float humidity = dht.readHumidity();
  float temperature = soil.getTempCByIndex(0);
  soil.requestTemperatures();
  bool fix = gps.location.isValid() && gps.location.age() < 10000;
  StaticJsonDocument<512> data;
  data["seq"] = ++sequence;
  data["raw"] = raw;
  data["moisture"] = moisture;
  data["calibrated"] = false;
  if (!isnan(air)) data["air"] = air;
  if (!isnan(humidity)) data["humidity"] = humidity;
  if (temperature != DEVICE_DISCONNECTED_C) data["soilTemp"] = temperature;
  data["bright"] = digitalRead(D7) == LOW;
  data["fix"] = fix;
  if (fix) { data["lat"] = gps.location.lat(); data["lon"] = gps.location.lng(); }
  data["sat"] = gps.satellites.isValid() ? (int)gps.satellites.value() : -1;
  data["rssi"] = WiFi.RSSI();
  serializeJson(data, Serial);
  Serial.println();
  if (client.connected()) { serializeJson(data, client); client.println(); }
}
