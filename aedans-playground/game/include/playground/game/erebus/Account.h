#pragma once
// =============================================================================
//  playground/game/erebus/Account.h — who you are online (../cpp/src's
//  account.dat): one per computer, shared by every save slot. A gamer tag,
//  NAME#1234, made once from the first record's name and four random
//  digits, and the friends list (tags).
// =============================================================================

#include "playground/core/Result.h"

#include <filesystem>
#include <string>
#include <string_view>
#include <vector>

namespace playground::game::erebus {

struct Account {
  std::string tag;  // empty: not made yet
  std::vector<std::string> friends;

  [[nodiscard]] bool isFriend(std::string_view tag) const noexcept;
  // Adds or removes; returns whether they are a friend now.
  bool toggleFriend(std::string_view tag);
};

// NAME#1234 from a record's name (letters and digits, upper case, at most
// 12) and a number 0..9999.
[[nodiscard]] std::string makeGamerTag(std::string_view name, unsigned number);

// account.dat in `folder`: missing is an empty account, not an error.
[[nodiscard]] Result<Account> loadAccount(const std::filesystem::path& folder);
[[nodiscard]] Status saveAccount(const std::filesystem::path& folder, const Account& account);

}  // namespace playground::game::erebus
