"""Invented examples and costs. No external services, credentials or GPU."""
import json


def one_object(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("duplicate field")
    return dict(pairs)


def exact(text):
    try:
        obj = json.loads(text, object_pairs_hook=one_object)
    except ValueError:
        return False
    return (type(obj) is dict and set(obj) == {"count"}
            and type(obj["count"]) is int and obj["count"] == 12)


def demo():
    results = {}
    for name, answer, joules in (
        ("A", '{"count":12}', 6),
        ("B", '{"count":12,"note":"unverified"}', 4),
    ):
        naive = "12" in answer
        valid = exact(answer)
        results[name] = dict(output=answer, synthetic_j=joules, naive_pass=naive,
                             schema_pass=valid, naive_j_per_success=joules if naive else None,
                             corrected_j_per_success=joules if valid else None)
    assert results["B"]["naive_pass"] and not results["B"]["schema_pass"]
    assert exact(' { "count" : 12 } ')
    assert not any(exact(s) for s in ['{"count":12.0}', '{"count":12,"count":12}', "12", "{}"])
    return results


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
