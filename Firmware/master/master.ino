#include <ESP8266WiFi.h>
#include <ESP8266WebServer.h>
#include <ArduinoJson.h>
#include <LittleFS.h>
#include <SPI.h>
#include <Adafruit_GFX.h>
#include <Adafruit_ST7735.h>

const char* ssid = "AGRI_MASTER";
const char* password = "CHANGE_ME_123";
ESP8266WebServer web(80);
WiFiServer tcp(5000);
WiFiClient field;
Adafruit_ST7735 tft(D4, D2, D1);
StaticJsonDocument<512> current, previous, settings;
String frame;
bool overflow = false, fsReady = false;
unsigned long lastSeen = 0, lastDisplay = 0, lastHistory = 0;
float history[60];
int count = 0;

const char page[] PROGMEM = R"HTML(
<!doctype html><html><head><meta name="viewport" content="width=device-width,initial-scale=1"><meta charset="utf-8"><title>AgriGuard+</title><style>
body{font:16px system-ui;background:#eef2e9;color:#25432e;margin:0}main{max-width:1000px;margin:auto;padding:24px}h1{font-size:36px}section{background:white;border-radius:12px;padding:20px;margin:16px 0} .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px}.tile{background:#edf4e9;padding:16px;border-radius:8px}b{display:block;font-size:24px}input,select,button{padding:10px;border:1px solid #bccabb;border-radius:6px;max-width:100%;box-sizing:border-box}button{background:#315b40;color:white}label{display:grid;gap:5px}canvas{width:100%;height:150px}
</style></head><body><main><h1>AgriGuard+</h1><p id="status"></p><button onclick="lang=lang==='en'?'ta':'en';labels()">English / தமிழ்</button><section><h2 id="fieldTitle">Field readings</h2><div class="grid" id="tiles"></div><p id="gps"></p></section><section><h2 id="trendTitle">Soil moisture trend</h2><canvas id="chart" width="600" height="150"></canvas><p id="forecast"></p></section><section><h2 id="soilTitle">Soil report</h2><form id="form"><div class="grid"><label>N<input name="n" type="number" min="0" step="any"></label><label>P<input name="p" type="number" min="0" step="any"></label><label>K<input name="k" type="number" min="0" step="any"></label><label>pH<input name="ph" type="number" min="0" max="14" step="any"></label><label>EC<input name="ec" type="number" min="0" step="any"></label><label>Crop<select name="crop"><option>Tomato</option><option>Rice</option><option>Maize</option><option>Potato</option><option>Other</option></select></label><label>Soil<select name="soiltype"><option>Loamy</option><option>Clay</option><option>Sandy</option><option>Other</option></select></label></div><p><button>Save soil report</button></p></form><p id="saved"></p></section><section><h2>Fertilizer guidance</h2><p id="advice">Use a soil test and crop-specific nutrient targets before selecting fertilizer.</p></section><section><h2>Plant health</h2><p>Leaf image analysis requires the local AI server.</p></section></main><script>
let lang='en',latest={};const $=id=>document.getElementById(id);const names=[['moisture','Soil moisture','மண் ஈரப்பதம்','%'],['air','Air temperature','காற்று வெப்பநிலை','°C'],['humidity','Humidity','காற்று ஈரப்பதம்','%'],['soilTemp','Soil temperature','மண் வெப்பநிலை','°C']];function labels(){ $('fieldTitle').textContent=lang==='en'?'Field readings':'வயல் அளவீடுகள்';$('trendTitle').textContent=lang==='en'?'Soil moisture trend':'மண் ஈரப்பத மாற்றம்';$('soilTitle').textContent=lang==='en'?'Soil report':'மண் அறிக்கை';render();}function render(){let d=latest.current||{},p=latest.previous||{};$('status').textContent=latest.online?'Field unit connected':'Waiting for field unit';$('tiles').innerHTML=names.map(([k,en,ta,u])=>`<div class="tile">${lang==='en'?en:ta}<b>${d[k]==null?'--':Number(d[k]).toFixed(1)+u}</b>${d[k]!=null&&p[k]!=null?'Change: '+(d[k]-p[k]).toFixed(1):''}</div>`).join('')+`<div class="tile">Light<b>${d.bright==null?'--':d.bright?'Bright':'Dark'}</b></div>`;$('gps').textContent=d.fix?'GPS: '+d.lat+', '+d.lon:'GPS fix unavailable';let h=latest.history||[],c=$('chart').getContext('2d');c.clearRect(0,0,600,150);c.strokeStyle='#315b40';c.lineWidth=3;c.beginPath();h.forEach((v,i)=>{let x=i*600/Math.max(1,h.length-1),y=145-v*1.4;i?c.lineTo(x,y):c.moveTo(x,y)});c.stroke();$('forecast').textContent=h.length<3?'Collecting history':h[h.length-1]>h[0]?'Moisture increasing':h[h.length-1]<h[0]?'Moisture decreasing':'Moisture stable';}async function refresh(){try{latest=await(await fetch('/api/data')).json();render()}catch(e){$('status').textContent='Connection unavailable'}}async function load(){let s=await(await fetch('/api/settings')).json();for(let k in s)if($('form').elements[k])$('form').elements[k].value=s[k]}$('form').onsubmit=async e=>{e.preventDefault();let r=await fetch('/api/settings',{method:'POST',body:new URLSearchParams(new FormData(e.target))});$('saved').textContent=r.ok?'Soil report saved':'Save failed'};load();refresh();setInterval(refresh,2000);
</script></body></html>
)HTML";

void sendJson(JsonDocument& doc) {
  String body;
  serializeJson(doc, body);
  web.send(200, "application/json", body);
}

void receiveField() {
  if (!field.connected()) {
    field.stop();
    field = tcp.available();
    frame = "";
    overflow = false;
  }
  while (field.available()) {
    char c = field.read();
    if (c == '\n') {
      StaticJsonDocument<512> incoming;
      if (!overflow && !deserializeJson(incoming, frame) && incoming.containsKey("moisture")) {
        previous = current;
        current = incoming;
        lastSeen = millis();
      }
      frame = "";
      overflow = false;
    } else if (c != '\r' && !overflow) {
      if (frame.length() < 511) frame += c;
      else overflow = true;
    }
  }
}

void displayReadings() {
  tft.fillScreen(ST77XX_BLACK);
  tft.setCursor(5, 5);
  tft.setTextColor(ST77XX_GREEN);
  tft.setTextSize(2);
  tft.println("AgriGuard+");
  tft.setTextSize(1);
  tft.setTextColor(ST77XX_WHITE);
  tft.println(lastSeen && millis()-lastSeen < 20000 ? "Field connected" : "Waiting for field");
  const char* keys[] = {"moisture", "air", "humidity", "soilTemp"};
  const char* labels[] = {"Moisture: ", "Air temp: ", "Humidity: ", "Soil temp: "};
  for (int i=0; i<4; i++) {
    tft.print(labels[i]);
    if (current[keys[i]].isNull()) tft.println("--");
    else tft.println(current[keys[i]].as<float>(), 1);
  }
  tft.print("Crop: "); tft.println(settings["crop"] | "Not set");
  tft.println(WiFi.softAPIP());
}

void setup() {
  Serial.begin(115200);
  WiFi.mode(WIFI_AP);
  WiFi.softAPConfig(IPAddress(192,168,4,1), IPAddress(192,168,4,1), IPAddress(255,255,255,0));
  WiFi.softAP(ssid, password);
  tcp.begin();
  tft.initR(INITR_BLACKTAB);
  tft.setRotation(1);
  fsReady = LittleFS.begin();
  if (fsReady && LittleFS.exists("/soil.json")) {
    File f = LittleFS.open("/soil.json", "r");
    if (f) { deserializeJson(settings, f); f.close(); }
  }
  web.on("/", [](){ web.send_P(200, "text/html; charset=utf-8", page); });
  web.on("/api/data", [](){
    DynamicJsonDocument doc(3072);
    doc["current"] = current.as<JsonObject>();
    doc["previous"] = previous.as<JsonObject>();
    doc["online"] = lastSeen && millis()-lastSeen < 20000;
    JsonArray values = doc.createNestedArray("history");
    for(int i=0;i<count;i++) values.add(history[i]);
    sendJson(doc);
  });
  web.on("/api/settings", HTTP_GET, [](){ sendJson(settings); });
  web.on("/api/settings", HTTP_POST, [](){
    const char* keys[] = {"n","p","k","ph","ec","crop","soiltype"};
    for (auto key : keys) if(web.hasArg(key)) settings[key] = web.arg(key);
    if (!fsReady) { web.send(503,"text/plain","Storage unavailable"); return; }
    File f = LittleFS.open("/soil.json","w");
    if (!f) { web.send(500,"text/plain","Save failed"); return; }
    size_t written = serializeJson(settings,f); f.close();
    web.send(written ? 200 : 500,"text/plain",written ? "Saved" : "Save failed");
  });
  web.begin();
  displayReadings();
}

void loop() {
  receiveField();
  web.handleClient();
  unsigned long now = millis();
  if(now-lastDisplay >= 3000) { lastDisplay=now; displayReadings(); }
  if(now-lastHistory >= 30000 && lastSeen && now-lastSeen < 20000 && !current["moisture"].isNull()) {
    lastHistory=now;
    if(count==60) { for(int i=1;i<60;i++) history[i-1]=history[i]; count=59; }
    history[count++]=current["moisture"].as<float>();
  }
  yield();
}
