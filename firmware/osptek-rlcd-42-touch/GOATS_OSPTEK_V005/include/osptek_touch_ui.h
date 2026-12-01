#pragma once

#include <array>
#include <cstdlib>

namespace osptek_touch_ui {

struct Row {
  int index, top, bottom;
};

inline std::array<Row, 6> rows{};
inline size_t row_count = 0;
inline int displayed_screen = -1;

inline void begin_frame(int screen) {
  displayed_screen = screen;
  row_count = 0;
}

inline void row(int index, int y, int height) {
  if (row_count < rows.size())
    rows[row_count++] = {index, y, y + height};
}

inline void activate_at(int page, int x, int y, uint32_t held) {
  if (page == 0) {
    if (x >= 330 && y >= 268) {
      goats_menu::activate(held >= 800, held >= 3000);
    } else if (held < 700 && y < 130) {
      goats_screen_mode::delta() = !goats_screen_mode::delta();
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
  static uint32_t start_ms = 0;
  const int page = goats_menu::screen();
  const bool down = touch.down;
  const bool ready = displayed_screen == page && page != goats_menu::CLOSING_SCREEN;
  goats_menu::arm_if_ready(!down, !down);

  if (!touch.online || !ready || !goats_menu::armed() || page != start_page)
    tracking = false;
  if (down && !was_down && touch.online && ready && goats_menu::armed()) {
    tracking = true;
    start_x = touch.x;
    start_y = touch.y;
    start_page = page;
    start_ms = millis();
  }
  if (down && (std::abs(touch.x - start_x) > 20 || std::abs(touch.y - start_y) > 20))
    tracking = false;
  if (!down && was_down && tracking) {
    activate_at(page, start_x, start_y, millis() - start_ms);
    tracking = false;
  }
  was_down = down;
}

}  // namespace osptek_touch_ui
