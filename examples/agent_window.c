/* Synthetic sorter diagnosis. All times are scripted seconds from the start.
 * No model, clock, telemetry or external files are involved. */
#include <stdio.h>
#include <stdlib.h>

enum { WINDOW = 120, MISSING = -1 };

/* Two observers identify a row (N/S) and a column (E/W). A third agent
 * submits a station. The key is available to the scorer even if a clue
 * never arrives. Unseen clues must not qualify a lucky guess. */
struct ticket {
    char key[3];
    int row_at, column_at, pick_at;
    char pick[3];
};

static const struct ticket tickets[] = {
    {"NW",   4,       7,  11, "NW"},
    {"SW",  13,      17,  24, "SE"},
    {"SE",  29,      33,  38, "SE"},
    {"NE",  90, MISSING,  98, "NE"},
    {"SW", 101,     107, 122, "SW"},
    {"NW", 111,     120, 123, "NW"},
};

static int seen(int at, int end)
{
    return at >= 0 && at < end;
}

static void replay(int end)
{
    int replies[WINDOW] = {0};
    int completed = 0, correct = 0, partial = 0;
    int total = 0, last = MISSING, last_correct = MISSING, gap = 0;

    printf("SYNTHETIC sorter diagnosis  [0, %d) seconds\n", end);
    puts("Ticket  Clues  Pick  Outcome");
    for (size_t i = 0; i < sizeof tickets / sizeof tickets[0]; ++i) {
        const struct ticket *t = &tickets[i];
        const int row = seen(t->row_at, end);
        const int col = seen(t->column_at, end);
        const int pick = seen(t->pick_at, end);
        if (!row && !col && !pick) continue;
        if (row) ++replies[t->row_at];
        if (col) ++replies[t->column_at];
        if (pick) ++replies[t->pick_at];

        const char *outcome;
        if (!pick) {
            ++partial;
            outcome = "awaiting pick";
        } else if (!seen(t->row_at, t->pick_at) || !seen(t->column_at, t->pick_at)) {
            ++partial;
            outcome = "missing evidence at pick";
        } else {
            ++completed;
            const int exact = t->pick[0] == t->key[0] && t->pick[1] == t->key[1];
            correct += exact;
            if (exact && t->pick_at > last_correct) last_correct = t->pick_at;
            outcome = exact ? "correct" : "wrong";
        }
        printf("%6zu    %c%c    %s  %s\n", i + 1, row ? t->key[0] : '?',
               col ? t->key[1] : '?', pick ? t->pick : "--", outcome);
    }

    /* A gap needs two replies. Keep the trailing wait separate. */
    for (int at = 0; at < end; ++at) {
        if (!replies[at]) continue;
        total += replies[at];
        if (last != MISSING && at - last > gap) gap = at - last;
        last = at;
    }
    printf("Replies %d    Complete %d    Correct %d    Partial %d\n",
           total, completed, correct, partial);
    printf("Per minute    Replies %.2f    Complete %.2f    Correct %.2f\n",
           60.0 * total / end, 60.0 * completed / end, 60.0 * correct / end);
    if (total >= 2) printf("Longest gap between replies %d s\n", gap);
    if (last != MISSING) printf("Time since last reply %d s\n", end - last);
    if (last_correct != MISSING) printf("Time since last correct pick %d s\n", end - last_correct);
}

int main(int argc, char **argv)
{
    char *tail = NULL;
    const long seconds = argc == 2 ? strtol(argv[1], &tail, 10) : WINDOW;
    if (argc > 2 || (tail && *tail) || seconds < 1 || seconds > WINDOW) {
        fprintf(stderr, "Usage: agent_window [seconds from 1 to %d]\n", WINDOW);
        return EXIT_FAILURE;
    }
    replay((int)seconds);
    return EXIT_SUCCESS;
}
