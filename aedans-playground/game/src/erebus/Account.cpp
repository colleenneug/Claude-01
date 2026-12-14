// =============================================================================
//  Account.cpp — account.dat (Account.h): `tag = NAME#1234`, then one
//  `friend = TAG` line per friend.
// =============================================================================

#include "playground/game/erebus/Account.h"

#include <algorithm>
#include <cctype>
#include <format>
#include <fstream>
#include <sstream>

namespace playground::game::erebus {

namespace fs = std::filesystem;

bool Account::isFriend(std::string_view t) const noexcept {
  return std::find(friends.begin(), friends.end(), t) != friends.end();
}

bool Account::toggleFriend(std::string_view t) {
  if (t.empty() || t == tag) return false;
  if (isFriend(t)) {
    std::erase(friends, std::string(t));
    return false;
  }
  friends.emplace_back(t);
  return true;
}

std::string makeGamerTag(std::string_view name, unsigned number) {
  std::string clean;
  for (const char c : name) {
    if (std::isalnum(static_cast<unsigned char>(c)) && clean.size() < 12) {
      clean += static_cast<char>(std::toupper(static_cast<unsigned char>(c)));
    }
  }
  if (clean.empty()) clean = "STRIDER";
  return std::format("{}#{:04}", clean, number % 10000);
}

Result<Account> loadAccount(const fs::path& folder) {
  Account a;
  std::ifstream in(folder / "account.dat");
  if (!in) return a;
  std::string line;
  while (std::getline(in, line)) {
    const usize eq = line.find('=');
    if (eq == std::string::npos) continue;
    auto trim = [](std::string s) {
      while (!s.empty() && std::isspace(static_cast<unsigned char>(s.back()))) s.pop_back();
      while (!s.empty() && std::isspace(static_cast<unsigned char>(s.front()))) s.erase(s.begin());
      return s;
    };
    const std::string key = trim(line.substr(0, eq)), value = trim(line.substr(eq + 1));
    if (key == "tag") a.tag = value;
    else if (key == "friend" && !value.empty() && !a.isFriend(value)) a.friends.push_back(value);
  }
  return a;
}

Status saveAccount(const fs::path& folder, const Account& account) {
  std::error_code ec;
  fs::create_directories(folder, ec);
  std::ostringstream out;
  out << "tag = " << account.tag << "\n";
  for (const std::string& f : account.friends) out << "friend = " << f << "\n";
  const fs::path path = folder / "account.dat", temp = folder / "account.dat.tmp";
  {
    std::ofstream file(temp, std::ios::trunc);
    if (!file) return fail(Errc::IoFailure, "could not write {}", temp.string());
    file << out.str();
    if (!file) return fail(Errc::IoFailure, "could not write {}", temp.string());
  }
  fs::rename(temp, path, ec);
  if (ec) return fail(Errc::IoFailure, "could not save {}: {}", path.string(), ec.message());
  return {};
}

}  // namespace playground::game::erebus
