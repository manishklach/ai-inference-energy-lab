/* Synthetic lantern parade. Score four supplied replies, without a model.
 * The two rows in each pair differ only in the verb. */
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct reading {
    const char *sentence;
    const char *leader;
    const char *lantern;
};

static const struct reading key[] = {
    {"Ari precedes Bo.", "Ari", "star"},
    {"Ari follows Bo.",  "Bo",  "moon"},
    {"Bo precedes Ari.", "Bo",  "moon"},
    {"Bo follows Ari.",  "Ari", "star"}
};

enum status { SCORED, ABSTAINED, INVALID };
static const char *const label[] = {"scored", "abstained", "invalid"};

struct score {
    bool evidence, answer;
    enum status status;
};

static struct score grade(const struct reading *row, const char *reply)
{
    if (strcmp(reply, "-") == 0) return (struct score){false, false, ABSTAINED};

    const char *slash = strchr(reply, '/');
    if (slash == NULL ||
        (strncmp(reply, "Ari/", 4) && strncmp(reply, "Bo/", 3)) ||
        (strcmp(slash + 1, "star") && strcmp(slash + 1, "moon")))
        return (struct score){false, false, INVALID};

    bool evidence = strncmp(reply, row->leader, strlen(row->leader)) == 0;
    bool answer = strcmp(slash + 1, row->lantern) == 0;
    return (struct score){evidence, answer, SCORED};
}

int main(int argc, char **argv)
{
    const int count = (int)(sizeof key / sizeof key[0]);
    if (argc != count + 1) {
        fputs("Supply four replies in reading order, each Ari or Bo followed by "
              "/star or /moon. Use - to abstain.\n"
              "Example: parade Ari/star Ari/moon Ari/moon Ari/star\n", stderr);
        return EXIT_FAILURE;
    }

    int evidence = 0, answers = 0, joint = 0, pairs = 0;
    bool first = false;
    puts("SYNTHETIC lantern parade");
    puts("Reading             Reply        Leader  Lantern  Both  Status");
    for (int i = 0; i < count; ++i) {
        const struct score s = grade(&key[i], argv[i + 1]);
        bool both = s.evidence && s.answer;
        evidence += s.evidence;
        answers += s.answer;
        joint += both;
        if (i % 2 == 0) first = both;
        else pairs += first && both;
        printf("%d  %-17s%-13s%-8d%-9d%-6d%s\n", i + 1, key[i].sentence,
               s.status == INVALID ? "?" : argv[i + 1],
               s.evidence, s.answer, both, label[s.status]);
    }
    printf("Leader %d/%d   Lantern %d/%d   Both %d/%d   Complete pairs %d/%d\n",
           evidence, count, answers, count, joint, count, pairs, count / 2);
    return EXIT_SUCCESS;
}
