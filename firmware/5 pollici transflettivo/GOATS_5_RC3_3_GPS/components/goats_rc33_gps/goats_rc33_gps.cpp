#include "goats_rc33_gps.h"
#include "esphome/core/log.h"
namespace goats_b {
// Diagnostic observer replaces the racing callback; byte ingestion and parsing
// remain the exact RC3.3 source. This callback never writes to the receiver.
void on_pvt(const uint8_t *p, uint16_t len) {
  if (len < 92) return;
  auto &g = goats_rc33_observer::gps;
  const uint32_t now = esphome::millis();
  const uint32_t tow = uint32_t(goats_diag::le32s(p));
  if (g.have) {
    const uint32_t gap = now - g.last_ms;
    if (gap > g.gap_max) g.gap_max = gap;
    if (tow == g.itow) g.duplicates++;
  }
  g.have=true; g.last_ms=now; g.itow=tow; g.count++;
  g.fix_type=p[20]; g.fix_ok=(p[21]&1)!=0; g.used=p[23];
  g.lon=goats_diag::le32s(p+24)*1e-7; g.lat=goats_diag::le32s(p+28)*1e-7;
  g.speed=goats_diag::le32s(p+60)*0.0036f;
  const uint32_t accuracy=uint32_t(goats_diag::le32s(p+40));
  g.hacc=accuracy/1000.0f;
  // Identical acceptance expression to the RC3.3 racing callback.
  g.valid=g.fix_type>=3 && g.fix_ok && g.used>=4 && std::abs(g.lat)<=90 && std::abs(g.lon)<=180;
}
}
namespace esphome::goats_rc33_gps {
void Rc33Gps::dump_config() {
  ESP_LOGCONFIG("rc33_gps", "GOATS 5 RC3.3 GPS, original passive RLCD parser, RX17 230400 8N1");
}
bool Rc33Gps::fresh() const {
  const auto &g=goats_rc33_observer::gps;
  return g.have && uint32_t(esphome::millis()-g.last_ms)<3000;
}
std::string Rc33Gps::status_text() const {
  const auto &s=goats_diag::data(); const auto &g=goats_rc33_observer::gps;
  if (!s.bytes) return "NESSUN BYTE GPS - RX17 / 230400";
  if (uint32_t(esphome::millis()-s.last_byte)>=3000) return "FLUSSO UART INTERROTTO";
  if (!s.good) return "BYTE RICEVUTI - NESSUN UBX VALIDO";
  if (!fresh()) return "UBX RICEVUTO - NAV-PVT ASSENTE O SCADUTO";
  char b[100]; snprintf(b,sizeof(b),"%s | FIX TYPE %u | gnssFixOK %u",
    g.valid?"FIX VALIDO RC3.3":"ATTESA FIX RC3.3",g.fix_type,unsigned(g.fix_ok)); return b;
}
std::string Rc33Gps::visible_text() const {
  const auto &s=goats_diag::data();
  if (!s.last_sat || uint32_t(esphome::millis()-s.last_sat)>=5000) return "--";
  return std::to_string(s.seen);
}
std::string Rc33Gps::used_text() const {
  return fresh()?std::to_string(goats_rc33_observer::gps.used):"--";
}
std::string Rc33Gps::hdop_text() const {
  const auto &s=goats_diag::data();
  if (!s.last_dop || uint32_t(esphome::millis()-s.last_dop)>=5000) return "--";
  char b[24]; snprintf(b,sizeof(b),"%.2f",double(s.hdop)); return b;
}
std::string Rc33Gps::speed_text() const {
  const auto &g=goats_rc33_observer::gps;
  if (!fresh() || !g.valid) return "--";
  char b[24]; snprintf(b,sizeof(b),"%.1f",double(g.speed)); return b;
}
std::string Rc33Gps::position_text() const {
  const auto &g=goats_rc33_observer::gps;
  if (!fresh() || !g.valid) return "LAT --   LON --\nhAcc -- m";
  char b[160]; snprintf(b,sizeof(b),"LAT %.7f   LON %.7f\nhAcc %.2f m  |  iTOW %lu",
    g.lat,g.lon,double(g.hacc),(unsigned long)g.itow); return b;
}
std::string Rc33Gps::transport_text() const {
  const auto &s=goats_diag::data(); const auto &g=goats_rc33_observer::gps;
  char b[180]; snprintf(b,sizeof(b),"PVT %.1f Hz | UBX %lu | CK ERR %lu\nBYTE %lu | PVT %lu | DUP %lu | GAP %lu ms",
    double(s.pvt_hz),(unsigned long)s.good,(unsigned long)s.bad,
    (unsigned long)s.bytes,(unsigned long)g.count,(unsigned long)g.duplicates,(unsigned long)g.gap_max); return b;
}
std::string Rc33Gps::age_text() const {
  const auto &s=goats_diag::data(); const auto &g=goats_rc33_observer::gps;
  const uint32_t now=esphome::millis(); char pvt[24],sat[24],dop[24],b[160];
  auto age=[now](char*out,bool have,uint32_t last){
    if(have)snprintf(out,24,"%lu",(unsigned long)(now-last));else snprintf(out,24,"MAI");
  };
  age(pvt,g.have,g.last_ms);age(sat,s.last_sat!=0,s.last_sat);age(dop,s.last_dop!=0,s.last_dop);
  snprintf(b,sizeof(b),"ETA ms: PVT %s | SAT %s | DOP %s",pvt,sat,dop);return b;
}
std::string Rc33Gps::detail_text() const {
  const auto &s=goats_diag::data(); char b[160];
  if(!s.last_sat || uint32_t(esphome::millis()-s.last_sat)>=5000) return "COSTELLAZIONI: NAV-SAT ASSENTE O SCADUTO";
  snprintf(b,sizeof(b),"GPS %u | GAL %u | BDS %u | GLO %u | SBAS %u",
    s.gps,s.gal,s.bds,s.glo,s.sbas);return b;
}
}
