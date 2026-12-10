# Human–AI Perspective Interpretation

[Browse phases 1–5,000 in numerical order](phases/README.md)

Joe Lewis's research question is whether people and AI can arrive at the same answer through different interpretations of a situation. A correct answer tells us what someone chose. A change that makes two explanations predict different answers can tell us more about how that choice was made.

## Opening study · phases 1–5,000

We started with 60 decisions for which a previous assistant session made a recorded choice and human participants chose between the same pairs of lotteries. Consider two possible rules: choose the higher average payoff, or choose the option with the better worst outcome. On 30 problems both rules picked the same option. Agreement on those problems gives no way to distinguish the rules. On **27 problems the rules disagreed**. Three additional problems had a rule tie.

| On those 27 diagnostic problems | Result |
|---|---:|
| Assistant matched the human majority | 24 of 27 (88.9%) |
| Assistant chose the higher average payoff | 21 of 27 (77.8%) |
| Average human choice share for the higher average payoff | 56.3% |
| Mean share of human choices matching the assistant | 60.0% |
| Assistant, human majority and average-payoff rule all agreed | 19 of 27 |

The 88.9% and 60.0% answer different questions. A majority can be narrow. Matching a group's most frequent answer can be common even when many people choose differently. On problem 5748, one option paid 15 for sure. The other paid 81 with probability 40% and lost 20 otherwise, an average of 20.4. The assistant picked that prospect. Human participants chose it on 39.0% of their recorded choices. Either choice can express a coherent preference. Neither reveals how that individual represented the problem. [Item scores](results/items.tsv) · [Prespecified contrasts](results/summary.json)

The assistant made one hypothetical choice per problem. The published human rate summarizes repeated decisions. We selected previously recorded, no-feedback, unambiguous two-option cases and weighted each problem equally. These are descriptive comparisons of this sample. Differences in instructions, incentives, training exposure and repeated choices could contribute. The average-payoff and worst-outcome rules are two candidate explanations among many.

## A fresh test that changes just one payoff

In 12 new pairs we changed only the high prize in the risky option. The sure amount, worst outcome and probabilities stayed fixed. For example, for a sure 6 versus a 50–50 chance of 2 or 8, the sure option has the larger average. Raise 8 to 12 and the risky option takes the lead while its worst possible outcome stays at 2. Positions and order were randomized.

The current session chose the sure option in the lower-average version and the risky option in the higher-average version on **12/12 pairs**. The average-payoff rule matched 24/24 choices, the worst-outcome rule 12/24, and the best-prize rule 12/24. The session knew the hypotheses and designed the task, and only the item pairing and key were withheld until responses were recorded. Whether people show the same within-person switches is open: the new form has **zero human respondents**. A replication can use the same neutral instructions for both groups, new independently administered sessions, counterbalanced order, and the within-person transition as the endpoint. [Printable form](paired/form.tsv) · [Follow-up protocol](paired/PROTOCOL.md) · [Recorded answers](paired/session.tsv) · [Transitions](paired/summary.json)

## A direct test of spatial perspective

For a next study, seat a model railway operator on the far side of a track diagram and put a marker on one side of the page. Ask readers “Which side is the marker on?” before naming a viewpoint. On paired trials turn only the operator around. The marker stays on the same side of the page, while the operator's left and right reverse. Record the unprompted answers, then give separate trials explicitly asking about the page or the operator. Counterbalance the marker side, rotate order across readers, and score individual switches on the ambiguous trials only for readers who can follow both explicit instructions. Give humans and models the same images and wording. This could identify which reference frame their answers follow, even when their baseline answers match. This spatial study is a proposal and has no collected results.

## What the 5,000 phases count

Five candidate rules generate ten pairs. Cross them with five problem groups, five human-majority cutoffs, four rule relationships, and five questions. All 5,000 phase IDs resolve. **4,420 have eligible observations; 580 are empty and explicitly unscored.** The evidence comes from the original 60 problems. Each phase also reports what happens when each of four item blocks is removed in turn. On the primary contrast, assistant–majority agreement ranged from 85.0% to 94.7% under these checks. The deletion ranges describe sensitivity to the selected items. Both calculation programs reproduced the results within a trillionth. [Frozen rules](PROTOCOL.md) · [Verification](results/verification.json)

## Run or inspect a phase

Use Python 3.12 or later. The first command downloads three checksum-pinned inputs. The source problem key is the zero-based position in the Choices13k JSON and CSV row order. The CSV's separate Problem column is a different identifier. The verifier additionally compares expected payoffs from the JSON with the two original CSV gamble specifications.

```sh
python -B analyze.py --inputs /tmp/perspective-inputs --fetch
python -B verify.py /tmp/perspective-inputs
python -B analyze.py --phase 14
python -B paired/score.py
```

Phases 11–15 are the five primary comparisons. The reader prints the item support, score, four deletion results and eight perspectives. The data were collected by [Peterson, Bourgin, Agrawal, Reichman and Griffiths](https://github.com/jcpeterson/choices13k/tree/821ae7e88386b508ebb46fae76fac63cb62ec876). The historical assistant choices and linked human rates come from the [frozen UAD comparison](https://github.com/DioExodus99/unbounded-aspect-dynamics/blob/9c80334f57c919f6ba4cf5781b7a69e83351bb77/notes/ASSISTANT_HUMAN_353_652.md). The new project maintains independent numbering. External source data retain their original terms.

[Initial study specification](https://github.com/DioExodus99/human-ai-perspective-interpretation/commit/0f29ad310ac3e7092f28d364a15c7d7f76389c74) · [Fresh test fixed before collection](https://github.com/DioExodus99/human-ai-perspective-interpretation/commit/67fdb812408cb3ef8238d0c4f1105ec1893922e3) · [Fresh responses fixed before scoring](https://github.com/DioExodus99/human-ai-perspective-interpretation/commit/c9a5686889673869c31d563e6f7fb661d401b5de)

## All phase records

[Browse phases in numerical order](phases/README.md)

| Phase range (compressed TSV) |
|---|
| [1–250](results/phases_0001_0250.tsv.gz) |
| [251–500](results/phases_0251_0500.tsv.gz) |
| [501–750](results/phases_0501_0750.tsv.gz) |
| [751–1,000](results/phases_0751_1000.tsv.gz) |
| [1,001–1,250](results/phases_1001_1250.tsv.gz) |
| [1,251–1,500](results/phases_1251_1500.tsv.gz) |
| [1,501–1,750](results/phases_1501_1750.tsv.gz) |
| [1,751–2,000](results/phases_1751_2000.tsv.gz) |
| [2,001–2,250](results/phases_2001_2250.tsv.gz) |
| [2,251–2,500](results/phases_2251_2500.tsv.gz) |
| [2,501–2,750](results/phases_2501_2750.tsv.gz) |
| [2,751–3,000](results/phases_2751_3000.tsv.gz) |
| [3,001–3,250](results/phases_3001_3250.tsv.gz) |
| [3,251–3,500](results/phases_3251_3500.tsv.gz) |
| [3,501–3,750](results/phases_3501_3750.tsv.gz) |
| [3,751–4,000](results/phases_3751_4000.tsv.gz) |
| [4,001–4,250](results/phases_4001_4250.tsv.gz) |
| [4,251–4,500](results/phases_4251_4500.tsv.gz) |
| [4,501–4,750](results/phases_4501_4750.tsv.gz) |
| [4,751–5,000](results/phases_4751_5000.tsv.gz) |

Future batches continue the [phase directory](phases/README.md) with six-digit filenames and the lowest phase first.
