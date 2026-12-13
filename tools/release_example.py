"""Synthetic methods demonstration. No device access, live policy or model required."""
import json
from fractions import Fraction

def compare(baseline, candidate, minimum=95):
    """One matched synthetic window per arm. Inputs are gross board joules."""
    def score(arm):
        n, qualified, joules, covered = arm
        if (type(n) is not int or type(qualified) is not int or
                not 0 <= qualified <= n or n == 0 or type(covered) is not bool or
                type(joules) is not int or joules <= 0):
            raise ValueError("invalid synthetic window")
        return dict(attempted=n, qualified=qualified, service=qualified >= minimum,
                    j_per_qualified=round(float(Fraction(joules, qualified)), 2)
                    if covered and qualified else None)
    if baseline[0] != candidate[0]:
        raise ValueError("unmatched attempts")
    a, b = score(baseline), score(candidate)
    return dict(source="synthetic", baseline=a, candidate=b,
                energy_ratio_available=all(x["j_per_qualified"] is not None for x in (a,b)),
                service_gate="BLOCK" if not b["service"] else "NEEDS_REVIEW",
                physical_calibration=False, deployed=False)

if __name__ == "__main__":
    reference = (100, 95, 1000, True)
    result = compare(reference, (100, 85, 900, True))
    assert result["baseline"]["j_per_qualified"] == 10.53
    assert result["candidate"]["j_per_qualified"] == 10.59
    assert result["service_gate"] == "BLOCK"
    missing = compare(reference, (100, 95, 900, False))
    assert not missing["energy_ratio_available"]
    assert compare(reference, (100, 0, 900, True))["candidate"]["j_per_qualified"] is None
    print(json.dumps([result, missing], indent=2))
