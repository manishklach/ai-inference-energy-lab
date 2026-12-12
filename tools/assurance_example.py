"""Synthetic CPU illustration. No provider, model or meter access."""
import json


def assess(guest, answers, samples):
    if guest != "example-device-A":
        return ["rejected", "unobserved", None]
    if answers != [[7, 8], [9]]:
        return ["admitted", "incorrect", None]
    joules = None
    if len(samples) == 2 and [t for t, _ in samples] == [0, 2]:
        joules = 2 * (samples[0][1] + samples[1][1]) / 2
    return ["admitted", "correct", joules]


if __name__ == "__main__":
    a = "example-device-A"
    good = [[7, 8], [9]]
    readings = [(0, 120), (2, 120)]
    results = [assess(a, good, readings), assess(a, good, readings[:1]),
               assess("example-device-B", good, readings), assess(a, [[8, 7], [9]], readings)]
    assert results == [["admitted", "correct", 240], ["admitted", "correct", None],
                       ["rejected", "unobserved", None], ["admitted", "incorrect", None]]
    print(json.dumps(results))
