"""Regression checks for the public numerical snapshot."""
import csv
import json
from pathlib import Path
import re
import unittest
import xml.etree.ElementTree as ET

import analyze as a


class StudyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.runs = a.load()
        cls.result = a.analyze(cls.runs)
        cls.result["selection"] = a.selection(cls.runs)
        cls.result["before_without_zero"]=a.before_filter_without_zero(cls.runs)
        cls.result["recovered"]=a.recovered(cls.runs)
        cls.result["supplement"] = a.supplemental(cls.runs)

    def test_selection(self):
        z = self.result["selection"]
        for name, wins, same in (("peak",155,140),("initial",156,150)):
            v = z[name]
            self.assertEqual([v["hit"]["wins"], v["same"]["wins"],v["hit"]["pairs"]],[wins,same,180])
            t = v["thresholds"]["20"]
            self.assertEqual(t["clips"],"B3 B4 C3 C5 C6 C7 C10 A3 A4 A7".split())
            self.assertEqual([t[k] for k in ("correct","start_correct","skipped","skipped_correct")],[8,7,19,1])
            self.assertIsNone(v["stages"]["S1"]["accuracy"])
            for row in v["thresholds"].values():
                self.assertEqual(row["correct"]+row["skipped_correct"],9)
                self.assertEqual(row["answered"]+row["skipped"],29)

    def test_strata_and_repeats(self):
        z = self.result["selection"]
        for name, expected in [("repeat_original",[6,3,0]),("repeat_current",[4,2,1])]:
            self.assertEqual([z[name][k] for k in ("answered","correct","skipped_correct")],expected)
        self.assertEqual(z["picked_start"]["hit"]["wins"],72)
        self.assertEqual(z["picked_other"]["hit"]["wins"],11)
        self.assertEqual(z["picked_start"]["at20"]["skipped_correct"],0)

    def test_supplement(self):
        z = a.supplemental(self.runs)
        self.assertEqual(z["selected"], [[6,8],[0,7]])
        self.assertEqual((z["wins"],len(z["pairs"]),z["allocations"]), (7,7,36))
        self.assertAlmostEqual(z["p"],1/36)
        self.assertEqual(z["repeat_hits"], {"B4":2,"B3":1,"B5":0})
        self.assertEqual(z["early"]["k"],1)
        self.assertEqual(z["early"]["pre"], {"2号":[4,4,4],"5号":[4,4,2],"7号":[6,6,1],"8号":[5,5,1]})
        self.assertAlmostEqual(z["early"]["at_most"],.66979595)

    def test_recovered(self):
        z=a.recovered(self.runs)
        self.assertEqual(z["permutations"],960)
        self.assertEqual([round(p*960) for p in z["conditional"]],[672,13,24,534])
        self.assertAlmostEqual(z["stage_hits"][1],.2685095193)
        self.assertAlmostEqual(z["stage_start"][1],.00000661256)
        for t in a.table("returns"):
            self.assertEqual(int(t["same"]),int(t["never_changed"])+int(t["returned"]))
            self.assertEqual(int(t["kept"]),self.runs[t["clip"]].kept)
        x,y=a.table("paired_example")
        self.assertNotEqual(x["final"],y["final"])
        for field in ("t1","t2","t3","surface1","surface2","surface3"):
            self.assertEqual(x[field],y[field])

    def test_evidence(self):
        z = a.before_filter_without_zero(self.runs)
        self.assertEqual(len(z), 10)
        self.assertEqual({r for r,v in z.items() if self.runs[r].start==v["top"]}, {"A2"})
        self.assertEqual([z[r]["top"] for r in ("5号","7号","8号")], [1,1,1])
        body=(a.ROOT/"docs/RUNS.md").read_text(encoding="utf8")
        for r in self.runs.values():
            row=next(line for line in body.splitlines() if line.startswith("| "+r.key+" |"))
            self.assertIn("../evidence/"+r.clip.replace("号","")+".mp4", row)
        self.assertEqual(len(list((a.ROOT/"evidence").glob("*.mp4"))),29)

    def test_interpretation_counts(self):
        f = [t for t in self.runs.values() if not t.repeat]
        self.assertEqual(sum(t.pick != t.start for t in f), 11)
        self.assertEqual(sum(t.hit != t.same for t in f), 4)
        self.assertEqual(sum(t.pick != t.start and not t.hit and not t.same for t in f),7)
        across = [(x,y) for x in f for y in f if x.hit and not y.hit]
        self.assertEqual((len(across),sum(x.peak>y.peak for x,y in across)), (180,155))
        within = [(x,y) for x in self.runs.values() for y in self.runs.values()
                  if x.clip==y.clip and x.hit and not y.hit]
        self.assertEqual((len(within),sum(x.peak>y.peak for x,y in within)),(7,1))
        self.assertEqual({x.clip for x,y in within},{"B3","B4"})
        rows = a.table("pilot_self_report")
        self.assertEqual([(float(z["reported_pct"]),int(z["hits"]),int(z["misses"])) for z in rows],
                         [(16.67,0,1),(16.7,1,3)])
        self.assertEqual(sum(int(z["hits"]) for z in rows),int(a.table("pilot_summary")[0]["quick_hits"]))

    def test_units(self):
        self.assertEqual(len(self.runs), 38)
        self.assertEqual(self.result["primary"]["n"], 29)
        self.assertEqual(self.result["all_runs"]["hits"], 12)
        self.assertEqual(self.result["simulations_first"], 1366160)
        self.assertEqual([z["hits"] for z in self.result["repeat_rounds"]], [2, 1, 1, 1])
        self.assertEqual(self.result["followups"], dict(extra=9, size=3, outcome=7))

    def test_baseline(self):
        s = self.result["primary"]
        self.assertEqual((s["hits"], s["start_rule"], s["both"], s["picked_start"]), (9, 9, 7, 18))
        self.assertEqual(self.result["paired_accuracy_p"], 1.)
        self.assertEqual(self.result["without_recut"]["hits"], 9)
        self.assertEqual(self.result["changed"]["hits"], 2)
        self.assertEqual(self.result["outcome_counts"], [5, 1, 3, 5, 4, 11])

    def test_ranking(self):
        t = self.result["by_threshold"]["20%"]
        self.assertEqual([t[z]["hits"] for z in
                          ("all_high", "all_low", "later_high", "later_low")], [8, 1, 6, 0])
        self.assertEqual(t["later_high"]["picked_start"], 8)
        self.assertEqual(t["later_high"]["start_rule"], 6)
        self.assertEqual(t["later_low"]["start_rule"], 2)
        o = self.result["ordering"]
        for kind, pair in [("later", (62, 66)), ("start", (31, 31)),
                           ("stage_start", (11, 11)), ("stage_start_pick", (7, 7)),
                           ("within", (1, 7)), ("across", (23, 28)), ("across_nonzero", (5, 8))]:
            self.assertEqual((o[kind]["wins"], o[kind]["pairs"]), pair)
        self.assertEqual(o["stage_start_pick"]["max_disjoint"], 4)

    def test_midrank(self):
        primary = [t for t in self.runs.values() if not t.repeat]
        self.assertEqual(sum(t.rank2(t.answer) for t in primary), 169)
        self.assertEqual(sorted(t.rank2(t.answer) for t in primary if t.rank2(t.answer)%2), [5,7,9])
        self.assertEqual(self.result["top_k"], [0.310345, 0.465517, 0.637931, 0.810345, 0.862069, 1.])
        self.assertEqual(self.result["rank_reference"]["stage_start"]["allocations"], "960")
        self.assertAlmostEqual(self.result["rank_reference"]["stage_start"]["two_sided"], .67395833)
        self.assertAlmostEqual(self.result["rank_reference"]["uniform"]["two_sided"], .0669947)
        self.assertEqual(self.result["probability"]["full"], .766966)

    def test_conditional(self):
        x = self.result["retention"]
        self.assertEqual((x["clips"], x["allocations"], x["mass_p"]), (12, 120, .025))
        self.assertEqual(x["order_p"], .116667)
        self.assertEqual(self.result["retention_without_last"]["mass_p"], .075)

    def test_filters_and_alternatives(self):
        f = self.result["filters"]
        self.assertEqual([f[k] for k in ("records", "first", "lower_start", "before_hits",
                                          "after_hits", "zero_n", "lower_zero")], [21,14,13,6,4,10,9])
        self.assertEqual(f["lost"], ["C8", "A6"])
        self.assertEqual(f["paired_hit_p"], .5)
        c = self.result["variants"]
        self.assertEqual([c[k] for k in ("rows", "full", "runs", "clips", "primary_rows",
                                          "changed_top", "hits", "oracle_hits")], [108,104,19,13,72,12,3,8])

    def test_trajectory_cases(self):
        m = self.result["examples"]
        self.assertEqual(m["counts"], [103,110,107,148,152,120])
        self.assertEqual((m["zero_changes"], m["max_changes"]), (49, 16))
        self.assertEqual((m["observed_strictly_last"], m["settings"]), (580,598))
        self.assertEqual([sum(m["by_depth"][v]) for v in ("28","65","100")], [117,390,233])

    def test_aggregate_inputs(self):
        z = self.result["aggregate_inputs"]
        self.assertEqual(z["adjacent"], z["matching"])
        self.assertEqual(z["matching"], 19)
        self.assertEqual(z["pilot_discordant"], 1)
        p = z["pilot"]
        self.assertEqual((p["quick_hits"],p["previous_hits"],p["start_hits"]), (1,2,2))
        self.assertEqual(p["q_min_count"] + p["q_max_count"], p["completed"])

    def test_selection_by_outcome(self):
        strata = self.result["selection"]["by_outcome"]
        self.assertEqual(strata["peak"], strata["initial"])
        seen = []
        for group, counts in [("at_least_20", [(7, 7), (3, 1)]),
                              ("below_20", [(2, 0), (17, 1)])]:
            for label, expected in zip(("same", "changed"), counts):
                cell = strata["peak"][group][label]
                self.assertEqual((cell["n"], cell["correct"]), expected)
                seen.extend(cell["clips"])
        self.assertCountEqual(seen, [r.key for r in self.runs.values() if not r.repeat])

    def test_repeat_consistency_and_random_selection(self):
        analysis = self.result["selection"]
        by_clip = analysis["repeat_consistency"]
        for clip, mode, fraction, count in (("B3", 5, .5, 1), ("B4", 5, .75, 2), ("B5", 3, .5, 0)):
            row = by_clip[clip]
            self.assertEqual(row["modes"], [mode])
            self.assertEqual(row["modal_fraction"], fraction)
            self.assertEqual(row["matches_first"], count)
            self.assertAlmostEqual(row["repeat_fraction"], count / 3)
            self.assertEqual(len(row["modal_weights"][str(mode)]), 4)
        self.assertEqual(analysis["random_same_size"]["n"], 10)
        self.assertAlmostEqual(analysis["random_same_size"]["expected_start_hits"], 90/29)

    def test_recounted_faces(self):
        for key, counts in {
            "B3.3": [687, 670, 658, 742, 766, 722],
            "B4.3": [6, 7, 11, 24, 25, 34],
            "B5.3": [1894, 1803, 1968, 1875, 2064, 1905],
        }.items():
            run = self.runs[key]
            self.assertEqual(run.kept, sum(counts))
            self.assertEqual([round(p*run.kept) for p in run.p], counts)
            self.assertEqual(counts.index(max(counts))+1, run.pick)

    def test_snapshot(self):
        for name, text in a.render(self.runs).items():
            self.assertEqual((a.ROOT / "results" / name).read_text(encoding="utf8"), text)
            if name.endswith(".svg"):
                ET.fromstring(text)
            else:
                self.assertEqual(json.loads(text), self.result)

    def test_links_and_tables(self):
        for f in a.ROOT.rglob("*.md"):
            for target in re.findall(r"\]\(([^)]+)\)", f.read_text(encoding="utf8")):
                if not target.startswith("https://"):
                    loc = (f.parent / target).resolve()
                    self.assertTrue(loc.is_relative_to(a.ROOT) and loc.is_file(), target)
        for f in (a.ROOT / "data").glob("*.csv"):
            with f.open(encoding="utf-8", newline="") as stream:
                header, *body = list(csv.reader(stream))
                for row in body:
                    self.assertEqual(len(header), len(row))
                    self.assertFalse(any(x.lstrip().startswith(("=", "+", "@", "-")) for x in row))


if __name__ == "__main__":
    unittest.main()
