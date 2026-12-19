"""从已公开的模拟记录重新计数。只读数据，不解压或执行档案中的程序。"""
from __future__ import annotations

import csv
import io
import math
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# 文件名、终面字段、入选标志。无标志的表已经只包含入选轨迹。
RULES = {
    "6号": ("main_top.csv", "face", ""),
    "7号": ("逐次模拟.csv", "最终朝上", "入选前20%"),
    "8号": ("results.csv", "top", "keep_score7"),
    "B2": ("04-符合条件的模拟.csv", "最终点数", ""),
    "B3": ("matched.csv", "top_face", ""),
    "B3.2": ("03_匹配模拟.csv", "最终点数", ""),
    "B3.3": ("trials.csv", "最后朝上点数", "默认筛选"),
    "B4": ("selected.csv", "末面", ""),
    "B4.1": ("B4_主模拟.csv", "最终顶面", "是否匹配"),
    "B4.3": ("matched.csv", "face", ""),
    "B5": ("trials.csv", "终面", "入选"),
    "C7": ("03-全部模拟记录.csv", "模拟朝上点数_假设初始右面为3", "允许平移_入选"),
    "C8": ("matches.csv", "点数", ""),
    "C9": ("05-matched.csv", "点数", ""),
    "C10": ("03_入选模拟.csv", "最终朝上点数", ""),
    "A3": ("runs.csv", "顶面", "按间隔入选"),
    "A5": ("fit.csv", "最终朝上", ""),
    "A7": ("a7-matched.csv", "最终点数", "间隔匹配"),
}


def table(z, name):
    with z.open("tables/" + name) as file:
        yield from csv.DictReader(io.TextIOWrapper(file, encoding="utf-8-sig", newline=""))


def b31(z):
    # B3.1 的主方案，取各声峰最近的有效碰撞，要求依次对应且误差不超过 12 毫秒。
    targets = (2.8259, 2.8513, 2.9006)
    with z.open("tables/result.dat.txt") as f:
        for line in f:
            a = list(map(float, line.split()))
            if a[14] <= .985 or a[16] >= .03:
                continue
            times = [a[j] for j in range(18, len(a), 3) if a[j+1] >= .11]
            if len(times) < 3:
                continue
            idx = [min(range(len(times)), key=lambda k: abs(times[k]-t)) for t in targets]
            if idx[0] < idx[1] < idx[2] and all(abs(times[j]-t) <= .012 for j, t in zip(idx, targets)):
                yield str(int(a[2]))


def selected(z, run):
    if run == "2号":
        scores = []
        for a, b in zip(table(z, "main.csv"), table(z, "main_score.csv"), strict=True):
            if a["id"] != b["id"]:
                raise ValueError("2 号的模拟序号与匹配表不一致")
            if int(a["face"]) > 0:
                scores.append((float(b["match"]), a["face"]))
        scores.sort(key=lambda pair: pair[0], reverse=True)
        yield from (face for _, face in scores[:6000])
    elif run == "5号":
        rows = [(float(a["score"]), a["face"]) for a in table(z, "trials.csv") if a["settled"] == "1"]
        rows.sort(key=lambda pair: pair[0], reverse=True)
        yield from (face for _, face in rows[:round(len(rows)/5)])
    elif run == "B3.1":
        yield from b31(z)
    elif run == "B5.3":
        yield from (a["face"] for a in table(z, "match.csv") if int(a["n_match"]) >= 4)
    elif run == "A2":
        yield from (a["最终向上面"] for a in table(z, "模拟结果.csv") if int(a["入选排名(0为未入选)"]) > 0)
    else:
        filename, face, flag = RULES[run]
        for a in table(z, filename):
            if not flag or a[flag] == "1":
                yield a[face].removesuffix(".0")


def recount(z, run):
    # C7 的 3/4 及 C8 的 2/5 按各自报告中的两种侧面排列等权处理。
    counts = Counter(selected(z, run))
    if run == "C7":
        counts["3"] = counts["4"] = (counts["3"] + counts["4"]) / 2
    if run == "C8":
        counts["2"] = counts["5"] = counts.pop("2或5") / 2
    if set(counts) - set("123456"):
        raise ValueError(f"{run} 包含未识别的终面")
    return [counts[str(i)] for i in range(1, 7)]


def main():
    with (ROOT / "data/predictions.csv").open(encoding="utf-8-sig", newline="") as f:
        data = {row["run"]: row for row in csv.DictReader(f)}
    runs = set(RULES).union({"2号", "5号", "B3.1", "B5.3", "A2"})
    available = {p.stem for p in (ROOT / "records").glob("*.zip")}
    if available != {r.removesuffix("号") for r in runs}:
        raise ValueError("模拟包清单与复算规则不一致")
    errors = []
    for run, row in data.items():
        if run not in runs:
            continue
        path = ROOT / "records" / (run.removesuffix("号") + ".zip")
        with zipfile.ZipFile(path) as z:
            counts = recount(z, run)
        total = sum(counts)
        correct = total == int(row["sim_kept"]) and counts.index(max(counts)) + 1 == int(row["pick"])
        correct = correct and all(math.isclose(c / total, float(row[f"p{i}"]), rel_tol=0, abs_tol=1e-8)
                                  for i, c in enumerate(counts, 1))
        if not correct:
            errors.append(run)
        print(run, "OK" if correct else "CHECK", f"n={total:g}", *counts)
    if errors or runs.difference(data):
        raise ValueError((errors, runs.difference(data)))
    print(f"已核对 {len(runs)} 份模拟的入选总数、首选及六面分布。")


if __name__ == "__main__":
    main()
