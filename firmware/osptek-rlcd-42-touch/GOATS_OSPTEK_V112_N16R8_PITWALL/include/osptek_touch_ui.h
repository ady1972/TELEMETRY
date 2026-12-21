#pragma once

#include <algorithm>
#include <array>
#include <cstdlib>

namespace osptek_touch_ui {

struct Row {
  int index, top, bottom;
};

inline std::array<Row, 7> rows{};
inline size_t row_count = 0;
inline int displayed_screen = -1;
inline constexpr int flag_left=347, flag_top=2, flag_right=398, flag_bottom=55;
inline bool flag_visible=false;
inline constexpr int menu_left=295, menu_top=268, menu_width=69, menu_height=31;

inline void begin_frame(int screen) {
  displayed_screen = screen;
  row_count = 0;
  flag_visible = false;
}

inline void row(int index, int y, int height) {
  if (row_count < rows.size())
    rows[row_count++] = {index, y, y + height};
}

inline void activate_at(int page, int x, int y, uint32_t held) {
  if (page == 0) {
    if (flag_visible && x>=flag_left && x<flag_right && y>=flag_top && y<flag_bottom) {
      if(held<800 && goats_session_ctl::has_started())goats_menu::activate(false,true);
    } else if (x >= menu_left && x < menu_left + menu_width &&
               y >= menu_top && y < menu_top + menu_height) {
      goats_menu::activate(held >= 800, held >= 3000);
    } else if (held < 700 && y < 130) {
      using namespace goats_screen_mode;
      if(mode()==DELTA || mode()==LAP_TIME)mode()=delta()?LAP_TIME:DELTA;
    }
    return;
  }
  if (held >= 800)
    return;

  if (y >= 270) {
    if (x < 100)
      goats_menu::move(-1);
    else if (x < 200)
      goats_menu::move(1);
    else
      goats_menu::activate(x >= 300);
    return;
  }

  if (x < 23 || x >= 377)
    return;
  for (size_t i = 0; i < row_count; ++i) {
    const auto &target = rows[i];
    if (y >= target.top && y < target.bottom && target.index < goats_menu::count()) {
      if (page == 3)
        goats_menu::track_cursor() = target.index;
      goats_menu::cursor() = target.index;
      goats_menu::activate(false);
      return;
    }
  }
}

template<typename Touch>
void poll(const Touch &touch) {
  static bool was_down = false;
  static bool tracking = false;
  static int start_x = 0, start_y = 0, start_page = -1;
  static int last_x = 0, max_x = 0, max_y = 0;
  static uint32_t start_ms = 0;
  const int page = goats_menu::screen();
  const bool down = touch.down;
  const bool ready = displayed_screen == page && page != goats_menu::CLOSING_SCREEN;
  goats_menu::arm_if_ready(!down, !down);

  if (!touch.online || !ready || !goats_menu::armed() || page != start_page)
    tracking = false;
  if (down && !was_down && touch.online && ready && goats_menu::armed()) {
    tracking = true;
    start_x = last_x = touch.x;
    max_x = max_y = 0;
    start_y = touch.y;
    start_page = page;
    start_ms = millis();
  }
  if (down && tracking) {
    last_x = touch.x;
    max_x = std::max(max_x, std::abs(last_x - start_x));
    max_y = std::max(max_y, std::abs(touch.y - start_y));
  }
  if (!down && was_down && tracking) {
    const uint32_t now=millis();
    const int dx = last_x - start_x;
    const uint32_t held = now - start_ms;
    if (page == 0 && start_y < menu_top && held < 1000 && std::abs(dx) >= 55 &&
        2 * max_y <= std::abs(dx)) {
      goats_screen_mode::cycle(dx < 0 ? 1 : -1);
    } else if (max_x <= 20 && max_y <= 20) {
      activate_at(page, start_x, start_y, held);
    }
    ESP_LOGI("TOUCH_DIAG","release_to_action_ms=%lu screen=%d->%d",
             (unsigned long)(now-touch.released_at),page,goats_menu::screen());
    tracking = false;
  }
  was_down = down;
}

}  // namespace osptek_touch_ui
