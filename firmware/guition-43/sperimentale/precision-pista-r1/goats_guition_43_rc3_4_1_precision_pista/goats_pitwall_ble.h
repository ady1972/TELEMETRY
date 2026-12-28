#pragma once

#include "goats_pitwall_frame.h"
#include <array>
#include <atomic>
#include <cstdio>
#include <string>
#include "esp_random.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"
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
inline std::atomic<uint32_t> pin{0};
inline std::atomic<uint32_t> pair_since{0};
inline std::atomic<uint16_t> connection{no_connection};
inline std::atomic<bool> authorized{false}, ready{false}, powered{false};
inline std::atomic<bool> requested_on{true}, pairing_requested{false}, switch_requested{false};
inline std::atomic<uint32_t> idle_since{0};
inline std::atomic<int> active_phone{0}, selected_phone{0};
inline std::atomic<bool> remove_requested{false};
inline bool preferred_peer_valid=false;
inline ble_addr_t preferred_peer{};
inline bool blocked_peer_valid=false;  // Host task only.
inline ble_addr_t blocked_peer{};
inline uint32_t blocked_since=0, blocked_duration_ms=0;
inline constexpr uint32_t idle_timeout_ms=600000U;
inline constexpr uint32_t manual_handoff_ms=30000U;
inline constexpr uint32_t automatic_handoff_ms=10000U;
inline std::atomic<uint32_t> connected_at{0};
struct Phones {
  std::array<ble_addr_t,CONFIG_BT_NIMBLE_MAX_BONDS> addresses{};
  int count=0;
};
inline Phones bonds;
inline bool enrollment=false; // Host task only: the current peer was shown the PIN.
inline uint8_t own_address=0;
inline ble_npl_event open_event{}, switch_event{}, remove_event{}, expire_event{};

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
  static const char name[]="GOATS GUITION 4.3";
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
inline bool handoff_accepts(const ble_addr_t &address){
  if(millis()-blocked_since>=blocked_duration_ms)return true;
  if(preferred_peer_valid && ble_addr_cmp(&preferred_peer,&address)!=0)return false;
  return !blocked_peer_valid || ble_addr_cmp(&blocked_peer,&address)!=0;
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
         (ble_gap_conn_find(connection,&peer)==0 &&
          known_peer(peer.peer_id_addr) && !handoff_accepts(peer.peer_id_addr)))
        ble_gap_terminate(connection,BLE_ERR_REM_USER_CONN_TERM);
      break;
    case BLE_GAP_EVENT_DISCONNECT: {
      ble_gap_adv_stop();
      connection=no_connection;
      const bool was_authorized=authorized.exchange(false);
      if(was_authorized)idle_since=millis();
      active_phone=0;
      enrollment=false;
      publish({},0);
      refresh_phones();
      // Keep advertising the service. When alternatives exist, give them
      // priority over the disconnected phone for a short window.
      if(was_authorized && phones().count>1){
        preferred_peer_valid=false;
        blocked_peer=e->disconnect.conn.peer_id_addr;
        blocked_peer_valid=true;
        blocked_since=idle_since;
        blocked_duration_ms=automatic_handoff_ms;
      }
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
        blocked_peer_valid=false;
        preferred_peer_valid=false;
        authorized=true;
        enrollment=false;
        refresh_phones();
        const auto current=phones();
        for(int i=0;i<current.count;i++)
          if(ble_addr_cmp(&current.addresses[i],&peer.peer_id_addr)==0)active_phone=i+1;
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
inline bool start_radio(){
  if(nimble_port_init()!=0)return false;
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
  ble_svc_gap_device_name_set("GOATS GUITION 4.3");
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
  if(ble_gatts_count_cfg(services)!=0 || ble_gatts_add_svcs(services)!=0){
    nimble_port_deinit();
    return false;
  }
  ble_npl_event_init(&open_event,[](ble_npl_event *){
    if(connection!=no_connection || phones().count>=CONFIG_BT_NIMBLE_MAX_BONDS)return;
    blocked_peer_valid=false;
    preferred_peer_valid=false;
    pin=100000U+esp_random()%900000U;
    pair_since=millis();
    ble_gap_adv_stop();
    advertise();
  },nullptr);
  ble_npl_event_init(&switch_event,[](ble_npl_event *){
    const auto current=phones();
    const int selected=selected_phone.load();
    if(selected<0 || selected>current.count)return;
    ble_gap_conn_desc peer{};
    const auto handle=connection.load();
    const bool connected=handle!=no_connection && ble_gap_conn_find(handle,&peer)==0;
    if(!connected && selected==0)return;
    if(connected && selected>0 &&
       ble_addr_cmp(&peer.peer_id_addr,&current.addresses[selected-1])==0)return;
    if(connected && ble_gap_terminate(handle,BLE_ERR_REM_USER_CONN_TERM)!=0)return;
    preferred_peer_valid=selected>0;
    if(preferred_peer_valid)preferred_peer=current.addresses[selected-1];
    blocked_peer_valid=connected;
    if(connected)blocked_peer=peer.peer_id_addr;
    blocked_since=millis();
    blocked_duration_ms=manual_handoff_ms;
    authorized=false;
    idle_since=blocked_since;
    active_phone=0;
    publish({},0);
  },nullptr);
  ble_npl_event_init(&remove_event,[](ble_npl_event *){
    const auto current=phones();
    const auto selected=selected_phone.load();
    if(selected<=0 || selected>current.count)return;
    ble_addr_t address=current.addresses[selected-1];
    if(ble_gap_unpair(&address)!=0)return;
    selected_phone=0;
    refresh_phones();
    if (connection==no_connection) {
      ble_gap_adv_stop();
      advertise();
    } else {
      ble_gap_conn_desc peer{};
      if (ble_gap_conn_find(connection,&peer)==0) {
        const auto remaining=phones();
        int slot=0;
        for(int i=0;i<remaining.count;i++)
          if(ble_addr_cmp(&remaining.addresses[i],&peer.peer_id_addr)==0)slot=i+1;
        active_phone=slot;
        if(!slot && authorized.exchange(false)){
          idle_since=millis();
          publish({},0);
        }
      }
    }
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
  blocked_peer_valid=false;
  preferred_peer_valid=false;
  idle_since=millis();
  nimble_port_freertos_init([](void *){nimble_port_run();nimble_port_freertos_deinit();});
  return true;
}
inline void open_pairing(){
  pairing_requested=true;
  requested_on=true;
}
inline void switch_phone(){switch_requested=true;}
inline void remove_phone(){remove_requested=true;}
inline void set_enabled(bool enabled){
  if(!enabled){
    pairing_requested=false;
    switch_requested=false;
    remove_requested=false;
  }
  requested_on=enabled;
}

// Start and stop the actual controller off the ESPHome timing loop. Only this
// task posts host events, so the queue cannot be used after stack teardown.
inline void radio_task(void *){
  for(;;){
    if(powered && !authorized && !pairing_requested &&
       millis()-idle_since>=idle_timeout_ms)requested_on=false;

    if(!powered && requested_on){
      if(start_radio())powered=true;
      else requested_on=false;
    }else if(powered && !requested_on){
      ready=false;
      if(nimble_port_stop()==0){
        const int error=nimble_port_deinit();
        connection=no_connection;
        authorized=false;
        active_phone=0;
        pair_since=0;
        pairing_requested=false;
        switch_requested=false;
        remove_requested=false;
        publish({},0);
        powered=false;
        if(error!=0)requested_on=false;
      }else{
        ready=true;
        idle_since=millis();
        requested_on=true;
      }
    }

    if(ready){
      auto *queue=nimble_port_get_dflt_eventq();
      if(pairing_requested.exchange(false)){
        idle_since=millis();
        ble_npl_eventq_put(queue,&open_event);
      }
      if(switch_requested.exchange(false))ble_npl_eventq_put(queue,&switch_event);
      if(remove_requested.exchange(false))ble_npl_eventq_put(queue,&remove_event);
      if((pair_since!=0 && !pairing_open()) ||
         (connection!=no_connection && !authorized && !pairing_open() &&
          millis()-connected_at>=10000U))
        ble_npl_eventq_put(queue,&expire_event);
    }
    vTaskDelay(pdMS_TO_TICKS(250));
  }
}
inline void setup(){
  if(xTaskCreate(radio_task,"pitwall_radio",4096,nullptr,3,nullptr)!=pdPASS)
    requested_on=false;
}

inline std::string format_gap(int16_t gap_value){
  if(gap_value==missing)return "--";
  char text[24];
  if(gap_value<0)snprintf(text,sizeof(text),"%d %s",-gap_value,gap_value==-1?"giro":"giri");
  else snprintf(text,sizeof(text),"%d,%d s",gap_value/10,gap_value%10);
  return text;
}
}
