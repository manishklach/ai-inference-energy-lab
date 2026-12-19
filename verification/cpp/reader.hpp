#pragma once
// Standalone ev-open/1 reader. Only the exchange format is shared.
#include <algorithm>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <map>
#include <nlohmann/json.hpp>
#include <numeric>
#include <openssl/evp.h>
#include <optional>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using Json = nlohmann::json;
using U = std::uint64_t;

constexpr size_t max_bytes = 1 << 20;
struct Invalid {
  const char *code;
};
void check(bool ok, const char *code = "FORMAT") {
  if (!ok)
    throw Invalid{code};
}

std::string digest(const std::string &bytes) {
  unsigned char hash[EVP_MAX_MD_SIZE];
  unsigned len = 0;
  if (EVP_Digest(bytes.data(), bytes.size(), hash, &len, EVP_sha256(),
                 nullptr) != 1 ||
      len != 32)
    throw std::runtime_error("SHA-256 unavailable");
  const char *hex = "0123456789abcdef";
  std::string out;
  for (unsigned i = 0; i < len; ++i) {
    out += hex[hash[i] >> 4];
    out += hex[hash[i] & 15];
  }
  return out;
}

Json decode(const std::string &raw, U max_value) {
  // Reject extensions accepted by some JSON parsers, before constructing a DOM.
  check(raw.compare(0, 3, "\xef\xbb\xbf") != 0 &&
        raw.find('\0') == std::string::npos);
  std::vector<std::set<std::string>> keys;
  using Event = Json::parse_event_t;
  return Json::parse(raw, [&](int depth, Event event, Json &value) {
    check(depth <= 32);
    if (event == Event::object_start)
      keys.emplace_back();
    if (event == Event::key)
      check(keys.back().insert(value.get<std::string>()).second, "KEY");
    if (event == Event::object_end)
      keys.pop_back();
    if (event == Event::value && value.is_number())
      check(value.is_number_unsigned() && value.get<U>() <= max_value);
    return true;
  });
}

void shape(const Json &obj, std::initializer_list<const char *> names) {
  check(obj.is_object() && obj.size() == names.size());
  for (auto key : names)
    check(obj.contains(key));
}
U num(const Json &obj, const char *key) {
  const auto &n = obj.at(key);
  check(n.is_number_unsigned());
  return n.get<U>();
}
int run_reader(int argc, char **argv, U max_value, const char *version,
               Json (*audit)(const Json &)) {
  if (argc != 4 || std::string(argv[2]) != "--pin" ||
      std::string(argv[3]).size() != 64 ||
      std::string(argv[3]).find_first_not_of("0123456789abcdef") !=
          std::string::npos) {
    std::cerr << "usage: verifier FILE --pin SHA256\n";
    return 2;
  }
  std::ifstream in(argv[1], std::ios::binary);
  std::string bytes(max_bytes + 1, '\0');
  in.read(bytes.data(), bytes.size());
  if (!in.eof() || in.bad() ||
      in.gcount() > static_cast<std::streamsize>(max_bytes)) {
    std::cerr << "unreadable or oversized input\n";
    return 2;
  }
  bytes.resize(in.gcount());
  try {
    auto observed = digest(bytes);
    bool match = observed == argv[3];
    Json out = {{"expected", argv[3]},
                {"observed", observed},
                {"integrity", match ? "MATCH" : "FAIL"},
                {"verifier", version}};
    try {
      check(match, "PIN");
      out.update(audit(decode(bytes, max_value)));
    } catch (const Invalid &e) {
      out["error"] = e.code;
    } catch (const Json::exception &) {
      out["error"] = "FORMAT";
    }
    std::cout << out.dump() << '\n';
    return out.contains("error") ? 1 : 0;
  } catch (const std::exception &) {
    std::cerr << "verifier unavailable\n";
    return 2;
  }
}

} // namespace
