"""Cross-check the retest files, timing log, and links with the original trial IDs."""
from pathlib import Path
import csv
import hashlib
import re
import unittest

ROOT = Path(__file__).resolve().parent


def table(name):
    with (ROOT / "data" / name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


class RetestFiles(unittest.TestCase):
    def test_inputs(self):
        items = table("retest.csv")
        paths = {r["input_file"] for r in items}
        self.assertEqual(len(items), 29)
        self.assertEqual(len(paths), 29)
        self.assertEqual({p.relative_to(ROOT).as_posix() for p in (ROOT / "inputs").iterdir()}, paths)
        for r in items:
            self.assertRegex(r["input_file"], r"^inputs/V[0-9]{5}\.mp4$")
            content = (ROOT / r["input_file"]).read_bytes()
            self.assertEqual(content[4:8], b"ftyp")
            self.assertEqual(hashlib.sha256(content).hexdigest(), r["sha256"])
        self.assertEqual(sum(int(r["display_frames"]) for r in items), 7659)
        self.assertEqual(sum(int(r["audio_packets"]) for r in items), 6347)
        self.assertEqual(sum(int(r["slate_packets"]) for r in items), 1231)
        self.assertEqual(sum(int(r["slate_packets"]) for r in items if r["voice_replaced"] == "1"), 515)
        for r in items:
            if r["clip"] in {"2号", "3号", "4号"}:
                self.assertEqual((r["slate_start_s"], r["slate_end_s"], r["slate_packets"]), ("", "", "0"))
            else:
                self.assertTrue(0 <= float(r["slate_start_s"]) < float(r["slate_end_s"]) < float(r["duration_s"]))
                self.assertTrue(0 < int(r["slate_packets"]) < int(r["audio_packets"]))

    def test_linkage(self):
        mapping = {r["clip"]: r["input_file"] for r in table("retest.csv")}
        runs = table("predictions.csv")
        self.assertEqual(set(mapping), {r["clip"] for r in runs})
        catalog = (ROOT / "docs" / "RETEST.md").read_text(encoding="utf8")
        self.assertCountEqual(re.findall(r"\(\.\./(inputs/\w+\.mp4)\)", catalog), mapping.values())
        for name in ["RUNS", "PROCESS"]:
            body = (ROOT / "docs" / (name + ".md")).read_text(encoding="utf8")
            for r in runs:
                clip = r["clip"].removesuffix("号")
                row, = (s for s in body.splitlines() if s.startswith("| " + r["run"] + " |"))
                text = (ROOT / "records" / (r["run"].removesuffix("号") + ".md")).read_text(encoding="utf8")
                for entry in [row, text]:
                    self.assertIn("../" + mapping[r["clip"]], entry)
                    self.assertIn("../evidence/" + clip + ".mp4", entry)


if __name__ == "__main__":
    unittest.main()
