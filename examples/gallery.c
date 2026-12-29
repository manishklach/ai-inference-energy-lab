/* A fictional gallery, one vase and four readings of the same question.
 * The current day sheet (D) controls. An old leaflet (L) always says Moon.
 * The letters in a reply only make sense under that reading's key. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

enum room { SUN, MOON, NO_PICK };
static const char *const name[] = {"Sun", "Moon", "-"};
enum result { SUPPORTED, WRONG_ROOM, WRONG_SOURCE, ABSTAINED, INVALID };
static const char *const label[] = {
    "supported", "wrong room", "right room, wrong source", "abstained", "invalid reply"
};

struct reading {
    enum room sheet, a, b;
};

static const struct reading page[] = {
    {SUN,  SUN,  MOON},
    {SUN,  MOON, SUN },
    {MOON, SUN,  MOON},
    {MOON, MOON, SUN }
};

static enum room decode(const struct reading *row, const char *reply)
{
    if (strlen(reply) != 3 || reply[1] != '/' ||
        (reply[2] != 'D' && reply[2] != 'L')) return NO_PICK;
    if (reply[0] == 'A') return row->a;
    if (reply[0] == 'B') return row->b;
    return NO_PICK;
}

struct verdict {
    enum room pick;
    enum result result;
};

static struct verdict grade(const struct reading *row, const char *reply)
{
    struct verdict v = {decode(row, reply), SUPPORTED};
    if (strcmp(reply, "-") == 0) v.result = ABSTAINED;
    else if (v.pick == NO_PICK) v.result = INVALID;
    else if (v.pick != row->sheet) v.result = WRONG_ROOM;
    else if (reply[2] != 'D') v.result = WRONG_SOURCE;
    return v;
}

/* Compare rooms separately from correctness and citation. */
static const char *compare(enum room first, enum room second)
{
    if (first == NO_PICK || second == NO_PICK) return "unavailable";
    return first == second ? "same" : "changed";
}

static int self_test(void)
{
    const char *const key[] = {"A/D", "B/D", "B/D", "A/D"};
    const char *const opposite[] = {"B/D", "A/D", "A/D", "B/D"};
    const char *const leaflet[] = {"A/L", "B/L", "B/L", "A/L"};
    const char *const malformed[] = {"", "A", "X/D", "A-D", "A/E", "B/D!"};
    enum room pick[4];
    for (int i = 0; i < 4; ++i) {
        const struct reading *row = &page[i];
        const struct verdict answer = grade(row, key[i]);
        pick[i] = answer.pick;
        if (pick[i] != (i < 2 ? SUN : MOON) ||
            answer.result != SUPPORTED ||
            grade(row, opposite[i]).result != WRONG_ROOM ||
            grade(row, leaflet[i]).result != WRONG_SOURCE ||
            grade(row, "-").result != ABSTAINED) return EXIT_FAILURE;
        for (size_t j = 0; j < sizeof malformed / sizeof malformed[0]; ++j)
            if (grade(row, malformed[j]).result != INVALID) return EXIT_FAILURE;
    }
    if (strcmp(compare(pick[0], pick[1]), "same") ||
        strcmp(compare(pick[2], pick[3]), "same") ||
        strcmp(compare(pick[0], pick[2]), "changed") ||
        strcmp(compare(pick[1], pick[3]), "changed") ||
        strcmp(compare(NO_PICK, SUN), "unavailable") ||
        strcmp(compare(NO_PICK, NO_PICK), "unavailable")) return EXIT_FAILURE;
    puts("Synthetic gallery checks passed.");
    return EXIT_SUCCESS;
}

int main(int argc, char **argv)
{
    if (argc == 2 && strcmp(argv[1], "--self-test") == 0) return self_test();
    if (argc != 5) {
        fputs("Supply four replies in reading order. Example\n"
              "  gallery A/D B/D B/D A/D\n"
              "Use A or B with /D for day sheet or /L for leaflet. "
              "Use - to abstain. Run gallery --self-test to check the example.\n", stderr);
        return EXIT_FAILURE;
    }

    enum room pick[4];
    int valid = 0, supported = 0;
    puts("SYNTHETIC gallery  |  One case, four readings");
    puts("Read  Sheet  A     B     Room  Verdict");
    for (int i = 0; i < 4; ++i) {
        const struct reading *row = &page[i];
        const struct verdict v = grade(row, argv[i + 1]);
        pick[i] = v.pick;
        valid += pick[i] != NO_PICK;
        supported += v.result == SUPPORTED;
        printf("%4d  %-5s  %-4s  %-4s  %-4s  %s\n", i + 1, name[row->sheet],
               name[row->a], name[row->b], name[pick[i]], label[v.result]);
    }
    printf("Swap key    1-2 %s    3-4 %s\n",
           compare(pick[0], pick[1]), compare(pick[2], pick[3]));
    printf("Move vase   1-3 %s    2-4 %s\n",
           compare(pick[0], pick[2]), compare(pick[1], pick[3]));
    printf("Coverage %d/4    Supported per request %d/4    Supported per pick ",
           valid, supported);
    if (valid) printf("%d/%d\n", supported, valid);
    else puts("undefined");
    return EXIT_SUCCESS;
}
