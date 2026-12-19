"""Reproduce the numerical case study offline with Python 3.10+."""
import csv
import json
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import permutations, product
from math import comb
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parent
FACES = range(1, 7)


def table(name):
    with (ROOT / "data" / (name + ".csv")).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def weights(z, prefix):
    p = tuple(float(z[prefix + str(i)]) for i in FACES)
    check(all(0 <= v <= 1 for v in p) and abs(sum(p) - 1) < 1e-6, z["run"])
    return p


@dataclass(frozen=True)
class Run:
    key: str
    clip: str
    stage: str
    repeat: int
    start: int
    answer: int
    pick: int
    p: tuple
    total: int
    kept: int
    note: str

    @property
    def hit(self):
        return self.answer == self.pick

    @property
    def same(self):
        return self.answer == self.start

    @property
    def peak(self):
        return max(self.p)

    def rank2(self, face):
        """Twice the midrank of a face, exact for ties."""
        v = self.p[face - 1]
        return 1 + 2 * sum(t > v for t in self.p) + self.p.count(v)

    def top_k(self, k):
        v = self.p[self.answer - 1]
        free = k - sum(t > v for t in self.p)
        return max(0., min(1., free / self.p.count(v)))


def load():
    runs = {}
    for z in table("predictions"):
        t = Run(z["run"], z["clip"], z["stage"], int(z["repeat"]), int(z["start"]),
                int(z["outcome"]), int(z["pick"]), weights(z, "p"),
                int(z["sim_total"]), int(z["sim_kept"]), z["note"])
        check(t.key == (f"{t.clip}.{t.repeat}" if t.repeat else t.clip) and t.key not in runs, t.key)
        check(all(i in FACES for i in (t.start, t.pick, t.answer)), t.key)
        check(t.p[t.pick - 1] == t.peak and 0 < t.kept <= t.total, t.key)
        runs[t.key] = t
    for t in runs.values():
        orig = runs[t.clip]
        check((t.stage, t.start, t.answer) == (orig.stage, orig.start, orig.answer), t.key)
    return runs


def summary(ts):
    return dict(n=len(ts), hits=sum(t.hit for t in ts),
                start_rule=sum(t.same for t in ts),
                both=sum(t.hit and t.same for t in ts),
                picked_start=sum(t.pick == t.start for t in ts),
                mean_rank=round(mean(t.rank2(t.answer) / 2 for t in ts), 6))


def exact_sign(a, b):
    n = a + b
    return min(1., 2 * sum(comb(n, i) for i in range(min(a, b) + 1)) / 2**n)


def ordering(ts, block=lambda t: (), outcome=lambda t: t.hit, cross_only=False):
    pairs = [(u, v) for u in ts if outcome(u) for v in ts if not outcome(v)
             and block(u) == block(v) and (not cross_only or u.clip != v.clip)]
    wins = sum(u.peak > v.peak for u, v in pairs)
    ties = sum(u.peak == v.peak for u, v in pairs)
    n = len(pairs)
    result = dict(wins=wins, ties=ties, pairs=n,
                  auc=round((wins + ties / 2) / n, 6) if n else None,
                  clips=len({r.clip for pair in pairs for r in pair}))
    if len({t.clip for t in ts}) == len(ts) and not cross_only:
        result["max_disjoint"] = sum(min(sum(outcome(t) for t in ts if block(t) == k),
                                         sum(not outcome(t) for t in ts if block(t) == k))
                                     for k in {block(t) for t in ts})
    return result


def rank_null(ts, block=None):
    """Convolve exact integer counts for the sum of doubled ranks."""
    parts = []
    if block is None:
        parts = [Counter(t.rank2(i) for i in FACES) for t in ts]
    else:
        groups = defaultdict(list)
        for t in ts:
            groups[block(t)].append(t)
        for g in groups.values():
            labels = set(permutations(t.answer for t in g))
            parts.append(Counter(sum(t.rank2(y) for t, y in zip(g, ys)) for ys in labels))
    dist = Counter({0: 1})
    for part in parts:
        nxt = Counter()
        for score, freq in dist.items():
            for add, n in part.items():
                nxt[score + add] += freq * n
        dist = nxt
    observed = sum(t.rank2(t.answer) for t in ts)
    count = sum(dist.values())
    numerator = sum(i * n for i, n in dist.items())
    dev = abs(observed * count - numerator)
    extreme = sum(n for i, n in dist.items() if abs(i * count - numerator) >= dev)
    return dict(expected=round(numerator / count / (2 * len(ts)), 6),
                lower_tail=round(sum(n for i, n in dist.items() if i <= observed) / count, 8),
                two_sided=round(extreme / count, 8), allocations=str(count))


def retention_test(ts):
    """Permute same-face indicators, preserving totals within stage and initial face."""
    strata = defaultdict(list)
    for t in ts:
        strata[t.stage, t.start].append(t)
    y, n, w, v = [], [], 0, 0
    choices = []
    for g in strata.values():
        if len(set(t.same for t in g)) < 2:
            continue
        p = [round(t.p[t.start - 1] * 10**10) for t in g]

        def stats(mask):
            yes = [x for x, use in zip(p, mask) if use]
            no = [x for x, use in zip(p, mask) if not use]
            return sum(yes), sum((a > b) * 2 + (a == b) for a in yes for b in no)

        flags = tuple(t.same for t in g)
        y.extend(x for x, f in zip(p, flags) if f)
        n.extend(x for x, f in zip(p, flags) if not f)
        value, wins2 = stats(flags)
        v += value
        w += wins2
        choices.append([stats(s) for s in set(permutations(flags))])
    tests = [(sum(s[0] for s in z), sum(s[1] for s in z)) for z in product(*choices)]
    return dict(clips=len(y)+len(n), blocks=len(choices), allocations=len(tests),
                same_mean=round(mean(y)/1e10, 6), changed_mean=round(mean(n)/1e10, 6),
                mass_p=round(sum(x >= v for x, _ in tests)/len(tests), 6),
                order_p=round(sum(x >= w for _, x in tests)/len(tests), 6))


def brier(p, y):
    return sum((v - (i == y))**2 for i, v in enumerate(p, 1))


def probability_scores(first):
    def baseline(t):
        a = t.p[t.start-1]
        return [a if j == t.start else (1-a)/5 for j in FACES]

    changed = [t for t in first if not t.same]
    return dict(uniform=round(5/6, 6),
                full=round(mean(brier(t.p, t.answer) for t in first), 6),
                only_start_mass=round(mean(brier(baseline(t), t.answer) for t in first), 6),
                changed_conditional_share=round(mean(
                    t.p[t.answer-1]/(1-t.p[t.start-1]) for t in changed), 6))


def filtering(runs):
    controls = table("filter_pairs")
    check(len({z["run"] for z in controls}) == len(controls), "duplicate filter")
    pairs, zero, returns = [], [], []
    for z in controls:
        t = runs[z["run"]]
        pre = weights(z, "pre")
        if t.repeat:
            continue
        check(pre.count(max(pre)) == 1, t.key)
        pick = pre.index(max(pre)) + 1
        pairs.append((t, pre, pick))
        if z["zero_before"] or z["zero_after"]:
            a, b = float(z["zero_before"]), float(z["zero_after"])
            check(0 <= a <= pre[t.start-1] and 0 <= b <= t.p[t.start-1], t.key)
            zero.append(b-a)
            returns.append(t.p[t.start-1]-b - (pre[t.start-1]-a))
    lost = [t.clip for t, _, g in pairs if g == t.answer and not t.hit]
    gained = [t.clip for t, _, g in pairs if g != t.answer and t.hit]
    return dict(records=len(controls), first=len(pairs),
                lower_start=sum(t.p[t.start-1] < p[t.start-1] for t, p, _ in pairs),
                picked_start_before=sum(g == t.start for t, _, g in pairs),
                picked_start_after=sum(t.pick == t.start for t, _, _ in pairs),
                before_hits=sum(g == t.answer for t, _, g in pairs),
                after_hits=sum(t.hit for t, _, _ in pairs), lost=lost, gained=gained,
                paired_hit_p=exact_sign(len(lost), len(gained)), zero_n=len(zero),
                lower_zero=sum(x < 0 for x in zero), zero_pp=round(100*mean(zero), 6),
                return_pp=round(100*mean(returns), 6))


def alternatives(runs):
    data = table("variants")
    first = defaultdict(list)
    for z in data:
        t = runs[z["run"]]
        top = {int(x) for x in z["top"].split("|")}
        check(top <= set(FACES), t.key)
        if z["pct1"]:
            v = [float(z[f"pct{i}"]) for i in FACES]
            check(abs(sum(v)-100) < .05 and all(x >= 0 for x in v), t.key)
            check({i for i in FACES if v[i-1] == max(v)} == top, t.key)
        if t.repeat == 0 and z["kind"] != "conditioned":
            first[t].append(top)
    return dict(rows=len(data), full=sum(bool(x["pct1"]) for x in data),
                runs=len({x["run"] for x in data}),
                clips=len({runs[x["run"]].clip for x in data}),
                primary_rows=sum(map(len, first.values())), primary_runs=len(first),
                changed_top=sum(any(t.pick not in s for s in opts) for t, opts in first.items()),
                hits=sum(t.hit for t in first),
                oracle_hits=sum(t.hit or {t.answer} in opts for t, opts in first.items()))


def mechanism(runs):
    depths, changes = defaultdict(Counter), Counter()
    data = table("depth_case")
    example = runs[data[0]["run"]]
    for z in data:
        check(z["run"] == example.key, "mixed depth examples")
        depths[int(z["depth_pct"])][int(z["face"])] += int(z["count"])
        changes[int(z["changes"])] += int(z["count"])
    all_faces = sum(depths.values(), Counter())
    check(sum(changes.values()) == example.kept, example.key)
    check(all(abs(all_faces[j]/example.kept - example.p[j-1]) < 1e-8 for j in FACES),
          example.key)
    groups = defaultdict(list)
    timing = table("timing_grid")
    sample = runs[timing[0]["run"]]
    for z in timing:
        check(z["run"] == sample.key and int(z["n"]) == sum(int(z[f"n{j}"]) for j in FACES), "grid")
        groups[z["offset"], z["tolerance"]].append(z)
    worst = 0
    for g in groups.values():
        check(len(g) == 6 and len({(z["dt1"], z["dt2"], z["dt3"]) for z in g}) == 6, "orders")
        real, = [z for z in g if z["observed"] == "1"]

        def prob(z):
            return Fraction(int(z[f"n{sample.answer}"]), int(z["n"]))

        worst += all(prob(real) < prob(z) for z in g if z is not real)
    return dict(depth_run=example.key, by_depth={str(k): [v[i] for i in FACES]
                                                for k, v in depths.items()},
                counts=[all_faces[i] for i in FACES], zero_changes=changes[0],
                min_changes=min(changes), max_changes=max(changes),
                timing_run=sample.key, settings=len(groups), observed_strictly_last=worst)


def analyze(runs):
    first = [t for t in runs.values() if not t.repeat]
    later = [t for t in first if t.stage in ("S3", "S4")]
    by_repeat = {t.clip for t in runs.values() if t.repeat}
    repeated = [t for t in runs.values() if t.clip in by_repeat]
    counts = {k: summary([t for t in first if t.stage == k]) for k in ("S1", "S2", "S3", "S4")}
    block = lambda t: (t.stage, t.start)
    start = lambda t: t.start
    same_clip = lambda t: t.clip
    main = summary(first)
    cases = table("followups")
    repeats = [r for r in cases if runs[r["run"]].repeat]
    pilot, = table("pilot_summary")
    joint = {(int(z["quick_correct"]), int(z["previous_correct"])): int(z["clips"])
             for z in table("pilot_overlap")}
    check(sum(joint.values()) == int(pilot["completed"]) and
          joint[1, 0] + joint[1, 1] == int(pilot["quick_hits"]) and
          joint[0, 1] + joint[1, 1] == int(pilot["previous_hits"]), "pilot counts")
    continuity = table("continuity")
    check(all(int(z["adjacent"]) == counts[z["stage"]]["n"]-1 for z in continuity), "sequence")
    return {
        "primary": main, "stages": counts, "all_runs": summary(list(runs.values())),
        "simulations_first": sum(t.total for t in first),
        "without_recut": summary([t for t in first if t.note != "recut"]),
        "without_revised": summary([t for t in first if t.note != "revised"]),
        "outcome_counts": [sum(t.answer == j for t in first) for j in FACES],
        "paired_accuracy_p": exact_sign(main["hits"]-main["both"], main["start_rule"]-main["both"]),
        "same": summary([t for t in first if t.same]),
        "changed": summary([t for t in first if not t.same]),
        "top_k": [round(mean(t.top_k(k) for t in first), 6) for k in FACES],
        "probability": probability_scores(first),
        "rank_reference": {"uniform": rank_null(first), "stage_start": rank_null(first, block)},
        "later": summary(later),
        "by_threshold": {f"{pct}%": {
            side: summary([t for t in group if (t.peak >= pct/100) == above])
            for tag, group in (("all", first), ("later", later))
            for above, side in ((True, tag+"_high"), (False, tag+"_low"))}
            for pct in (18, 19, 20, 21, 22, 23, 25)},
        "ordering": {"later": ordering(later), "later_keep": ordering(later, outcome=lambda t: t.same),
                     "start": ordering(first, start), "stage_start": ordering(first, block),
                     "stage_start_pick": ordering(first, lambda t: (t.stage, t.start, t.pick)),
                     "within": ordering(repeated, same_clip),
                     "across": ordering(repeated, cross_only=True),
                     "across_nonzero": ordering([t for t in repeated if any(
                         x.clip == t.clip and x.hit for x in repeated)], cross_only=True)},
        "retention": retention_test(first),
        "retention_without_last": retention_test([t for t in first if t.stage != "S4"]),
        "repeat_rounds": [summary([t for t in repeated if t.repeat == j]) for j in range(4)],
        "filters": filtering(runs), "variants": alternatives(runs), "examples": mechanism(runs),
        "followups": dict(extra=len(repeats),
                          size=sum(int(x["asked_size"]) for x in repeats),
                          outcome=sum(int(x["asked_outcome"]) for x in repeats)),
        "aggregate_inputs": {"pilot": {k: float(x) for k, x in pilot.items()},
                             "pilot_discordant": joint[1, 0] + joint[0, 1],
                             "adjacent": sum(int(z["adjacent"]) for z in continuity),
                             "matching": sum(int(z["equal_faces"]) for z in continuity)}
    }


def supplemental(runs):
    from itertools import combinations
    first = [t for t in runs.values() if not t.repeat]
    early = [t for t in first if t.stage == 'S1']
    n = len(early)
    k = sum(t.pick == t.start for t in early)
    def cdf(p, j):
        return sum(comb(n, i)*p**i*(1-p)**(n-i) for i in range(j+1))
    def inverse(j, target):
        lo, hi = 0., 1.
        for _ in range(70):
            x = (lo + hi)/2
            if cdf(x, j) > target:
                lo = x
            else:
                hi = x
        return (lo+hi)/2
    pre = {}
    for row in table('filter_pairs'):
        t = runs[row['run']]
        if t in early:
            p = weights(row, 'pre')
            pre[t.clip] = [t.start, p.index(max(p))+1, t.pick]
    selected = [t for t in first if t.stage in ('S3','S4') and t.start == t.pick]
    groups = defaultdict(list)
    for t in selected:
        groups[t.stage,t.start].append(t)
    options, pairs = [], []
    for g in groups.values():
        hit = [t for t in g if t.hit]
        if not hit or len(hit)==len(g):
            continue
        pairs.extend([x.clip,y.clip] for x in hit for y in g if not y.hit)
        options.append([sum((x.peak>y.peak)+.5*(x.peak==y.peak)
                            for x in subset for y in g if y not in subset)
                        for subset in combinations(g,len(hit))])
    obs = sum((runs[x].peak>runs[y].peak)+.5*(runs[x].peak==runs[y].peak) for x,y in pairs)
    scores = [sum(c) for c in product(*options)]
    tier = [[sum(t.hit for t in selected if (t.peak>=.20)==flag),
             sum((t.peak>=.20)==flag for t in selected)] for flag in (True,False)]
    repeats = {t.clip for t in runs.values() if t.repeat}
    return dict(early=dict(n=n, k=k, exactly=cdf(1/6,k)-cdf(1/6,k-1), at_most=cdf(1/6,k),
                           ci95=[inverse(k-1,.975),inverse(k,.025)], pre=pre),
                selected=tier, pairs=pairs, wins=obs, allocations=len(scores),
                p=sum(s>=obs for s in scores)/len(scores),
                repeat_hits={x:sum(t.hit for t in runs.values() if t.clip==x and t.repeat)
                             for x in repeats})


def recovered(runs):
    from functools import lru_cache
    ts = [r for r in runs.values() if not r.repeat]
    def null(n,k):
        return sum(comb(n,i)*5**(n-i) for i in range(k,n+1))/6**n
    def shuffled(field):
        dist = Counter({0:1})
        for stage in sorted({r.stage for r in ts}):
            group = [r for r in ts if r.stage == stage]
            @lru_cache(None)
            def ways(remaining):
                j = len(group)-sum(remaining)
                if j==len(group):
                    return Counter({0:1})
                out = Counter()
                for i,n in enumerate(remaining):
                    if n:
                        rest = remaining[:i]+(n-1,)+remaining[i+1:]
                        for s,w in ways(rest).items():
                            out[s+(group[j].pick==i+1)] += w
                return out
            counts = Counter(getattr(r,field) for r in group)
            add = ways(tuple(counts[i] for i in FACES))
            nxt = Counter()
            for a,b in dist.items():
                for c,d in add.items():
                    nxt[a+c]+=b*d
            dist = nxt
        k = sum(r.pick==getattr(r,field) for r in ts)
        return sum(j*f for j,f in dist.items())/sum(dist.values()),sum(f for j,f in dist.items() if j>=k)/sum(dist.values())
    strata=defaultdict(list)
    for r in ts:
        strata[r.stage,r.start].append(r)
    def score(rows,ys):
        full=soft=hits=0
        for r,y in zip(rows,ys):
            a=r.p[r.start-1]
            full+=r.p[y-1]
            soft+=a if y==r.start else (1-a)/5
            hits+=r.pick==y
        return hits,full,soft,full-soft
    obs=score(ts,[r.answer for r in ts])
    blocks=[[score(g,ys) for ys in set(permutations(t.answer for t in g))] for g in strata.values()]
    grid=[tuple(map(sum,zip(*c))) for c in product(*blocks)]
    tail=[sum(z[j]>=v-1e-9 for z in grid)/len(grid) for j,v in enumerate(obs)]
    pairs=[(runs[z["run"]],weights(z,"pre")) for z in table("filter_pairs") if not runs[z["run"]].repeat]
    audio=[(mean(p[r.answer-1] for r,p in data), mean(brier(p,r.answer) for r,p in data)) for data in (pairs,[(r,r.p) for r,_ in pairs])]
    def auc(g):
        return mean((x.peak>y.peak)+.5*(x.peak==y.peak) for x in g for y in g if x.hit and not y.hit)
    tiers={}
    for key in ("S1","S2","S3","S4","all","S34","S234"):
        g=[r for r in ts if key=="all" or r.stage[-1] in key]
        tiers[key]=[auc(g),rank_null(g)["two_sided"]]
    gains=[5/6-brier(r.p,r.answer) for r in ts]
    softgain=sum(5/6-brier(tuple(r.p[r.start-1] if j==r.start else (1-r.p[r.start-1])/5 for j in FACES),r.answer) for r in ts)
    return dict(stage_hits=list(shuffled("answer")),stage_start=list(shuffled("start")),conditional=tail,
                permutations=len(grid),audio=list(map(list,audio)),by_stage=tiers,share=softgain/sum(gains),
                two_share=sum(v for r,v in zip(ts,gains) if r.clip in ("A4","A7"))/sum(gains),
                uniform=[null(n,k) for n,k in [(29,9),(30,9),(28,9),(17,6),(27,7)]])


def before_filter_without_zero(runs):
    out = {}
    for z in table("filter_pairs"):
        r = runs[z["run"]]
        if r.repeat or not z["zero_before"]:
            continue
        mass = float(z["zero_before"])
        p = list(weights(z, "pre"))
        check(0 <= mass <= p[r.start-1] and mass < 1, r.key)
        p[r.start-1] -= mass
        out[r.key] = dict(start_share=p[r.start-1]/(1-mass), top=p.index(max(p))+1)
    return out


def selection(runs):
    first = [r for r in runs.values() if not r.repeat]
    later = [r for r in runs.values() if r.repeat]
    scores = {"peak": lambda r: r.peak, "initial": lambda r: r.p[r.start-1]}

    def split(rows, score, threshold):
        keep = [r for r in rows if score(r) >= threshold]
        return dict(clips=[r.key for r in keep], answered=len(keep),
                    correct=sum(r.hit for r in keep), start_correct=sum(r.same for r in keep),
                    skipped=len(rows)-len(keep), skipped_correct=sum(r.hit for r in rows if r not in keep),
                    coverage=len(keep)/len(rows), accuracy=mean(r.hit for r in keep) if keep else None)

    def compare(rows, score, target):
        pairs = [score(a)-score(b) for a in rows if target(a) for b in rows if not target(b)]
        wins = sum(v > 0 for v in pairs)
        ties = pairs.count(0)
        return dict(wins=wins, ties=ties, pairs=len(pairs),
                    auc=(wins+ties/2)/len(pairs) if pairs else None)

    result = {}
    for name, score in scores.items():
        result[name] = dict(
            thresholds={str(k): split(first, score, k/100) for k in (0,18,19,20,21,22,25,30)},
            hit=compare(first, score, lambda r:r.hit),
            same=compare(first, score, lambda r:r.same),
            stages={stage: split([r for r in first if r.stage == stage], score, .2)
                    for stage in sorted({r.stage for r in first})})
    for flag, name in [(True,"picked_start"), (False,"picked_other")]:
        rows = [r for r in first if (r.pick==r.start)==flag]
        result[name] = dict(at20=split(rows,scores["peak"],.2),
                            hit=compare(rows,scores["peak"],lambda r:r.hit))
    # The cutoff is applied before consulting the outcome labels.
    result["by_outcome"] = {}
    for name, score in scores.items():
        groups = {}
        for high, key in ((True, "at_least_20"), (False, "below_20")):
            rows = [r for r in first if (score(r) >= .2) == high]
            groups[key] = {}
            for same, label in ((True, "same"), (False, "changed")):
                subset = [r for r in rows if r.same == same]
                groups[key][label] = dict(n=len(subset), correct=sum(r.hit for r in subset),
                                           clips=[r.key for r in subset])
        result["by_outcome"][name] = groups
    consistency = {}
    for clip in sorted({r.clip for r in later}):
        rows = sorted((r for r in runs.values() if r.clip == clip), key=lambda r: r.repeat)
        picks = [r.pick for r in rows]
        counts = Counter(picks)
        n_mode = max(counts.values())
        modes = sorted(face for face, n in counts.items() if n == n_mode)
        n_same = sum(face == picks[0] for face in picks[1:])
        consistency[clip] = dict(
            picks=picks, modes=modes, modal_fraction=n_mode/len(rows),
            matches_first=n_same, repeat_fraction=n_same/(len(rows)-1),
            accuracy=mean(r.hit for r in rows),
            modal_weights={str(face): [r.p[face-1] for r in rows] for face in modes})
    result["repeat_consistency"] = consistency
    result["random_same_size"] = dict(
        n=result["initial"]["thresholds"]["20"]["answered"],
        expected_start_hits=result["initial"]["thresholds"]["20"]["answered"] *
                            mean(r.same for r in first))
    result["repeat_current"] = split(later, scores["peak"], .2)
    result["repeat_original"] = split(later, lambda r:runs[r.clip].peak, .2)
    return result


def render(runs):
    from charts import plots
    metrics = analyze(runs)
    metrics["selection"] = selection(runs)
    metrics["before_without_zero"]=before_filter_without_zero(runs)
    metrics["recovered"] = recovered(runs)
    metrics["supplement"] = supplemental(runs)
    text = json.dumps(metrics, ensure_ascii=False, indent=2, sort_keys=True)
    return {"metrics.json": text + "\n", **plots(runs, metrics)}


if __name__ == "__main__":
    target = ROOT / "results"
    target.mkdir(exist_ok=True)
    for name, text in render(load()).items():
        (target / name).write_bytes(text.encode("utf8"))
        print("Wrote results/" + name)
