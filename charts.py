"""Portable SVG plots. All marks come from the released tables."""
from xml.sax.saxutils import escape

INK, FAINT, LINE = "#122F43", "#496579", "#CDDBE2"
HIT, MISS, GOLD = "#006B58", "#A93720", "#855405"


class Chart:
    def __init__(self, h, title, desc):
        self.svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="920" height="{h}" viewBox="0 0 920 {h}">',
            f'<title>{escape(title)}</title><desc>{escape(desc)}</desc>',
            f'<rect width="920" height="{h}" fill="#F7FAFA" rx="14"/>',
            '<g font-family="Microsoft YaHei, PingFang SC, Noto Sans CJK SC, Arial, sans-serif" fill="#122F43">']
        self.text(30, 40, title, 25, bold=True)
        self.text(30, 68, desc, 16, FAINT)

    def text(self, x, y, s, size=16, color=INK, bold=False, align="start"):
        self.svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                        f'font-weight="{700 if bold else 400}" text-anchor="{align}">{escape(str(s))}</text>')

    def rect(self, x, y, w, h, color, radius=3):
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w:.2f}" height="{h}" rx="{radius}" fill="{color}"/>')

    def line(self, x, y, a, b, dash=False):
        pattern = ' stroke-dasharray="4 4"' if dash else ''
        self.svg.append(f'<path d="M{x} {y}L{a} {b}" stroke="{FAINT if dash else LINE}"{pattern}/>')

    def finish(self):
        return "\n".join(self.svg + ["</g></svg>", ""])


def ranking(runs):
    c = Chart(696, "C 组与后期 A 组的预测结果",
              "按 17 段录像首轮预测的最高模拟占比降序排列。绿色表示正确，红色表示错误。")
    rows = sorted((r for r in runs.values() if r.stage in ("S3", "S4") and not r.repeat),
                  key=lambda t: -t.peak)
    for x, label in [(30, "编号"), (108, "最高模拟占比"), (644, "起始点数"), (733, "预测点数"),
                     (798, "实际点数"), (873, "预测结果")]:
        c.text(x, 106, label, 13, FAINT, True, "start" if x < 300 else "middle")
    c.line(30, 117, 890, 117)
    for i, r in enumerate(rows):
        y = 140 + i * 30
        color = HIT if r.hit else MISS
        c.text(30, y+5, r.clip, bold=True)
        c.rect(108, y-7, r.peak*760, 14, color)
        c.text(round(118+r.peak*760, 2), y+5, f"{r.peak:.2%}", 15, color, True)
        for x, num in [(644, r.start), (733, r.pick), (798, r.answer)]:
            c.text(x, y+5, num, 17, INK, False, "middle")
        c.text(873, y+5, "正确" if r.hit else "错误", 16, color, True, "middle")
    c.line(260, 120, 260, 636, True)
    c.line(30, 641, 890, 641)
    c.text(30, 672, "虚线为回顾分析采用的 20% 分界。达到这一比例的八局都预测了起始点数，其中六局预测正确。", 16, FAINT)
    return c.finish()


def sensitivity(m):
    example = m["examples"]
    c = Chart(416, "B3 的前后位移估计与模拟结果",
              "按骰盅前后位移的估计值分组，只展示起始点数 4 和实际点数 5 在各组模拟结果中的占比。")
    c.rect(32, 92, 14, 14, GOLD)
    c.text(55, 105, "4 点", 16, GOLD, True)
    c.rect(161, 92, 14, 14, HIT)
    c.text(184, 105, "5 点", 16, HIT, True)
    c.text(611, 105, "该点数的轨迹数 / 该组入选轨迹数", 15, FAINT)
    for i, (depth, counts) in enumerate(sorted(example["by_depth"].items(), key=lambda z: int(z[0]))):
        y = 136 + i * 76
        c.line(30, y-12, 887, y-12)
        c.text(32, y+25, depth+"%", 21, INK, True)
        for j, (n, color) in enumerate(zip(counts[3:5], (GOLD, HIT))):
            share = n / sum(counts)
            yp = y + 25*j
            c.rect(130, yp, 1640*share, 16, color)
            c.text(round(142+1640*share, 2), yp+14, f"{share:.1%}", 16, color, True)
            c.text(720, yp+14, f"{n} / {sum(counts)}", 16, color, True)
    c.line(30, 352, 887, 352)
    c.text(30, 380, "左侧百分数表示采用的前后位移占画面测量推算值的比例。三组模拟基于同一段录像。", 16, FAINT)
    c.text(30, 403, "合计 740 条入选轨迹中，152 条以 5 点结束，148 条以 4 点结束。", 16, INK, True)
    return c.finish()


def selection_plot(m):
    c = Chart(405, "选择性预测的作答比例与正确率",
              "按各行最低要求筛选 29 次首轮预测。最高模拟占比达到要求时采用原回答。")
    for x, label in [(30,"最低占比"),(148,"正确"),(262,"错误"),(366,"放弃"),(720,"作答比例"),(820,"作答正确率")]:
        c.text(x, 105, label, 13, FAINT, True)
    for x, color in [(128,HIT),(242,MISS),(346,"#CBD9E0")]:
        c.rect(x,94,13,13,color)
    for i, k in enumerate((0,18,19,20,21,22,25,30)):
        row = m["selection"]["peak"]["thresholds"][str(k)]
        y = 120+31*i
        if k == 20:
            c.rect(16,y-4,888,30,"#DFEEE9")
        c.text(30,y+16,str(k)+"%" if k else "全答",17,INK,k==20)
        n, h = row["answered"], row["correct"]
        for j in range(n+row["skipped"]):
            c.rect(128+j*19,y,16,20,HIT if j<h else MISS if j<n else "#CBD9E0")
        c.text(753,y+16,f"{row['coverage']:.1%}",16,INK,k==20,"middle")
        c.text(854,y+16,f"{h/n:.1%}" if n else "—",17,INK,k==20,"middle")
    c.text(30,388,"每格代表一段录像，各行按预测结果分类排列。20% 这一行采用 10 次预测，其中 8 次正确、2 次错误。",15,FAINT)
    return c.finish()


def plots(runs, m):
    return {"selection.svg": selection_plot(m), "ranking.svg": ranking(runs), "depth.svg": sensitivity(m)}
