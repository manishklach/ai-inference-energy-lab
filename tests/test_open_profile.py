import hashlib, itertools, json, runpy, unittest
from pathlib import Path
from energybench.traffic import aggregate_jqa
from tools.useful_work_demo import generate
from tools.audit_useful_work import audit, replay, score

V = Path(__file__).resolve().parents[1] / "verification"
kit = runpy.run_path(str(V / "conformance.py"))
ref = kit["ref"]


def sample(case="boundary"):
    return json.loads((V / "cases" / (case + ".json")).read_bytes())


def pinned(raw):
    return ref["audit"](raw, hashlib.sha256(raw).hexdigest())


class OpenProfile(unittest.TestCase):
    def test_kit(self):
        actual = kit["results"]()
        self.assertGreaterEqual(kit["check"](actual), 21)
        actual["boundary"]["windows"][0]["qualified"] = True
        with self.assertRaisesRegex(ValueError, "boundary"):
            kit["check"](actual)
        self.assertEqual(actual["missing"]["windows"][0]["service"], "FAIL")
        self.assertEqual(actual["drift"]["decision"], "MISMATCH")

    def test_hostile(self):
        base = json.dumps(sample()).encode()
        for value in [
            b"true",
            b"-1",
            b"1.5",
            b"Infinity",
            b"NaN",
            b"1000000001",
            b'0, "due":1',
        ]:
            self.assertIn(
                "error", pinned(base.replace(b'"due": 1', b'"due": ' + value))
            )
        for raw in (
            b"[" * 5000,
            b" " * 1048577,
            base.replace(b"mJ", b"kJ"),
            base.replace(b"open/1", b"open/2"),
            base.replace(b'"stop": 10', b'"stop": 9'),
            base.replace(b'"dispatch": 2', b'"dispatch": 0'),
        ):
            self.assertIn("error", pinned(raw))

    def test_exact_pool(self):
        for name, value in [
            ("weighted", [25, 2]),
            ("keep-zero", [15, 1]),
            ("all-zero", None),
        ]:
            data = sample(name)
            for windows in itertools.permutations(data["windows"]):
                result = pinned(json.dumps(dict(data, windows=windows)).encode())
                self.assertEqual(result["pool"]["jqa"], value)
                self.assertEqual(
                    aggregate_jqa(
                        [
                            dict(
                                domain="simulation",
                                eligible_j=r["gross_mj"] / 1000,
                                qualified=r["qualified"],
                            )
                            for r in result["windows"]
                        ]
                    ),
                    value[0] / value[1] if value else None,
                )
            data["windows"][0]["energy"] = None
            self.assertEqual(
                pinned(json.dumps(data).encode())["decision"], "INCOMPLETE"
            )

    def test_overlap_with_public_script(self):
        record = audit(json.loads(json.dumps(generate())))
        for limit in (500, 550):
            for name, demo in record["services"].items():
                w = sample()["windows"][0]
                c = w["contract"]
                c.update(deadline=limit, ttft=200, horizon=12000, roster=[])
                w["rows"] = []
                for r in demo["requests"]:
                    i = r["id"]
                    tokens = demo["outputs"][str(i)]
                    self.assertEqual(tokens[1:], [[99, True]])
                    c["roster"].append(
                        dict(id=str(i), input=i, due=r["due_ns"] // 1000000)
                    )
                    # Synthetic instantaneous dispatch for the projection only.
                    w["rows"].append(
                        dict(
                            id=str(i),
                            admit=r["admission_ns"] // 1000000,
                            dispatch=r["admission_ns"] // 1000000,
                            first=r["first_ns"] // 1000000,
                            end=r["completion_ns"] // 1000000,
                            status="returned",
                            answer=tokens[0][0],
                        )
                    )
                m = demo["board_observation"]
                w["energy"] = [
                    dict(start=0, stop=12000, mj=m["end_mj"] - m["start_mj"])
                ]
                result = ref["window"](w)
                expected = replay(record, limit)[name]
                self.assertEqual(result["qualified"], len(expected["ids"]))
                self.assertEqual(result["jqa"][0] / result["jqa"][1], expected["jqa"])
                if limit == 500:
                    self.assertEqual(result["qualified"], demo["qualified"])

    def test_exhaustive_deadlines(self):
        w = sample()["windows"][0]
        w["contract"].update(ttft=200, deadline=500, horizon=5000)
        w["energy"][0]["stop"] = 5000
        for i, first, end, answer in itertools.product(
            (1, 2, 3), (199, 200, 201), (499, 500, 501), (2, 3, 4)
        ):
            due = (i - 1) * 1000
            w["contract"]["roster"][0].update(input=i, due=due)
            w["rows"][0].update(
                admit=due + 1,
                dispatch=due + 2,
                first=due + first,
                end=due + end,
                answer=answer,
            )
            got = ref["window"](w)
            row = dict(
                id=i,
                first_ns=(due + first) * 1000000,
                completion_ns=(due + end) * 1000000,
            )
            expected = score(row, [[answer, False], [99, True]], 500)
            self.assertEqual(
                tuple(got[k] for k in ("correct", "timely", "qualified")), expected
            )
