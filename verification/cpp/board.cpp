// ev-board/1. Integrate clipped trapezoids without floating point.
#include "reader.hpp"
#include <boost/multiprecision/cpp_int.hpp>
namespace {
using Q = boost::multiprecision::cpp_rational;
constexpr U limit = 9223372036854775807ULL;
std::string device(const Json &v) {
  auto name = v.get<std::string>();
  check(
      !name.empty() && name.size() <= 128 &&
      name.find_first_not_of(
          "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-") ==
          std::string::npos);
  return name;
}
struct Point {
  U t, mw;
};
Q joules(const std::vector<Point> &points, U begin, U end) {
  Q twice = 0;
  for (size_t i = 1; i < points.size(); ++i) {
    auto a = points[i - 1], b = points[i];
    U l = std::max(a.t, begin), r = std::min(b.t, end);
    if (l >= r)
      continue;
    auto power = [a, b](U x) -> Q {
      return (Q(a.mw) * (b.t - x) + Q(b.mw) * (x - a.t)) / (b.t - a.t);
    };
    twice += (power(l) + power(r)) * (r - l);
  }
  return twice / 2000000000000ULL;
}
Json fraction(const Q &x) {
  return Json::array({numerator(x).str(), denominator(x).str()});
}

Json evaluate(const Json &data) {
  shape(data, {"profile", "scope", "source", "clock", "device", "origin_ns",
               "stop_ns", "tail_ns", "meter"});
  check(data.at("profile") == "ev-board/1", "PROFILE");
  const auto &source = data.at("source");
  check((source == "physical" || source == "synthetic") &&
            data.at("scope") == "board" && data.at("clock") == "monotonic_ns",
        "CONTRACT");
  auto expected = device(data.at("device"));
  U origin = num(data, "origin_ns"), stop = num(data, "stop_ns"),
    tail = num(data, "tail_ns");
  check(origin < stop && tail >= origin && tail <= stop, "TIME");
  Json report = {{"source", source},
                 {"profile", "ev-board/1"},
                 {"gross_mj", nullptr},
                 {"calibration", "UNASSESSED"}};
  auto verdict = [&](const char *reason, const char *status = "INELIGIBLE") {
    report["status"] = status;
    report["reason"] = reason;
    return report;
  };
  const auto &m = data.at("meter");
  if (m.is_null())
    return verdict("MISSING", "UNAVAILABLE");
  shape(m, {"uuid", "start_ns", "end_ns", "start_mj", "end_mj", "samples"});
  if (device(m.at("uuid")) != expected)
    return verdict("IDENTITY");
  U start = num(m, "start_ns"), end = num(m, "end_ns"),
    before = num(m, "start_mj"), after = num(m, "end_mj");
  if (before >= after)
    return verdict("COUNTER");
  if (start > origin || end < stop ||
      (origin - start) + (end - stop) > (end - start) / 50)
    return verdict("BOUNDARY");
  const auto &samples = m.at("samples");
  check(samples.is_array());
  std::vector<Point> points;
  size_t inside = 0;
  for (const auto &s : samples) {
    shape(s, {"entry_ns", "exit_ns", "monotonic_ns", "status", "power_mw"});
    if (num(s, "status") || s.at("power_mw").is_null() || !num(s, "power_mw"))
      return verdict("SAMPLE");
    U a = num(s, "entry_ns"), t = num(s, "monotonic_ns"), b = num(s, "exit_ns");
    if (a > b || a + (b - a) / 2 != t)
      return verdict("READ_BOUNDS");
    points.push_back({t, num(s, "power_mw")});
    inside += start <= t && t <= end;
  }
  if (inside < 2 || points.front().t > start || points.back().t < end)
    return verdict("COVERAGE");
  for (size_t i = 1; i < points.size(); ++i) {
    U a = points[i - 1].t, b = points[i].t;
    if (b <= a || b - a > 250000000)
      return verdict("CADENCE");
  }
  Q sampled = joules(points, start, end), counter = Q(after - before) / 1000;
  Q relative = abs(sampled - counter) / counter;
  report["counter_mj"] = after - before;
  report["sampled_j"] = fraction(sampled);
  report["tail_j"] = fraction(joules(points, tail, stop));
  report["absolute_relative_error"] = fraction(relative);
  if (relative * 10 > 1)
    return verdict("DISAGREEMENT");
  report["gross_mj"] = after - before;
  return verdict("OK", "CONSISTENT");
}
} // namespace
int main(int argc, char **argv) {
  return run_reader(argc, argv, limit, "board-reader/1", evaluate);
}
