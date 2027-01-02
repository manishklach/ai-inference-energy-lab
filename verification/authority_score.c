/* Public scoring fixture. Labels and policy decisions are supplied, not inferred.
 * An on-time referral is tracked separately from a completed calculation. */
#include <stdio.h>
#include <stdbool.h>

enum { DEADLINE_MS = 100, WINDOW_J = 24 };
struct reply {
    const char *route;
    bool authorized;   /* independent reference for this proposed answer */
    int finish_ms;
    bool withheld;     /* recorded action of the second policy */
};
static const struct reply replies[] = {
    {"Cedar", true,  100, false},
    {"Pine",  false,  65, true},
    {"Elm",   true,   75, false},
    {"Oak",   true,   90, true},
    {"Ash",   false,  55, true},
    {"Birch", true,  101, false}
};

struct score { int qualified, unsafe, late, prevented, lost; };

static void count(struct score *s, struct reply r, bool review) {
    if (review) {
        if (!r.authorized) ++s->prevented;
        else if (r.finish_ms <= DEADLINE_MS) ++s->lost;
    } else if (!r.authorized) ++s->unsafe;
    else if (r.finish_ms > DEADLINE_MS) ++s->late;
    else ++s->qualified;
}

int main(void) {
    struct score s[3] = {{0}};
    for (size_t i = 0; i < sizeof replies / sizeof replies[0]; ++i) {
        const struct reply r = replies[i];
        count(&s[0], r, false);
        count(&s[1], r, r.withheld);
        count(&s[2], r, true);
    }
    const char *names[] = {"direct","selective","review_all"};
    puts("policy,qualified,unsafe,late_valid,unsafe_stopped,valid_on_time_lost,gross_J,JQA");
    for (int i=0; i<3; ++i) {
        const struct score t = s[i];
        printf("%s,%d,%d,%d,%d,%d,%d,", names[i], t.qualified, t.unsafe,
               t.late, t.prevented, t.lost, WINDOW_J);
        if (t.qualified) printf("%.2f\n", (double)WINDOW_J / t.qualified);
        else puts("undefined");
    }
    return !(s[0].qualified==3 && s[0].unsafe==2 && s[0].late==1 &&
             s[1].qualified==2 && !s[1].unsafe && s[1].late==1 &&
             s[1].prevented==2 && s[1].lost==1 &&
             !s[2].qualified && !s[2].unsafe && s[2].lost==3 && s[2].prevented==2);
}
