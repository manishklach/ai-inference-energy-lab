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

/* Both requests arrive at t=0. Each stream has its own cached prefix.
   Power is for the entire device. Use the union of overlapping time. */
enum { HORIZON_MS = 120, TAIL_W = 20 };
struct stream {
    int start, first, end;
    int prompt, reused, output;
};
struct schedule {
    const char *name;
    int watts;
    struct stream agent[2];
};
static const struct schedule schedules[] = {
    {"Serial",  60, {{0,10,50,100,64,4}, {50,60,100,100,64,4}}},
    {"Overlap",120, {{0,15,60,100,64,4}, { 0,15, 60,100,64,4}}}
};

static int meter(int due, int test) {
    const int expected_mj[] = {6400,8400};
    const int expected_first_sum[] = {70,30};
    for (int i = 0; i < 2; i++) {
        const struct schedule *s = &schedules[i];
        struct example tasks[] = {examples[0], {"4","10","6",0}};
        int finish = 0, first_sum = 0, input = 0, retained = 0, tokens = 0, good = 0;
        for (int j = 0; j < 2; j++) {
            struct stream r = s->agent[j];
            if (r.start < 0 || r.start > finish || r.start > r.first ||
                r.first > r.end || r.end > HORIZON_MS || r.output <= 0 ||
                r.reused < 0 || r.reused > r.prompt) return 1;
            if (finish < r.end) finish = r.end;
            first_sum += r.first;
            input += r.prompt;
            retained += r.reused;
            tokens += r.output;
            tasks[j].ms = r.end;
            good += score(tasks[j], due) == GOOD;
        }
        int service = s->watts * finish; /* W times ms gives mJ. */
        int total = service + TAIL_W * (HORIZON_MS - finish);
        if (test) {
            if (first_sum != expected_first_sum[i] || total != expected_mj[i] ||
                input != 200 || retained != 128 || tokens != 8 || good != i + 1)
                return 1;
        } else {
            printf("%s  TTFT %.1f ms  KV %d/%d  prefill %d  output %d\n",
                   s->name, first_sum / 2.0, retained, input, input-retained, tokens);
            printf("service %d W  %.2f J  %.3f J/token  %.2f J/request\n",
                   s->watts, service / 1000.0, service / (1000.0 * tokens), service / 2000.0);
            printf("window %.2f J  qualified %d/2  ", total / 1000.0, good);
            if (good) printf("%.2f J/qualified\n", total / (1000.0 * good));
            else puts("J/qualified unavailable");
        }
    }
    return 0;
}

int main(int argc, char **argv) {
    int due = 75;
    if (argc == 2 && !strcmp(argv[1], "--self-test"))
        return meter(due, 1) || replay(due, 1);
    int accounting = argc >= 2 && !strcmp(argv[1], "--meter");
    int pos = 1 + accounting;
    if (argc > pos+1 || (argc == pos+1 && (!*argv[pos] || strlen(argv[pos]) > 4 ||
        strspn(argv[pos], "0123456789") != strlen(argv[pos])))) {
        fputs("usage: tide [--meter] [deadline_ms (0-9999)] or tide --self-test\n", stderr);
        return 2;
    }
    if (argc == pos+1) due = atoi(argv[pos]);
    return accounting ? meter(due, 0) : replay(due, 0);
}
