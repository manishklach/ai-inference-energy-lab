/* Fixed synthetic examples from the board guide, pages 10 and 13. */
#include <stdio.h>

struct reading {
    int second, slot12, slot3, lead_a, lead_b;
};

static int watts(struct reading r)
{
    return r.slot12 + r.slot3 + r.lead_a + r.lead_b;
}

static void compare(const char *source, double estimate, double reference)
{
    printf("%s %.0f J (%+.1f%% vs rails)\n", source, estimate,
           100 * (estimate - reference) / reference);
}

static void four_seconds(void)
{
    const struct reading samples[] = {
        {0, 12, 1,  24,  23},
        {1, 32, 2, 134, 132},
        {2, 36, 2, 142, 140},
        {3, 30, 2, 125, 123},
        {4, 12, 1,  24,  23}
    };
    const size_t count = sizeof samples / sizeof samples[0];
    const int duration = samples[count - 1].second - samples[0].second;
    const int start_mj = 2000000, end_mj = 2912000;
    const int output_tokens = 400;
    double joules = 0;

    puts("Synthetic board readings (page 10)");
    for (size_t i = 1; i < count; ++i) {
        struct reading a = samples[i - 1], b = samples[i];
        double area = (watts(a) + watts(b)) * (b.second - a.second) / 2.0;
        printf("%d-%d s  %3d -> %3d W  %3.0f J\n",
               a.second, b.second, watts(a), watts(b), area);
        joules += area;
    }
    printf("Rails %.0f J, mean %.0f W, %.1f J/output token\n",
           joules, joules / duration, joules / output_tokens);
    compare("Counter", (end_mj - start_mj) / 1000.0, joules);
    compare("Sampled power (given)", 936, joules);
}

struct session {
    int load, preparation, service, recovery, qualified, offered;
};

static int report(char label, struct session s)
{
    int total = s.load + s.preparation + s.service + s.recovery;
    printf("%c  %d J service, %d J total, %d/%d qualified, ",
           label, s.service, total, s.qualified, s.offered);
    if (s.qualified)
        printf("%.2f J/qualified answer\n", (double)total / s.qualified);
    else
        puts("J/qualified answer undefined");
    return total;
}

int main(void)
{
    const struct session a = {200,   0, 960, 100, 18, 20};
    const struct session b = {200, 180, 840, 120, 17, 20};

    four_seconds();
    puts("\nSynthetic sessions (page 13)");
    int total_a = report('A', a);
    int total_b = report('B', b);
    printf("B minus A  %+d J service, %+d J total\n",
           b.service - a.service, total_b - total_a);
    return 0;
}
