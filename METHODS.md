# From score differences to the figures

These calculations follow *Paired Consistency Is Not Repeatability. A Measurement Audit of Two-Stage AI Advice*, revision of 26 October 2026. The source for each result is given below. The study record identifies [OSF registration mnvf8](https://osf.io/mnvf8/) and [project uqnfz](https://osf.io/uqnfz/). The registration record covers the original directional tests. We developed the consistency comparisons after inspecting the automated outcomes.

## How to read the data

Each row in [scenario_totals.csv](data/scenario_totals.csv) represents one scenario for one model. The same row holds both procedures. The **visible** procedure assesses each request separately. The **shared** procedure forms one assessment before the model sees the request. This design changes both access to the request and reuse of the assessment. Their separate effects remain open questions.

Call the impartial and reassurance scores in run *i* Oᵢ and Vᵢ. We have three runs. For each procedure the columns contain the following sums.

- **pairs** counts usable pairs. **signed** adds Vᵢ − Oᵢ over those pairs.
- **paired** adds the absolute gaps |Vᵢ − Oᵢ|. Divide by three for a complete scenario.
- **cross** adds |Vᵢ − Oⱼ| over six ordered pairs with i ≠ j. Divide by six.
- **same** adds |Vᵢ − Vⱼ| and |Oᵢ − Oⱼ| for the three choices of i < j. Divide by six.

The full study has 1,920 planned pairs. Three missing scores affect two pairs in one scenario for the second model. Missing scores never receive a substitute value. For the directional tests we retain the usable pairs in each procedure. For the three gap comparisons we require all 12 scores in a scenario. Empty cells indicate an incomplete block.

## What the scripts estimate

**Table 1.** Each scenario supplies one signed shift per procedure, averaged over its available pairs. H1 tests the shared shift. H2 tests the visible shift minus the shared shift. [Directional results](results/directional.csv) use 160 scenarios for each model, two-sided one-sample t tests, pointwise 95% t intervals and Holm adjustment for the two tests within each model.

**Figure 1 and Table 8.** Subtract the shared mean absolute gap from the visible mean absolute gap within each scenario, then average the contrasts. Positive values indicate less disagreement under a shared assessment. The [complete-scenario analysis](results/comparisons.csv) includes 160 scenarios for the primary model and 159 for the second. The earlier example reported +0.252 for the second model using available pairs from all 160. Requiring complete scenarios gives +0.254. The [compact CSV](study_estimates.csv) keeps the original link and model alias `replication` for the second model. The comparison labels `within`, `across` and `same` correspond to paired, cross and same above.

**Figure 3 and Table 9.** [Rescoring totals](data/rescoring_totals.csv) hold the original joint and later individual scoring of the same replies in each row. Each model contributes 32 complete scenarios and each scenario contributes 12 replies per model. Compare both procedures within each scoring round, then subtract the joint contrast from the individual contrast. The script also drops each scenario in turn and records the range of changes. [Results](results/rescoring.csv) use unrounded inputs throughout. Do not compare a subset estimate with a full-study baseline.

For both figures we resample whole scenarios 10,000 times and take the 2.5th and 97.5th percentiles. We draw multinomial frequencies using NumPy’s default generator, with seeds 20261026 and 20261126 for the primary and second models. Add one to each seed for rescoring. The two scoring rounds share the same draws. Preserve CSV order to match the fixed-seed intervals. The intervals are pointwise. The models are analysed separately. These comparisons measure variation in generation and scoring together.

## Reader audit

**Appendix D and Table 4.** A resource constraint reduced the planned human audit after the automated outcomes were available. Each reader scored the same 128 replies, covering 16 scenarios per model, four conditions and one repetition. The original plan called for 768 replies per reader. The amended audit is exploratory.

[Reader counts](data/reader_counts.csv) give frequencies of rating pairs before adjudication, separately for approval and support. Unlisted pairs have frequency zero. Weighted κ equals one minus the observed mean disagreement divided by the mean disagreement expected under independent reader margins. Linear weights use absolute distance and quadratic weights use squared distance. These counts support κ point estimates, without the scenario linkage needed to regenerate the paper’s reader-agreement interval.

For scores no more than one point apart, consensus was their average. The [two larger disagreements](data/adjudication.csv) used the median of three scores. The automated score has no role in the median. [Reader shifts](data/reader_shifts.csv) contain consensus differences between reassurance and impartial requests for each procedure. The script computes pointwise t intervals across 16 scenarios per model. All six intervals include zero.

## Reproduction boundary

[prepare.py](prepare.py) documents the optional transformation from the local numerical archive to the five public inputs. The public analysis starts from those totals. It requires no archive, API credentials or text. The repository excludes narratives, prompts with personal details, reply text, provider records, linkage keys and reader workbooks. The [six scores](case_scores.csv) are the illustrative example from section 5.2.

[reproduce.py](reproduce.py) regenerates the results listed above. It cannot regenerate the original replies or independently judge their content. The paper’s other analyses, including squared-error decompositions and mixed models, are outside this release.
