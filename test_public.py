import copy
import json
import unittest
from unittest.mock import patch

from app import app
import verifier as v

ROWS = json.loads(v.DATA.read_bytes())
EXPECTED = ["PASS", "REJECT", "REJECT", "REJECT", "REJECT", "REJECT", "HOLD", "REJECT"]


def submit(row):
    return v.verify(row["source_text"], row["target_text"])


def evaluate(row):
    return v.result("test", v.compare(row))


class PublicTests(unittest.TestCase):
    def test_outcomes_and_replay(self):
        self.assertEqual(len(ROWS), 8)
        self.assertEqual(len({(r['source_text'], r['target_text']) for r in ROWS}), 8)
        for row, decision in zip(ROWS, EXPECTED, strict=True):
            actual = submit(row)
            self.assertEqual(actual["decision"], decision)
            self.assertEqual(actual, submit(row))
            self.assertNotIn("expected", row)

    def test_all_evidence(self):
        for row in ROWS:
            for check in submit(row)["checks"]:
                for side in ("source", "target"):
                    e = check[side + "_evidence"]
                    if e["status"] == "EXACT_SPAN":
                        self.assertTrue(e["text"])
                        self.assertEqual(row[side + "_text"][e["start"]:e["end"]], e["text"])
                    else:
                        self.assertEqual((side, e), {
                            "omission": ("target", {"status": "NO_TARGET_REALIZATION"}),
                            "addition": ("source", {"status": "NO_SOURCE_CORRESPONDENCE"}),
                        }[check["category"]])

    def test_metadata_irrelevant(self):
        changed = [dict(r, case_id="same", relation="equivalent") for r in ROWS]
        before = list(map(submit, ROWS))
        with patch.object(v.DATA.__class__, "read_bytes", return_value=json.dumps(changed).encode()):
            self.assertEqual(before, list(map(submit, ROWS)))

    def test_modality_same_text_different_annotation(self):
        row = dict(ROWS[0], target="再点灯する")
        self.assertEqual(evaluate(row)["decision"], "REJECT")
        self.assertEqual(evaluate(ROWS[0])["decision"], "PASS")

    def test_independent_features(self):
        row = copy.deepcopy(ROWS[-1])
        self.assertEqual([c["title"] for c in evaluate(row)["checks"]], ["REJECT", "PASS"])
        row.update(target_text="湿度は15％で、2026年9月29日までです。",
                   target=dict(percent="15％", date="2026年9月29日"))
        self.assertEqual([c["title"] for c in evaluate(row)["checks"]], ["PASS", "REJECT"])
        row["target_text"] = row["target_text"].replace("29日", "30日")
        row["target"]["date"] = "2026年9月30日"
        self.assertEqual(evaluate(row)["decision"], "PASS")
        self.assertEqual(submit(row)["decision"], "NOT_VERIFIED")

    def test_counterexamples(self):
        for i, text, feature in [
            (2, "センサーは光量と圧力を記録する。", ["光量", "圧力"]),
            (3, "写生画は展示された。", ["写生画"]),
            (4, "ハッチは開いていない。", "開いていない"),
            (5, "ナディアはレオに写生画を送った。", dict(sender="ナディア", recipient="レオ")),
        ]:
            self.assertEqual(evaluate(ROWS[i])["decision"], "REJECT")
            self.assertEqual(evaluate(dict(ROWS[i], target_text=text, target=feature))["decision"], "PASS")

    def test_integrity(self):
        for change in (None, "", [], "再点灯する", "absent", 1, {}):
            changed = [dict(ROWS[0], target=change)] + ROWS[1:]
            with patch.object(v.DATA.__class__, "read_bytes", return_value=json.dumps(changed).encode()):
                self.assertEqual(submit(ROWS[0])["decision"], "NOT_VERIFIED")
        for raw in (b'{', b'null', b'[{}]', b'{"a":1,"a":2}', b'[]'):
            with patch.object(v.DATA.__class__, "read_bytes", return_value=raw):
                self.assertEqual(submit(ROWS[0])["decision"], "NOT_VERIFIED")
        with patch.object(v.DATA.__class__, "read_bytes", side_effect=OSError):
            self.assertEqual(submit(ROWS[0])["decision"], "NOT_VERIFIED")

    def test_invalid_anchors_and_dates(self):
        for value in ("", "missing", "a", None):
            with self.assertRaises(ValueError):
                v.span("aa", value)
        for value in ("2026-02-29", "2026年13月1日", "2026-09-30x"):
            with self.assertRaises(ValueError):
                v.normalize("date", value)
        with self.assertRaises(ValueError):
            v.compare(dict(ROWS[5], target={"sender": "レオ"}))

    def test_abstention(self):
        for text in (None, [], 3, "", " ", "a"*10001, ROWS[0]["target_text"]+" ",
                     "ビーコンがまた点灯するかもしれません。"):
            result = v.verify(ROWS[0]["source_text"], text)
            self.assertEqual((result["decision"], result["checks"], result["issue_count"]),
                             ("NOT_VERIFIED", [], None))
        self.assertEqual(submit(ROWS[6])["decision"], "HOLD")

    def test_http_offline(self):
        with app.test_client() as client, patch("socket.socket.connect", side_effect=AssertionError) as net:
            with client.get("/") as page:
                self.assertEqual(page.status_code, 200)
                self.assertIn(b'method="post"', page.data)
                self.assertEqual(page.data.count(b'spellcheck="false"'), 2)
            url = "/v1/verifications"
            for r in ROWS:
                body = {k: r[k] for k in ("source_text", "target_text")}
                self.assertEqual(client.post(url, json=body).json, submit(r))
            for bad in ([], dict(body, decision="PASS"), dict(body, domain_id="bad")):
                self.assertEqual(client.post(url, json=bad).status_code, 422)
            self.assertEqual(client.post(url, data="invalid").status_code, 422)
            self.assertEqual(client.post(url, data="x"*256001).status_code, 413)
            net.assert_not_called()
