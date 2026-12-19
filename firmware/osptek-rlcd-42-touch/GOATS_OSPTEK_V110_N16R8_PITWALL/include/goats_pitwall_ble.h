#pragma once

#include "goats_pitwall_frame.h"
#include <array>
#include <atomic>
#include <cstdio>
#include <string>
#include "esp_random.h"
#include "freertos/FreeRTOS.h"
#include "host/ble_hs.h"
#include "host/ble_sm.h"
#include "nimble/nimble_port.h"
#include "nimble/nimble_port_freertos.h"
#include "services/gap/ble_svc_gap.h"
#include "services/gatt/ble_svc_gatt.h"
#include "store/config/ble_store_config.h"

extern "C" void ble_store_config_init(void);

namespace goats_pitwall {
inline const ble_uuid128_t service=BLE_UUID128_INIT(0x01,0x71,0xe3,0xce,0x21,0x76,0x4c,0x9a,0x81,0x43,0x04,0x44,0x88,0x0a,0x6a,0x6d);
inline const ble_uuid128_t live=BLE_UUID128_INIT(0x02,0x71,0xe3,0xce,0x21,0x76,0x4c,0x9a,0x81,0x43,0x04,0x44,0x88,0x0a,0x6a,0x6d);
inline const ble_uuid128_t live_v2=BLE_UUID128_INIT(0x04,0x71,0xe3,0xce,0x21,0x76,0x4c,0x9a,0x81,0x43,0x04,0x44,0x88,0x0a,0x6a,0x6d);
inline const ble_uuid128_t pairing=BLE_UUID128_INIT(0x03,0x71,0xe3,0xce,0x21,0x76,0x4c,0x9a,0x81,0x43,0x04,0x44,0x88,0x0a,0x6a,0x6d);
inline const ble_uuid128_t busy=BLE_UUID128_INIT(0x05,0x71,0xe3,0xce,0x21,0x76,0x4c,0x9a,0x81,0x43,0x04,0x44,0x88,0x0a,0x6a,0x6d);
inline constexpr uint16_t no_connection=BLE_HS_CONN_HANDLE_NONE;
inline portMUX_TYPE mux=portMUX_INITIALIZER_UNLOCKED;
inline State latest;
inline uint32_t received_at=0;
inline int16_t last_lap_leader=missing;  // Used only by the ESPHome loop.
inline std::atomic<uint32_t> pin{0};
inline std::atomic<uint32_t> pair_since{0};
inline std::atomic<uint16_t> connection{no_connection};
inline std::atomic<bool> authorized{false}, ready{false}, forget_pending{false};
inline std::atomic<int> forget_error{0};
inline std::atomic<uint32_t> connected_at{0};
struct Phones {
  std::array<ble_addr_t,CONFIG_BT_NIMBLE_MAX_BONDS> addresses{};
  int count=0;
};
inline Phones bonds;
inline ble_addr_t forget_address{};
inline constexpr uint32_t handoff_ms=10000;
inline uint32_t handoff_started=0; // Host task only.
inline bool previous_peer_blocked=false;
inline ble_addr_t previous_peer{};
inline bool handoff_accepts(const ble_addr_t &address){
  return !previous_peer_blocked || millis()-handoff_started>=handoff_ms ||
         ble_addr_cmp(&previous_peer,&address)!=0;
}
inline bool enrollment=false; // Host task only: the current peer was shown the PIN.
inline uint8_t own_address=0;
inline ble_npl_event open_event{}, forget_event{}, expire_event{};

inline void publish(State state, uint32_t now){
  portENTER_CRITICAL(&mux);
  latest=state;
  received_at=now;
  portEXIT_CRITICAL(&mux);
}
inline State snapshot(uint32_t now){
  portENTER_CRITICAL(&mux);
  const State state=now-received_at<6500U?latest:State{};
  portEXIT_CRITICAL(&mux);
  return state;
}
inline Phones phones(){
  portENTER_CRITICAL(&mux);
  const Phones copy=bonds;
  portEXIT_CRITICAL(&mux);
  return copy;
}
inline void refresh_phones(){
  Phones current;
  if(ble_store_util_bonded_peers(current.addresses.data(),&current.count,
                                current.addresses.size())!=0)return;
  portENTER_CRITICAL(&mux);
  bonds=current;
  portEXIT_CRITICAL(&mux);
}
inline bool pairing_open(){
  const auto since=pair_since.load();
  return since!=0 && millis()-since<60000U;
}
inline int access(uint16_t conn, uint16_t, ble_gatt_access_ctxt *ctx, void *){
  ble_gap_conn_desc peer{};
  if(conn!=connection || !authorized || ble_gap_conn_find(conn,&peer)!=0 ||
     !peer.sec_state.encrypted || !peer.sec_state.authenticated || !peer.sec_state.bonded)
    return BLE_ATT_ERR_INSUFFICIENT_AUTHEN;
  uint8_t data[10];
  const size_t size=OS_MBUF_PKTLEN(ctx->om);
  if((size!=8 && size!=10) || os_mbuf_copydata(ctx->om,0,size,data)!=0)
    return BLE_ATT_ERR_INVALID_ATTR_VALUE_LEN;
  State state{};
  if(!decode(data,size,state))return BLE_ATT_ERR_VALUE_NOT_ALLOWED;
  publish(state,millis());
  return 0;
}
inline int event(ble_gap_event *event, void *);
inline void advertise(){
  if(!ready || ble_gap_adv_active())return;
  const bool connected=connection!=no_connection;
  if(connected && !authorized)return;
  const bool open=!connected && pairing_open();
  if(!connected && !open && phones().count==0)return;
  ble_hs_adv_fields fields{};
  fields.flags=BLE_HS_ADV_F_DISC_GEN | BLE_HS_ADV_F_BREDR_UNSUP;
  fields.uuids128=const_cast<ble_uuid128_t *>(connected?&busy:(open?&pairing:&service));
  fields.num_uuids128=1;
  fields.uuids128_is_complete=1;
  ble_gap_adv_set_fields(&fields);
  ble_hs_adv_fields response{};
  static const char name[]="GOATS OSPTEK 4.2";
  response.name=reinterpret_cast<const uint8_t *>(name);
  response.name_len=sizeof(name)-1;
  response.name_is_complete=1;
  ble_gap_adv_rsp_set_fields(&response);
  ble_gap_adv_params params{};
  params.conn_mode=connected?BLE_GAP_CONN_MODE_NON:BLE_GAP_CONN_MODE_UND;
  params.disc_mode=BLE_GAP_DISC_MODE_GEN;
  ble_gap_adv_start(own_address,nullptr,BLE_HS_FOREVER,&params,event,nullptr);
}
inline bool known_peer(const ble_addr_t &address){
  const auto current=phones();
  for(int i=0;i<current.count;i++)
    if(ble_addr_cmp(&current.addresses[i],&address)==0)return true;
  return false;
}
inline int event(ble_gap_event *e, void *){
  ble_gap_conn_desc peer{};
  switch(e->type){
    case BLE_GAP_EVENT_CONNECT:
      if(e->connect.status){advertise();break;}
      connection=e->connect.conn_handle;
      connected_at=millis();
      authorized=false;
      enrollment=false;
      if((phones().count==0 && !pairing_open()) ||
         (ble_gap_conn_find(connection,&peer)==0 && !handoff_accepts(peer.peer_id_addr)))
        ble_gap_terminate(connection,BLE_ERR_REM_USER_CONN_TERM);
      break;
    case BLE_GAP_EVENT_DISCONNECT: {
      ble_gap_adv_stop();
      connection=no_connection;
      const bool was_authorized=authorized.exchange(false);
      if(was_authorized && phones().count>1){
        previous_peer=e->disconnect.conn.peer_id_addr;
        previous_peer_blocked=true;
        handoff_started=millis();
      }
      enrollment=false;
      publish({},0);
      refresh_phones();
      advertise();
      break;
    }
    case BLE_GAP_EVENT_PASSKEY_ACTION:{
      if(!pairing_open() || phones().count>=CONFIG_BT_NIMBLE_MAX_BONDS ||
         e->passkey.conn_handle!=connection || e->passkey.params.action!=BLE_SM_IOACT_DISP){
        ble_gap_terminate(e->passkey.conn_handle,BLE_ERR_REM_USER_CONN_TERM);
        break;
      }
      ble_sm_io action{};
      action.action=BLE_SM_IOACT_DISP;
      action.passkey=pin;
      enrollment=ble_sm_inject_io(e->passkey.conn_handle,&action)==0;
      break;
    }
    case BLE_GAP_EVENT_ENC_CHANGE:
      if(e->enc_change.conn_handle!=connection)break;
      if(!e->enc_change.status && ble_gap_conn_find(connection,&peer)==0 &&
         peer.sec_state.encrypted && peer.sec_state.authenticated && peer.sec_state.bonded &&
         handoff_accepts(peer.peer_id_addr) &&
         (known_peer(peer.peer_id_addr) || (enrollment && pairing_open()))){
        if(enrollment)pair_since=0;
        previous_peer_blocked=false;
        authorized=true;
        enrollment=false;
        refresh_phones();
        advertise();
      }else{
        authorized=false;
        publish({},0);
        ble_gap_terminate(connection,BLE_ERR_REM_USER_CONN_TERM);
      }
      break;
    case BLE_GAP_EVENT_REPEAT_PAIRING:
      return BLE_GAP_REPEAT_PAIRING_IGNORE;
  }
  return 0;
}
inline void sync(){
  if(ble_hs_id_infer_auto(0,&own_address)!=0)return;
  refresh_phones();
  ready=true;
  advertise();
}
inline void setup(){
  if(nimble_port_init()!=0)return;
  ble_hs_cfg.sync_cb=sync;
  ble_hs_cfg.sm_io_cap=BLE_SM_IO_CAP_DISP_ONLY;
  ble_hs_cfg.sm_bonding=1;
  ble_hs_cfg.sm_mitm=1;
  ble_hs_cfg.sm_sc=1;
  ble_hs_cfg.sm_our_key_dist=BLE_SM_PAIR_KEY_DIST_ENC | BLE_SM_PAIR_KEY_DIST_ID;
  ble_hs_cfg.sm_their_key_dist=BLE_SM_PAIR_KEY_DIST_ENC | BLE_SM_PAIR_KEY_DIST_ID;
  ble_store_config_init();
  ble_svc_gap_init();
  ble_svc_gatt_init();
  ble_svc_gap_device_name_set("GOATS OSPTEK 4.2");
  static ble_gatt_chr_def chars[3]{};
  chars[0].uuid=&live.u;
  chars[0].access_cb=access;
  chars[0].flags=BLE_GATT_CHR_F_WRITE | BLE_GATT_CHR_F_WRITE_AUTHEN;
  chars[1]=chars[0];
  chars[1].uuid=&live_v2.u;
  static ble_gatt_svc_def services[2]{};
  services[0].type=BLE_GATT_SVC_TYPE_PRIMARY;
  services[0].uuid=&service.u;
  services[0].characteristics=chars;
  if(ble_gatts_count_cfg(services)!=0 || ble_gatts_add_svcs(services)!=0)return;
  ble_npl_event_init(&open_event,[](ble_npl_event *){
    if(connection!=no_connection || phones().count>=CONFIG_BT_NIMBLE_MAX_BONDS)return;
    pin=100000U+esp_random()%900000U;
    pair_since=millis();
    ble_gap_adv_stop();
    advertise();
  },nullptr);
  ble_npl_event_init(&forget_event,[](ble_npl_event *){
    const auto address=forget_address;
    ble_gap_conn_desc peer{};
    if(connection!=no_connection && ble_gap_conn_find(connection,&peer)==0 &&
       ble_addr_cmp(&peer.peer_id_addr,&address)==0){
      authorized=false;
      publish({},0);
    }
    const int error=ble_gap_unpair(&address);
    forget_error=error;
    refresh_phones();
    forget_pending=false;
    ble_gap_adv_stop();
    advertise();
  },nullptr);
  ble_npl_event_init(&expire_event,[](ble_npl_event *){
    if(pair_since!=0 && !pairing_open()){
      pair_since=0;
      ble_gap_adv_stop();
      advertise();
    }
    if(connection!=no_connection && !authorized && !pairing_open() &&
       millis()-connected_at>=10000U){
      ble_gap_terminate(connection,BLE_ERR_REM_USER_CONN_TERM);
    }
  },nullptr);
  nimble_port_freertos_init([](void *){nimble_port_run();nimble_port_freertos_deinit();});
}
inline void open_pairing(){
  if(ready)ble_npl_eventq_put(nimble_port_get_dflt_eventq(),&open_event);
}
inline void forget(const ble_addr_t &address){
  if(!ready || forget_pending.exchange(true))return;
  forget_error=0;
  forget_address=address;
  ble_npl_eventq_put(nimble_port_get_dflt_eventq(),&forget_event);
}
inline void tick(){
  if(!ready)return;
  if((pair_since!=0 && !pairing_open()) ||
     (connection!=no_connection && !authorized && !pairing_open() &&
      millis()-connected_at>=10000U))
    ble_npl_eventq_put(nimble_port_get_dflt_eventq(),&expire_event);
}
inline std::string format_gap(int16_t gap_value){
  if(gap_value==missing)return "—";
  char text[24];
  if(gap_value<0)snprintf(text,sizeof(text),"%d %s",-gap_value,gap_value==-1?"giro":"giri");
  else snprintf(text,sizeof(text),"%d,%d s",gap_value/10,gap_value%10);
  return text;
}
}
