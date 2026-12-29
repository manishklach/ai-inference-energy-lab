/* Synthetic tide-gauge exercise. All times are inputs, never measurements. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum verdict { GOOD, LATE, WRONG, REVIEW, UNSUPPORTED, MISSED };
static const char *label[] = {
    "qualified", "late", "wrong", "review", "unsupported", "missed"
};

/* Heights in cm relative to the same datum. A blank is an absent reading. */
struct example {
    const char *start, *end, *answer;
    int ms;
};
static const struct example examples[] = {
    {"-9", "-16", "-7", 75},
    {"-9", "-16", "7", 28},
    {"-9",  "-9", "0", 76},
    {"-9",    "", "0", 19},
    {"-9",    "", "?", 17}
};

static enum verdict score(struct example row, int due) {
    /* This example trusts only the small integer literals above. */
    if (!*row.start || !*row.end)
        return strcmp(row.answer, "?") ? UNSUPPORTED : REVIEW;
    if (!strcmp(row.answer, "?")) return MISSED;
    if (atoi(row.end) - atoi(row.start) != atoi(row.answer)) return WRONG;
    return row.ms <= due ? GOOD : LATE;
}

struct observation { char agent; int ms; };
static const struct observation orders[][2] = {
    {{'A', 95}, {'B', 45}},
    {{'B', 90}, {'A', 40}}
};

static int replay(int due, int test) {
    const enum verdict expected[] = {GOOD, WRONG, LATE, UNSUPPORTED, REVIEW};
    int sum[2] = {0}, on_time[2] = {0};
    for (size_t i = 0; i < sizeof examples / sizeof examples[0]; ++i) {
        enum verdict got = score(examples[i], due);
        if (test && got != expected[i]) return 1;
        if (!test) printf("%zu  %s\n", i + 1, label[got]);
    }
    for (int i = 0; i < 2; ++i) {
        for (int j = 0; j < 2; ++j) {
            struct observation x = orders[i][j];
            int agent = x.agent == 'B';
            sum[agent] += x.ms;
            on_time[agent] += x.ms <= due;
        }
    }
    if (test) {
        if (sum[0] != 135 || sum[1] != 135 || on_time[0] != 1 || on_time[1] != 1)
            return 1;
        if (score(examples[2], 76) != GOOD || score(examples[0], 74) != LATE)
            return 1;
        if (score((struct example){"-8","2","10",1}, due) != GOOD ||
            score((struct example){"0","0","?",1}, due) != MISSED)
            return 1;
        puts("Synthetic checks passed.");
    } else {
        for (int i = 0; i < 2; ++i)
            printf("%c  mean %.1f ms  qualified %d/2\n", "AB"[i], sum[i]/2.0, on_time[i]);
    }
    return 0;
}

int main(int argc, char **argv) {
    int due = 75;
    if (argc == 2 && !strcmp(argv[1], "--self-test")) return replay(due, 1);
    if (argc > 2 || (argc == 2 && (!*argv[1] || strlen(argv[1]) > 4 ||
        strspn(argv[1], "0123456789") != strlen(argv[1])))) {
        fputs("usage: tide [deadline_ms (0-9999) | --self-test]\n", stderr);
        return 2;
    }
    if (argc == 2) due = atoi(argv[1]);
    return replay(due, 0);
}
