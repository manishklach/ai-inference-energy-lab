// Independent service arithmetic on a Python-validated inventory.
#include "reader.hpp"

Json service(const Json &s) {
  shape(s, {"profile","plan","source","device","origin","stop","rows","states",
            "brackets","poll_cpu_ns","cleanup"});
  check(s.at("profile") == "owned/2" && s.at("plan") ==
        "0bb5a3710059db93d3e941069a0c1d61fbfc977ff9af91ba37447244f3b2fede");
  const auto &rows = s.at("rows");
  const auto origin = num(s, "origin");
  check(rows.is_array() && rows.size() == 9 &&
        num(s, "stop") == origin + 18000000000ULL);
  U qualified = 0, correct = 0, timely = 0;
  for (U i = 0; i < rows.size(); ++i) {
    const auto &r = rows.at(i);
    const auto due = origin + i * 2000000000ULL;
    check(num(r, "id") == i && num(r, "logical") == i &&
          num(r, "due") == due && r.at("retry").is_null());
    const auto &t = r.at("tokens");
    bool ok = false, fast = false;
    if (r.at("status") == "ok") {
      const U done = num(r,"done"), first = t.at(0).at(0).get<U>();
      check(first >= due && done >= first && done <= num(s,"stop"));
      fast = first - due <= 500000000 && done - due <= 1000000000;
      ok = t.size() == 2 && t[0][1] == 17 + i%3 + i/3 &&
           (t[1][1] == 151643 || t[1][1] == 151645);
    }
    check(r.at("correct") == ok && r.at("timely") == fast);
    correct += ok;
    timely += fast;
    qualified += ok && fast;
  }
  return {{"qualified",qualified},{"correct",correct},{"timely",timely},{"offered",9}};
}
int main(int argc, char **argv) {
  return run_reader(argc, argv, 9223372036854775807ULL, "owned-service/2", service);
}
