"""Synthetic decisions. Run from the repository root with Python 3.11."""
import json
from useful_work import exact
from assurance_example import assess
from release_example import compare


def trial(text, watts, complete=True):
    readings = [(0, watts), (2, watts)] if complete else [(0, watts)]
    _, _, joules = assess("example-device-A", [[7, 8], [9]], readings)
    return {"accepted": exact(text), "window_j": joules}


def investigate(candidate):
    baseline = trial('{"count":12}', 10)
    result = {"source": "synthetic", "baseline": baseline, "candidate": candidate,
              "deployment": False, "physical_accuracy": "unknown"}
    if candidate["window_j"] is None:
        return dict(result, decision="ABSTAIN", next_test="restore endpoint coverage")
    def arm(row):
        return (1, int(row["accepted"]), int(row["window_j"]), True)
    evidence = compare(arm(baseline), arm(candidate), minimum=1)
    if evidence["service_gate"] == "BLOCK":
        return dict(result, decision="REJECT", next_test="restore answer contract")
    return dict(result, decision="REPLICATE", comparison=evidence,
                next_test="balance order on independent installations")


if __name__ == "__main__":
    cases = [trial('{"count":"12"}', 7), trial('{"count":12}', 7, False),
             trial('{"count":12}', 7)]
    rows = [investigate(case) for case in cases]
    assert [r["decision"] for r in rows] == ["REJECT", "ABSTAIN", "REPLICATE"]
    assert rows[2]["comparison"]["candidate"]["j_per_qualified"] == 14
    print(json.dumps(rows, indent=2))
