#pragma once

#include <iterator>
#include <string>
#include <tuple>
#include <vector>

#include "esphome/core/helpers.h"
#include "esphome/core/component.h"
#ifdef USE_TEXT_SENSOR
#include "esphome/components/text_sensor/text_sensor.h"
#endif
#ifdef USE_SENSOR
#include "esphome/components/sensor/sensor.h"
#endif
#ifdef USE_BINARY_SENSOR
#include "esphome/components/binary_sensor/binary_sensor.h"
#endif
#ifdef USE_SELECT
#include "esphome/components/select/select.h"
#endif
#ifdef USE_NUMBER
#include "esphome/components/number/number.h"
#endif
#ifdef USE_TEXT
#include "esphome/components/text/text.h"
#endif

namespace esphome {

namespace text_builder {

#ifdef USE_SENSOR
struct SensorParams {
  sensor::Sensor *content = nullptr;
  bool show_unit = false;
  size_t precision = 2;
};
#endif

#ifdef USE_BINARY_SENSOR
struct BinarySensorParams {
  binary_sensor::BinarySensor *content = nullptr;
  std::string true_string{};
  std::string false_string{};
};
#endif

#ifdef USE_NUMBER
struct NumberParams {
  number::Number *content = nullptr;
  bool show_unit = false;
  size_t precision = 0;
};
#endif

namespace detail {
#if __cplusplus >= 201402L
#define cpp14 std
#else
namespace cpp14 {

template<typename T, T... Ints> struct integer_sequence {
  typedef T value_type;
  static constexpr std::size_t size() { return sizeof...(Ints); }
};
template<std::size_t... Ints> using index_sequence = integer_sequence<std::size_t, Ints...>;
template<typename T, std::size_t N, T... Is>
struct make_integer_sequence : make_integer_sequence<T, N - 1, N - 1, Is...> {};
template<typename T, T... Is> struct make_integer_sequence<T, 0, Is...> : integer_sequence<T, Is...> {};
template<std::size_t N> using make_index_sequence = make_integer_sequence<std::size_t, N>;
template<typename... T> using index_sequence_for = make_index_sequence<sizeof...(T)>;
}  // namespace cpp14
#endif

namespace cpp20 {
template<class T> struct unwrap_refwrapper {
  using type = T;
};

template<class T> struct unwrap_refwrapper<std::reference_wrapper<T>> {
  using type = T &;
};

template<class T> using unwrap_decay_t = typename unwrap_refwrapper<typename std::decay<T>::type>::type;
}  // namespace cpp20

namespace string_hasher {
// from https://en.wikipedia.org/wiki/Fowler%E2%80%93Noll%E2%80%93Vo_hash_function
constexpr std::uint32_t hasher(char const *s, std::size_t count) {
  return ((count ? hasher(s, count - 1) : 2166136261u) ^ s[count]) * 16777619u;
}

constexpr std::uint32_t operator"" _h(char const *s, std::size_t count) { return hasher(s, count); }

}  // namespace string_hasher

template<typename Itr> static void convert_(Itr out, const std::string &arg) { std::copy(arg.begin(), arg.end(), out); }
template<typename Itr> static void convert_(Itr out, const std::vector<char> &arg) {
  std::copy(arg.begin(), arg.end(), out);
}
template<typename Itr, typename T, typename = esphome::enable_if_t<std::is_integral<T>::value>>
static void convert_(Itr out, const T &arg) {
  auto str = std::to_string(arg);
  return convert_(out, str);
}

#ifdef USE_BINARY_SENSOR
static std::string resolve_binary_state(binary_sensor::BinarySensor *sensor) {
  using namespace string_hasher;
  switch (hasher(sensor->get_device_class().c_str(),sensor->get_device_class().size())) {
    case "battery"_h: {
      return sensor->state ? "low" : "normal";
      break;
    }
    case "battery_charging"_h: {
      return sensor->state ? "charging" : "not charging";
      break;
    }
    case "carbon_monoxide"_h: {
      return sensor->state ? "carbon monoxide detected" : "clear";
      break;
    }
    case "cold"_h: {
      return sensor->state ? "cold" : "normal";
      break;
    }
    case "connectivity"_h: {
      return sensor->state ? "connected" : "disconnected";
      break;
    }
    case "door"_h: {
      return sensor->state ? "open" : "closed";
      break;
    }
    case "garage_door"_h: {
      return sensor->state ? "open" : "closed";
      break;
    }
    case "gas"_h: {
      return sensor->state ? "gas detected" : "clear";
      break;
    }
    case "heat"_h: {
      return sensor->state ? "hot" : "normal";
      break;
    }
    case "light"_h: {
      return sensor->state ? "light detected" : "clear";
      break;
    }
    case "lock"_h: {
      return sensor->state ? "unlocked" : "locked";
      break;
    }
    case "moisture"_h: {
      return sensor->state ? "wet" : "dry";
      break;
    }
    case "motion"_h: {
      return sensor->state ? "motion detected" : "clear";
      break;
    }
    case "moving"_h: {
      return sensor->state ? "moving" : "stopped";
      break;
    }
    case "occupancy"_h: {
      return sensor->state ? "occupied" : "not occupied";
      break;
    }
    case "opening"_h: {
      return sensor->state ? "open" : "closed";
      break;
    }
    case "plug"_h: {
      return sensor->state ? "device is plugged in" : "device is unplugged";
      break;
    }
    case "power"_h: {
      return sensor->state ? "power detected" : "no power";
      break;
    }
    case "presence"_h: {
      return sensor->state ? "home" : "away";
      break;
    }
    case "problem"_h: {
      return sensor->state ? "problem detected" : "clear";
      break;
    }
    case "running"_h: {
      return sensor->state ? "running" : "not running";
      break;
    }
    case "safety"_h: {
      return sensor->state ? "unsafe" : "safe";
      break;
    }
    case "smoke"_h: {
      return sensor->state ? "smoke detected" : "clear";
      break;
    }
    case "sound"_h: {
      return sensor->state ? "sound detected" : "clear";
      break;
    }
    case "tamper"_h: {
      return sensor->state ? "tampering detected" : "clear";
      break;
    }
    case "update"_h: {
      return sensor->state ? "update available" : "up-to-date";
      break;
    }
    case "vibration"_h: {
      return sensor->state ? "vibration detected" : "clear";
      break;
    }
    case "window"_h: {
      return sensor->state ? "open" : "closed";
      break;
    }
    default:
      return sensor->state ? "on" : "off";
  }
}
#endif 

#ifdef USE_SENSOR
template<typename Itr> static void convert_(Itr out, const SensorParams &config) {
  if (config.content->has_state()) {
    auto unit = config.content->get_unit_of_measurement();
    auto format = std::string{"%."} + std::to_string(config.precision) + std::string{"f"};
    if (!unit.empty() && config.show_unit) {
      format.append(std::string{" "} + unit);
    }
    convert_(out, str_sprintf(format.c_str(), config.content->state));
  }
}
template<typename Itr> static void convert_(Itr out, sensor::Sensor *sensor) {
  if (sensor->has_state()) {
    auto unit = sensor->get_unit_of_measurement();
    auto format = std::string{"%."} + std::to_string(sensor->get_accuracy_decimals()) + std::string{"f"};
    if (!unit.empty()) {
      format.append(std::string{" "} + unit);
    }
    convert_(out, str_sprintf(format.c_str(), sensor->state));
  }
}
#endif

#ifdef USE_BINARY_SENSOR
template<typename Itr> static void convert_(Itr out, const BinarySensorParams &config) {
  if (config.content->has_state()) {
    convert_(out, config.content->state ? config.true_string : config.false_string);
  }
}
template<typename Itr> static void convert_(Itr out, binary_sensor::BinarySensor *sensor) {
  if (sensor->has_state()) {
    convert_(out, resolve_binary_state(sensor));
  }
}
#endif

#ifdef USE_TEXT_SENSOR
template<typename Itr> static void convert_(Itr out, text_sensor::TextSensor *content) {
  if (content->has_state()) {
    convert_(out,content->state);
  }
}
#endif
#ifdef USE_SELECT
template<typename Itr> static void convert_(Itr out, select::Select *content) {
  if (content->has_state()) {
    convert_(out, content->state);
  }
}
#endif
#ifdef USE_NUMBER
template<typename Itr> static void convert_(Itr out, NumberParams config) {
  if (config.content->has_state()) {
    auto format = std::string{"%."} + std::to_string(config.precision) + std::string{"f"};
    convert_(out, str_sprintf(format.c_str(), config.content->state));
  }
}
template<typename Itr> static void convert_(Itr out, number::Number *sensor) {
  if (sensor->has_state()) {
    // Device class mapper here
    //auto unit = sensor->get_unit_of_measurement();
    auto unit = std::string{};
    auto format = std::string{"%f"};
    if (!unit.empty()) {
      format.append(std::string{" "} + unit);
    }
    convert_(out, str_sprintf(format.c_str(), sensor->state));
  }
}
#endif
#ifdef USE_TEXT
template<typename Itr> static void convert_(Itr out, text::Text *content) {
  if (content->has_state()) {
    convert_(out, content->state);
  }
}
#endif
template<class Itr, class... Ts, std::size_t... Is>
void convert_dispatch_(Itr out, const std::tuple<Ts...> &tuple, cpp14::index_sequence<Is...>) {
  using expander = int[];
  (void) expander{0, ((void) convert_(out, std::get<Is>(tuple)), 0)...};
}
template<class Itr, class... Ts> void convert_dispatch_(Itr out, const std::tuple<Ts...> &tuple) {
  convert_dispatch_(out, tuple, cpp14::make_index_sequence<sizeof...(Ts)>());
}

}  // namespace detail

template<typename... Args> class TextBuilder {
 private:
  const std::tuple<Args...> contents_ {};

 public:
  TextBuilder(const Args &...parts) : contents_{std::forward_as_tuple(parts...)} {}
  std::string build() const {
    std::string res_{};
    detail::convert_dispatch_(std::back_inserter(res_), contents_);
    return res_;
  }

  template<typename Itr,
           typename = esphome::enable_if_t<std::is_same<typename std::iterator_traits<Itr>::iterator_category, typename std::output_iterator_tag>::value>>
  void stream(Itr output) const {
    detail::convert_dispatch_(output, contents_);
  }
};

template<typename... Args> static TextBuilder<detail::cpp20::unwrap_decay_t<Args>...> *make_text_builder(const Args &...parts) {
  return new TextBuilder<detail::cpp20::unwrap_decay_t<Args>...>(parts...);
}

}  // namespace text_builder
}  // namespace esphome
