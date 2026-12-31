/* Independent C11 reference for Outcome Lab. Equal-window hypothetical
   change in total energy, expressed as nonnegative basis points. */
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int parse(const char *s, long long *value) {
    if (!s[0] || s[strspn(s, "0123456789")]) return 0;
    errno = 0;
    *value = strtoll(s, NULL, 10);
    return !errno && *value <= 1000000000LL;
}

int main(int argc, char **argv) {
    long long before, after, bp;
    if (argc != 4 || !parse(argv[1], &before) || !parse(argv[2], &after)
        || !parse(argv[3], &bp) || bp > 10000) {
        fputs("Usage: outcome BEFORE AFTER EXTRA_BP\n"
              "Counts 0..1000000000, energy increment 0..10000 basis points.\n", stderr);
        return 2;
    }
    if (!before || !after) {
        puts("UNDEFINED: no exact outcomes in one or both windows");
        return 0;
    }
    /* Compare without rounding. Bounds above keep both products <= 2e13. */
    long long left = (10000 + bp) * before, right = 10000 * after;
    printf("%s break_even_pct=%.6f energy_per_exact_change_pct=%.6f\n",
           left < right ? "LOWER" : left == right ? "TIE" : "HIGHER",
           100.0 * (after - before) / before, 100.0 * (left - right) / right);
    return 0;
}
