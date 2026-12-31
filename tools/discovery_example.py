"""Three synthetic decisions. No hardware, network or deployment access."""
import json

if __package__:
    from .assurance_example import assess
    from .release_example import compare
    from .useful_work import exact
else:
    from assurance_example import assess
    from release_example import compare
    from useful_work import exact


def trial(text, watts, complete=True):
    """Use whole watts and a two-second trapezoid for this teaching fixture."""
    if type(watts) is not int or watts <= 0 or type(complete) is not bool:
        raise ValueError("expected positive integer watts and boolean coverage")
    readings = [(0, watts), (2, watts)] if complete else [(0, watts)]
    # These fixed tokens exercise the meter harness only. Grade the JSON separately.
    host, tokens, joules = assess("example-device-A", [[7, 8], [9]], readings)
    if (host, tokens) != ("admitted", "correct"):
        raise ValueError("invalid control")
    if joules is not None and joules != 2 * watts:
        raise ValueError("unexpected integral")
    return {"accepted": exact(text), "window_j": None if joules is None else int(joules)}


def investigate(candidate):
    baseline = trial('{"count":12}', 10)
    result = {"source": "synthetic", "baseline": baseline, "candidate": candidate,
              "deployment": False, "physical_accuracy": "unknown"}
    if type(candidate["accepted"]) is not bool:
        raise ValueError("expected boolean grade")
    if candidate["window_j"] is not None:
        def arm(row):
            return (1, int(row["accepted"]), row["window_j"], True)
        result["comparison"] = compare(arm(baseline), arm(candidate), minimum=1)
    # Loss of coverage cannot erase an independently observed service failure.
    if not candidate["accepted"]:
        return dict(result, decision="REJECT", next_test="restore answer contract")
    if candidate["window_j"] is None:
        return dict(result, decision="ABSTAIN", next_test="restore endpoint coverage")
    if candidate["window_j"] >= baseline["window_j"]:
        return dict(result, decision="NO_GAIN", next_test="check preparation costs")
    return dict(result, decision="REPLICATE",
                next_test="balance order on independent installations")


def examples():
    return [investigate(trial(text, 7, complete)) for text, complete in (
        ('{"count":"12"}', True), ('{"count":12}', False), ('{"count":12}', True))]


if __name__ == "__main__":
    print(json.dumps(examples(), indent=2, allow_nan=False))
