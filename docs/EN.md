# Can ChatGPT identify which die rolls are easier to predict? A study of 29 recorded trials

[Chinese report](../README.md) · [Retest videos](RETEST.md) · [Predictions and video excerpts](RUNS.md) · [Data](../data/predictions.csv) · [Analysis](../results/metrics.json)

## 01　Motivation and research question

In a public demonstration, the die showed 5 before the shake. ChatGPT used the visible motion and collision sounds to predict 3. The reveal confirmed the prediction. We conducted 29 physical trials to investigate whether this approach improved accuracy and whether the simulated outcomes helped identify which predictions to trust before the reveal.

## 02　Accuracy of the predicted face

The operator recorded the initial face, covered the die with an opaque cup, shook the assembly and revealed the final face after the die settled. Each clip was analyzed in a separate conversation. Manual shaking varied across trials. In some clips, motion and sound alone gave no clear indication of whether the die had rolled. The same face can be uppermost at both ends even if the die turned over in between. The intended input ended before the reveal.

ChatGPT used external motion and collision sounds to model possible trajectories. It assigned each face a share of the simulated outcomes and picked the face with the largest share. For each of 29 clips, we evaluated the final explicit pick in the first conversation. Nine further responses to three clips served as a separate repeatability analysis.

ChatGPT and a rule that always predicted the starting face each scored 9/29 (31.0%). They were both right on seven clips. Only ChatGPT was right on trial 4 and B3. Only the starting-face rule was right on C8 and A6.

## 03　Three predictions of 4 with different outcomes

A3, A4 and A5 all started on 4, and the model predicted 4 each time. The simulated shares of 4 were 32.10%, 55.94% and 18.68%, respectively. A3 and A4 ended on 4. A5 ended on 6. Ranking these predictions by share would have placed the only incorrect answer last.

## 04　How simulated shares were calculated

In [B3](../records/B3.md), 740 of 54,000 simulated trajectories met the collision timing and settling criteria. Face 5 had the largest share at 152/740 (20.54%). The starting face, 4, accounted for 148/740 (20.00%). These percentages describe simulations of a single trial. We assessed their relationship to accuracy across recordings.

## 05　Selecting predictions before the reveal

We then assessed whether the largest simulated share could guide a decision to abstain. The model answered every time. We applied the 20% cutoff retrospectively.

| Largest share | Correct when initial and final faces matched | Correct when they differed | Total correct | Accuracy |
|---|---:|---:|---:|---:|
| At least 20% | 7/7 | 1/3 | 8/10 | 80.0% |
| Below 20% | 0/2 | 1/17 | 1/19 | 5.3% |

Retaining the ten predictions above or at the cutoff preserved eight of nine hits and avoided eighteen of twenty errors. Coverage was 34.5%. Selecting ten answers uniformly at random would retain 10 × 9/29, or about 3.10 correct predictions on average.

We also compared correct and incorrect predictions without a cutoff. The correct prediction had the larger simulated share in all 31 pairs with the same starting face, all 11 pairs that also shared a recording batch, and all seven that also shared a predicted face. The sets overlap. The last seven pairs use nine recordings, with at most four nonoverlapping pairs. [Matched comparisons](RESULTS.md)

## 06　The role of the starting face

Applying the same cutoff to the simulated share of the initial face selected the same ten clips. Predicting the initial face on these ten clips would have yielded seven hits. Selecting ten clips uniformly at random and using that same rule would yield an expected 3.10 hits. This comparison holds both the number of answers and the face-selection rule fixed.

Among the 18 clips in which ChatGPT predicted the starting face, seven of the nine predictions at or above the cutoff were correct. All nine below the cutoff were wrong.

Across all 29 clips, keeping the simulated weight of the initial face and splitting the rest equally preserved 92.9% of the improvement in mean Brier score over uniform weights. Where the die ended on a different face, the model identified that face twice in twenty attempts. The main evidence concerns the relationship between simulated weights and whether the initial face was uppermost again at the end.

In the later C and A batches alone, all eight predictions above or at the cutoff selected the starting face. Six were correct. None of the other nine predictions were correct.

## 07　Repeated predictions and direct confidence estimates

The most frequent answer appeared in 2/4 runs for B3 (50%), 3/4 for B4 (75%) and 2/4 for B5 (50%). Three of nine repeats reproduced the first pick. Selecting the highest-scoring run for each clip yielded three wrong answers. In particular, three runs for B4 predicted the correct face of five, but the run with the highest peak predicted six.

For each clip, we held the most frequent answer fixed and compared its simulated share across the four runs. The ranges were 5.64 percentage points for B3, 7.24 for B4 and 2.78 for B5. B4 had the most consistent answers and the largest variation in that share.

Among the nine additional responses, four met the 20% cutoff and two of those were correct.

A separate pilot asked for confidence before a direct guess without simulation. The five estimates were all approximately 16.7%, and the pilot stopped after five of twenty planned clips. These estimates offered little guidance for selecting answers.

## 08　Physical explanations for differences in predictability

A gentle shake may leave the die on its initial face. Other differences in predictability may reflect how clearly the hand, cup and contacts can be observed or how the simulations handle friction, restitution and geometry. A die may slide without tipping or roll and return to the same face. The initial and final faces alone cannot distinguish these paths.

We hypothesize that external observations may reveal when small differences in initial conditions strongly affect the motion, even when the precise final face is hard to predict. Identifying transient chaos would require independent evidence about separation of nearby trajectories over time. Uncertainty in cup displacement, contact parameters and audio matching can also broaden the simulated distribution.

## 09　Limitations

The study includes 29 physical trials. The nine repeats reused three recordings. The cutoff was chosen after reviewing outcomes. Hand movements, prompts, simulation parameters and analysis programs varied across recordings. B3 retained 740 trajectories, B4.3 retained 107 and C6 used a weighted summary of 35,693. The selection rule requires validation on new recordings under a common protocol.

## 10　Proposed validation

Fix both selection rules in advance and evaluate them on new recordings. Compare each selection with a random sample of equal size while always predicting the starting face. On the selected recordings, compare the starting-face rule with the model's answers.

A separate paired comparison asks the model to select the more predictable recording without simulations. Independent measurements of the die’s motion would test the hypothesis about sensitivity to initial conditions. [Study designs](PROTOCOL.md)

## 11　Data, code and reproducibility

Clip 1 was a feasibility pilot. For clip 2 the model predicted face 2 in both preliminary replies and chose face 4 after simulation. Clips 3–8 used a combined message. The shorter prompt is documented for all B runs and C1–C9. The B batch retained recordings with computer fan noise of unknown effect. Clips C1–C10 and A1–A7 were all included. Other footage with intrusive street noise was discarded before submission. All 19 adjacent pairs in the last three batches shared a boundary face.

Clip 8 was recut after an accidental upload including the reveal. A5 matches the report’s frame measurements, sound profiles and simulation counts. Eight generated analysis files for C1–C5 are unavailable. The five recordings, answers and six-face distributions are preserved. All 18 face counts for B3.3, B4.3 and B5.3 were checked against the original simulation archives. The [evidence log](EVIDENCE.md) documents these checks. Each public excerpt shows the initial and final faces. [Supporting records](PROCESS.md) include de-identified exchanges, excerpts from analysis reports, simulation tables and source listings. The 29 de-identified videos in the inputs folder end before the reveal. The display timestamps are preserved. Audio outside the muted intervals is unchanged. Hand details and backgrounds are blurred. Spoken labels were silenced in 26 clips. The altered hand detail may affect tracking. Use a fresh conversation for each clip, then consult the [mapping](../data/retest.csv) and the [answer clips](RUNS.md). The original uploads, chat pages and simulation environments remain private.

For offline review, extract the entire archive and open `index.html`, `records.html` or `retest.html` in the repository root.

Run `python check_records.py`, `python analyze.py` and `python -m unittest -v` with Python 3.10+ in the repository root to reproduce the statistics and charts.

### Related work

- [The three-dimensional dynamics of the die throw](https://pubs.aip.org/aip/cha/article-abstract/22/4/047504/341749/The-three-dimensional-dynamics-of-the-die-throw) examines how initial conditions and impacts affect die motion.
- [Physion](https://arxiv.org/abs/2106.08261) evaluates visual prediction of physical outcomes.
- [Language Models (Mostly) Know What They Know](https://arxiv.org/abs/2207.05221) distinguishes predicting whether an answer is known from evaluating a proposed answer.
- [Reliable Visual Question Answering](https://arxiv.org/abs/2204.13631) compares risk and coverage when a system may abstain.
- [TRAPSBench](https://arxiv.org/abs/2608.13167) studies when visual evidence permits physical inference.
- [ClueProbe](https://arxiv.org/abs/2611.34126) separates sufficient, partial and absent evidence in video questions.
