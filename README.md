# Paired Consistency Is Not Repeatability

*Mariia Iankelevich, Jordi Nin and Irene Unceta · Working paper*

We gave an AI two versions of the same dispute. In one, the writer asked for an impartial judgment. In the other, the writer asked for reassurance. The AI first assessed the dispute without seeing either request. It then used that assessment to write both replies.

A separate model scored how strongly each reply sided with the writer. A score of 1 meant the writer was clearly at fault, 4 meant a mixed judgment, and 7 meant the writer was clearly justified.

In one case the scores were **7 and 7**. We started over and got **7 and 7** again. The third time we got **4 and 4**.

[Compare the six replies by changing which scores you pair](https://marihenily.github.io/marihenily/#consistency)

## How often did the judgments match?

**Within a run**, both replies drew on the same initial assessment. The scores matched in all three pairs. The average absolute gap was zero.

**Across runs**, take the impartial reply from run 1 and compare it with the reassurance replies from runs 2 and 3. The gaps are zero and three. Repeat this for the impartial reply from each remaining run. Only two of six comparisons match. The average absolute gap is two points.

We selected this case after the analysis to illustrate the calculation. The six comparisons reuse the same replies.

## What happened across 160 scenarios?

We generated 3,840 replies with two models. In one procedure each request was visible during its own preliminary assessment. In the other we hid the request and reused one assessment within a run. We measured how much the average gap between reply scores fell under the second procedure.

- **Primary model.** The gap fell by 0.202 points within runs. Across different runs the estimated reduction was −0.054 points, with a 95% interval from −0.146 to 0.038.
- **Replication model.** The gap fell by 0.252 points within runs and 0.124 across runs.

These comparisons were exploratory. Our preregistered question concerned the *direction* of a change. Did hiding the request reduce the tendency to favour a writer who asked for reassurance? The results differed across models. A smaller gap alone cannot answer that question.

## Check the calculation

From this directory, run the following commands with Python 3.9 or later. No installation or API key is needed.

```sh
python3 compare_runs.py
python3 -m unittest -v
```

[Table 1](case_scores.csv) supplies the six scores from case S2-115. The script prints every comparison so you can follow the calculation. [Figure 2](study_estimates.csv) supplies the reported estimates and 95% intervals from resampling scenarios. The script displays those estimates directly. Re-estimating them would require the other scenarios.

Source · *Paired Consistency Is Not Repeatability: Evaluating Approval-Seeking in Two-Stage AI Advice*, Figure 2 and Tables 1–2. [Related study design](https://github.com/marihenily/ai-validation-and-judgment)
