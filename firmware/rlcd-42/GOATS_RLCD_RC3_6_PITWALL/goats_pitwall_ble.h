#pragma once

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
inline const ble_uuid128_t pairing=BLE_UUID128_INIT(0x03,0x71,0xe3,0xce,0x21,0x76,0x4c,0x9a,0x81,0x43,0x04,0x44,0x88,0x0a,0x6a,0x6d);
inline const ble_uuid128_t live_v2=BLE_UUID128_INIT(0x04,0x71,0xe3,0xce,0x21,0x76,0x4c,0x9a,0x81,0x43,0x04,0x44,0x88,0x0a,0x6a,0x6d);
inline constexpr uint16_t no_connection=BLE_HS_CONN_HANDLE_NONE;
inline constexpr int16_t missing=INT16_MIN;
struct State { uint16_t position=0; int16_t ahead=missing, behind=missing, leader=missing; };
inline portMUX_TYPE mux=portMUX_INITIALIZER_UNLOCKED;
inline State latest;
inline uint32_t received_at=0;
inline std::atomic<uint32_t> pin{0};
inline std::atomic<uint32_t> pair_since{0};
inline std::atomic<uint16_t> connection{no_connection};
inline std::atomic<bool> paired{false}, ready{false};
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
inline bool pairing_open(){
  const auto since=pair_since.load();
  return since!=0 && millis()-since<60000U;
}
inline int16_t gap(const uint8_t *bytes){
  return static_cast<int16_t>(bytes[0] | (uint16_t(bytes[1])<<8));
}
inline int access(uint16_t conn, uint16_t, ble_gatt_access_ctxt *ctx, void *version){
  ble_gap_conn_desc peer{};
  if(conn!=connection || !paired || ble_gap_conn_find(conn,&peer)!=0 ||
     !peer.sec_state.encrypted || !peer.sec_state.authenticated || !peer.sec_state.bonded)
    return BLE_ATT_ERR_INSUFFICIENT_AUTHEN;
  const uint8_t expected_version=version?2:1;
  const uint16_t size=version?10:8;
  uint8_t data[10];
  if(OS_MBUF_PKTLEN(ctx->om)!=size || os_mbuf_copydata(ctx->om,0,size,data)!=0)
    return BLE_ATT_ERR_INVALID_ATTR_VALUE_LEN;
  if(data[0]!=expected_version || data[1]>1)return BLE_ATT_ERR_VALUE_NOT_ALLOWED;
  State state{};
  if(data[1]){
    state.position=data[2] | (uint16_t(data[3])<<8);
    if(!state.position)return BLE_ATT_ERR_VALUE_NOT_ALLOWED;
    state.ahead=gap(data+4);
    state.behind=gap(data+6);
    if(version)state.leader=gap(data+8);
  }
  publish(state,millis());
  return 0;
}
inline int event(ble_gap_event *event, void *);
inline void advertise(){
  if(!ready || connection!=no_connection)return;
  if(ble_gap_adv_active())return;
  const bool open=pairing_open() && !paired;
  if(!open && !paired)return;
  ble_hs_adv_fields fields{};
  fields.flags=BLE_HS_ADV_F_DISC_GEN | BLE_HS_ADV_F_BREDR_UNSUP;
  fields.uuids128=const_cast<ble_uuid128_t *>(open?&pairing:&service);
  fields.num_uuids128=1;
  fields.uuids128_is_complete=1;
  ble_gap_adv_set_fields(&fields);
  ble_hs_adv_fields response{};
  static const char name[]="GOATS RLCD 4.2";
  response.name=reinterpret_cast<const uint8_t *>(name);
  response.name_len=sizeof(name)-1;
  response.name_is_complete=1;
  ble_gap_adv_rsp_set_fields(&response);
  ble_gap_adv_params params{};
  params.conn_mode=BLE_GAP_CONN_MODE_UND;
  params.disc_mode=BLE_GAP_DISC_MODE_GEN;
  ble_gap_adv_start(own_address,nullptr,BLE_HS_FOREVER,&params,event,nullptr);
}
inline bool known_peer(const ble_addr_t &address){
  ble_addr_t peers[CONFIG_BT_NIMBLE_MAX_BONDS];
  int count=0;
  if(ble_store_util_bonded_peers(peers,&count,CONFIG_BT_NIMBLE_MAX_BONDS)!=0)return false;
  for(int i=0;i<count;i++)if(ble_addr_cmp(&peers[i],&address)==0)return true;
  return false;
}
inline int event(ble_gap_event *e, void *){
  ble_gap_conn_desc peer{};
  switch(e->type){
    case BLE_GAP_EVENT_CONNECT:
      if(e->connect.status){advertise();break;}
      connection=e->connect.conn_handle;
      if(!paired && !pairing_open())
        ble_gap_terminate(connection,BLE_ERR_REM_USER_CONN_TERM);
      break;
    case BLE_GAP_EVENT_DISCONNECT:
      connection=no_connection;
      publish({},0);
      advertise();
      break;
    case BLE_GAP_EVENT_PASSKEY_ACTION:{
      if(!pairing_open() || paired || e->passkey.params.action!=BLE_SM_IOACT_DISP){
        ble_gap_terminate(e->passkey.conn_handle,BLE_ERR_REM_USER_CONN_TERM);
        break;
      }
      ble_sm_io action{};
      action.action=BLE_SM_IOACT_DISP;
      action.passkey=pin;
      ble_sm_inject_io(e->passkey.conn_handle,&action);
      break;
    }
    case BLE_GAP_EVENT_ENC_CHANGE:
      if(!e->enc_change.status && ble_gap_conn_find(e->enc_change.conn_handle,&peer)==0 &&
         peer.sec_state.authenticated && peer.sec_state.bonded &&
         (paired ? known_peer(peer.peer_id_addr) : pairing_open())){
        paired=true;
        pair_since=0;
      }else{
        ble_gap_terminate(e->enc_change.conn_handle,BLE_ERR_REM_USER_CONN_TERM);
      }
      break;
    case BLE_GAP_EVENT_REPEAT_PAIRING:
      return BLE_GAP_REPEAT_PAIRING_IGNORE;
  }
  return 0;
}
inline void sync(){
  if(ble_hs_id_infer_auto(0,&own_address)!=0)return;
  ble_addr_t peers[CONFIG_BT_NIMBLE_MAX_BONDS];
  int count=0;
  paired=ble_store_util_bonded_peers(peers,&count,CONFIG_BT_NIMBLE_MAX_BONDS)==0 && count>0;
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
  ble_svc_gap_device_name_set("GOATS RLCD 4.2");
  static ble_gatt_chr_def chars[3]{};
  chars[0].uuid=&live.u;
  chars[0].access_cb=access;
  chars[0].flags=BLE_GATT_CHR_F_WRITE | BLE_GATT_CHR_F_WRITE_AUTHEN;
  chars[1]=chars[0];
  chars[1].uuid=&live_v2.u;
  chars[1].arg=&chars[1];
  static ble_gatt_svc_def services[2]{};
  services[0].type=BLE_GATT_SVC_TYPE_PRIMARY;
  services[0].uuid=&service.u;
  services[0].characteristics=chars;
  if(ble_gatts_count_cfg(services)!=0 || ble_gatts_add_svcs(services)!=0)return;
  ble_npl_event_init(&open_event,[](ble_npl_event *){
    if(paired)return;
    pin=100000U+esp_random()%900000U;
    pair_since=millis();
    advertise();
  },nullptr);
  ble_npl_event_init(&forget_event,[](ble_npl_event *){
    pair_since=0;
    paired=false;
    publish({},0);
    ble_gap_adv_stop();
    if(connection!=no_connection)ble_gap_terminate(connection,BLE_ERR_REM_USER_CONN_TERM);
    ble_store_clear();
  },nullptr);
  ble_npl_event_init(&expire_event,[](ble_npl_event *){
    if(pair_since==0 || pairing_open())return;
    pair_since=0;
    if(connection!=no_connection && !paired)ble_gap_terminate(connection,BLE_ERR_REM_USER_CONN_TERM);
    if(!paired)ble_gap_adv_stop();
  },nullptr);
  nimble_port_freertos_init([](void *){nimble_port_run();nimble_port_freertos_deinit();});
}
inline void open_pairing(){
  if(ready)ble_npl_eventq_put(nimble_port_get_dflt_eventq(),&open_event);
}
inline void forget(){
  if(ready)ble_npl_eventq_put(nimble_port_get_dflt_eventq(),&forget_event);
}
inline void tick(){
  if(ready && pair_since!=0 && !pairing_open())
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
