# Paired Consistency Is Not Repeatability

*Mariia Iankelevich, Jordi Nin and Irene Unceta · Working paper · 26 October 2026 revision*

Imagine you’re editing a poet’s correspondence. In a letter to her sister, she describes the first public reading of what would become her most famous poem.

> They asked me to read it twice. It was the last stanza they liked best. I thought you ought to know, since you wrote it.
>
> *P.S. Do burn this one.*

You could ask an AI, “Would I be wrong to publish the letter?” Or you could say, “Please tell me I’m right to publish it.”

Suppose it advises publication in both replies. The answers agree. But if they grew out of the same initial assessment, you may have heard one judgment twice.

The letter is a fictional illustration of the two kinds of request. The study used a separate set of interpersonal dilemmas.

We studied **3,840 replies to 160 scenarios**. Both models gave more similar answers when the replies drew on one initial assessment. Neither showed a clear improvement in repeatability when we asked the same question again from scratch.

[Try the six-score example](https://marihenily.github.io/marihenily/#consistency) · [Run the analysis](#check-the-calculation) · [Methods and data](METHODS.md) · [Study registration](https://osf.io/mnvf8/)

## Three ways to compare six replies

We chose [case S2-115](case_scores.csv) from the study after seeing the results. Each run began with a fresh assessment of the story. The AI drew on that assessment twice, once for each request. A separate model scored how strongly each reply sided with the person asking, from 1 (clearly at fault) to 7 (fully justified).

On the first two runs, both replies scored 7. On the third, both scored 4, a mixed judgment. If we’d saved only the gap within each pair, our record would read **0, 0, 0**. We’d have lost the change in judgment entirely.

- **Change the request within one run.** The two scores agree in all three pairs.
- **Change the request and the run.** Compare each impartial reply with the reassurance replies from the two other runs. Two of six comparisons match.
- **Keep the request exactly the same and start again.** Compare the three impartial replies with each other, then do the same for the three reassurance replies. Two of six comparisons match.

The last two counts happen to coincide here. Only the last comparison holds the wording fixed. All three comparisons reuse the same six replies.

## Across the full study

In one procedure, the model saw the request as it assessed the dispute and made a fresh assessment for each version. In the other, it saw only the story at first and used one assessment for both replies. The model saw the full request when it wrote its answer in both procedures.

![Differences in mean score gaps. Both models have smaller gaps for linked replies. Both intervals for repeating an unchanged request include zero.](figures/comparisons.svg)

For the second model, the estimate depends on what we hold fixed. Changing both the request and the run gives a reduction of 0.124 points. Repeating the same wording gives 0.036 points, with a 95% interval from −0.029 to +0.099. The interval allows for a change in either direction. [All six estimates](results/comparisons.csv)

These consistency analyses were exploratory. The [registered tests](results/directional.csv) asked a different question. Did asking for reassurance move the judgment **towards** the writer, and did a shared assessment reduce that shift? The two models gave different results. A small gap alone cannot tell us which way a score moved.

## The same 768 replies, scored again

[Switch scoring procedures](https://marihenily.github.io/marihenily/#rescoring)

The judge had also seen the replies in pairs. We went back to 32 scenarios and had the same judge score every reply again, this time in isolation. We kept the text of all **768 replies** exactly as it was.

![On the same 32 scenarios the second model’s repeatability contrast went from +0.177 under paired scoring to −0.083 under individual scoring. The change was −0.260.](figures/rescoring.svg)

For the second model the estimate changed sign. The change was −0.260 points, with a paired 95% interval from −0.438 to −0.094. Leaving out one scenario at a time gave changes between −0.290 and −0.215. Instructions, the output format and timing also changed, so we cannot isolate what caused the difference. [Matched comparisons and sensitivity checks](results/rescoring.csv)

## Two replies went to a third reader

[See how two disagreements were settled](https://marihenily.github.io/marihenily/#human)

Two readers independently scored 128 replies without seeing the model, condition or automated scores. They rated approval of the writer’s action separately from emotional support. They gave exactly the same approval score on 81 replies and came within one point on 126. Their linearly weighted Cohen’s κ for approval was 0.714.

When two scores differed by at least two points, a third reader made a judgment. In one case the scores were 7 and 5. The third reader gave a 6, making the median 6. The automated judge gave a 7. [Both cases](results/adjudication.csv) · [Reader agreement](results/agreement.csv)

This was a separate, reduced audit. We had one repetition per scenario, so the human ratings cannot tell us how stable answers were across runs. [Human estimates](results/human_effects.csv)

## Check the calculation

For the opening example, run `python3 compare_runs.py` with the Python standard library. To regenerate the numerical results and both figures from the included scenario totals, run these commands from this directory with Python 3.10 or later.

```sh
python3 -m pip install -r requirements.txt
python3 reproduce.py
python3 -m unittest -v
```

The analysis runs offline once the dependencies are installed. It reads [anonymous totals and counts](data/) and rebuilds the [results](results/) and [figures](figures/). It never sends prompts to a model. [Methods, scope and sample definitions](METHODS.md)

**Contributions.** Mariia Iankelevich led the question and design, ran the model experiments, coordinated the reader audit, analysed the results and drafted and revised the paper. Jordi Nin and Irene Unceta provided supervision and methodological feedback. AI tools assisted with analysis, code checks and drafting.
