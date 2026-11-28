#include <iostream>

#include <bnspellnum/bnspellnum.hpp>

int main() {
  std::cout << bnspellnum::words(1250000) << "\n"          // বারো লাখ পঞ্চাশ হাজার
            << bnspellnum::currency("1250.50") << "\n"     // এক হাজার দুইশো পঞ্চাশ টাকা পঞ্চাশ পয়সা
            << bnspellnum::year(1971) << "\n"              // উনিশশো একাত্তর
            << bnspellnum::date(28, 11) << "\n"            // আঠাশে নভেম্বর
            << bnspellnum::to_bn_digits("2026") << "\n";   // ২০২৬
}
