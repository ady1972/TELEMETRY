#pragma once
namespace esphome {
struct PollingComponent { virtual ~PollingComponent()=default;
 virtual void update(){} virtual void dump_config(){} };
}
