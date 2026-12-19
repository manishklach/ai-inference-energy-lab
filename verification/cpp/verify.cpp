#include "reader.hpp"
namespace {
constexpr U max_value = 1000000000;
std::string id(const Json &item, const char *key = "id") {
  auto s = item.at(key).get<std::string>();
  check(
      !s.empty() && s.size() <= 32 &&
      s.find_first_not_of(
          "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ_-") ==
          std::string::npos);
  return s;
}

struct Offer {
  U due, answer;
};
struct Counts {
  U returned = 0, correct = 0, timely = 0, qualified = 0, unserved = 0,
    canceled = 0;
};
Counts score(const Json &c, const Json &rows) {
  shape(c, {"task", "clock", "scope", "meter", "ttft", "deadline", "horizon",
            "roster"});
  check(c.at("task") == "plus-one/1" && c.at("clock") == "origin-ms" &&
            c.at("scope") == "simulation" && c.at("meter") == "interval-mJ/1",
        "CONTRACT");
  U first_limit = num(c, "ttft"), finish_limit = num(c, "deadline"),
    stop = num(c, "horizon");
  check(stop && first_limit <= finish_limit && finish_limit <= stop, "TIME");
  const auto &roster = c.at("roster");
  check(roster.is_array() && !roster.empty() && roster.size() <= 1024);
  // Consume each ID once. Leftover IDs are unobserved, never synthesized.
  std::map<std::string, Offer> pending;
  for (const auto &r : roster) {
    shape(r, {"id", "due", "input"});
    U due = num(r, "due"), input = num(r, "input");
    check(due < stop && input < max_value);
    check(pending.emplace(id(r), Offer{due, input + 1}).second, "ROSTER");
  }
  check(rows.is_array() && rows.size() <= pending.size(), "ROSTER");
  Counts n;
  for (const auto &r : rows) {
    auto node = pending.extract(id(r));
    check(!node.empty(), "ROSTER");
    auto [due, want] = node.mapped();
    U end = num(r, "end");
    check(due <= end && end <= stop, "TIME");
    const auto &status = r.at("status");
    if (status != "returned") {
      shape(r, {"id", "end", "status"});
      if (status == "canceled")
        ++n.canceled;
      else if (status == "unserved")
        ++n.unserved;
      else
        throw Invalid{"FORMAT"};
      continue;
    }
    shape(r, {"id", "end", "status", "admit", "dispatch", "first", "answer"});
    U a = num(r, "admit"), d = num(r, "dispatch"), f = num(r, "first");
    check(due <= a && a <= d && d <= f && f <= end, "TIME");
    bool correct = num(r, "answer") == want;
    bool timely = f <= due + first_limit && end <= due + finish_limit;
    ++n.returned;
    n.correct += correct;
    n.timely += timely;
    n.qualified += correct && timely;
  }
  return n;
}

std::optional<U> energy(const Json &slices, U horizon) {
  if (slices.is_null())
    return std::nullopt;
  check(slices.is_array() && !slices.empty() && slices.size() <= 1024);
  U cursor = 0, sum = 0;
  for (const auto &s : slices) {
    shape(s, {"start", "stop", "mj"});
    U start = num(s, "start"), end = num(s, "stop");
    check(cursor == start && start < end && end <= horizon, "COVERAGE");
    cursor = end;
    sum += num(s, "mj");
  }
  check(cursor == horizon && sum <= max_value, "COVERAGE");
  return sum;
}

Json metric(std::optional<U> gross, U q, bool partial = false) {
  Json ratio = nullptr;
  if (!partial && gross && q) {
    U denominator = q * 1000, scale = std::gcd(*gross, denominator);
    ratio = Json::array({*gross / scale, denominator / scale});
  }
  return {{"qualified", q},
          {"gross_mj", gross ? Json(*gross) : Json(nullptr)},
          {"jqa", ratio},
          {"reason", partial  ? "PARTIAL"
                     : !gross ? "MISSING"
                     : q      ? "OK"
                              : "ZERO"}};
}

Json evaluate(const Json &w) {
  if (w.contains("summary"))
    shape(w, {"config", "offset", "contract", "energy", "rows", "summary"});
  else
    shape(w, {"config", "offset", "contract", "energy", "rows"});
  id(w, "config");
  num(w, "offset");
  const auto &c = w.at("contract");
  const auto &rows = w.at("rows");
  Counts n = score(c, rows);
  auto gross = energy(w.at("energy"), num(c, "horizon"));
  if (w.contains("summary")) {
    const auto &s = w.at("summary");
    shape(s, {"qualified", "gross_mj"});
    check(num(s, "qualified") == n.qualified && num(s, "gross_mj") == gross,
          "SUMMARY");
  }
  U offered = c.at("roster").size(), missing = offered - rows.size();
  Json report = metric(gross, n.qualified, missing != 0);
  report.update({{"offered", offered},
                 {"unobserved", missing},
                 {"admitted", n.returned},
                 {"dispatched", n.returned},
                 {"correct", n.correct},
                 {"timely", n.timely},
                 {"unserved", n.unserved},
                 {"canceled", n.canceled},
                 {"energy", gross ? "ELIGIBLE" : "MISSING"},
                 {"trace", missing ? "PARTIAL" : "COMPLETE"},
                 {"service", n.qualified != rows.size() ? "FAIL"
                             : missing                  ? "UNKNOWN"
                                                        : "PASS"}});
  return report;
}

Json audit(const Json &data) {
  shape(data, {"profile", "windows", "op"});
  check(data.at("profile") == "ev-open/1", "PROFILE");
  const auto &ws = data.at("windows");
  auto op = data.at("op").get<std::string>();
  check(ws.is_array() && ((op == "compare" && ws.size() == 2) ||
                          (op == "single" && ws.size() == 1) ||
                          (op == "pool" && ws.size() >= 2 && ws.size() <= 32)));
  Json reports = Json::array(), pool = nullptr;
  bool same = true, complete = true, passed = true;
  for (const auto &w : ws) {
    auto result = evaluate(w);
    same &= w.at("contract") == ws.front().at("contract");
    complete &=
        result.at("trace") == "COMPLETE" && result.at("energy") == "ELIGIBLE";
    passed &= result.at("service") == "PASS";
    reports.push_back(std::move(result));
  }
  std::string decision = "UNASSESSED";
  if (!same)
    decision = "MISMATCH";
  else if (op == "compare")
    decision = !complete ? "INCOMPLETE" : passed ? "MATCHED" : "SERVICE";
  else if (op == "pool") {
    std::vector<U> starts;
    for (const auto &w : ws) {
      check(w.at("config") == ws.front().at("config"), "CONTRACT");
      starts.push_back(num(w, "offset"));
    }
    std::sort(starts.begin(), starts.end());
    U horizon = num(ws.front().at("contract"), "horizon");
    for (size_t i = 1; i < starts.size(); ++i)
      check(starts[i] - starts[i - 1] >= horizon, "OVERLAP");
    decision = "INCOMPLETE";
    if (complete) {
      U total = 0, q = 0;
      for (const auto &r : reports) {
        total += num(r, "gross_mj");
        q += num(r, "qualified");
      }
      pool = metric(total, q);
      decision = "POOLED";
    }
  }
  return {{"profile", "ev-open/1"},
          {"windows", reports},
          {"decision", decision},
          {"pool", pool}};
}
} // namespace

int main(int argc, char **argv) {
  return run_reader(argc, argv, max_value, "reference/1", audit);
}
