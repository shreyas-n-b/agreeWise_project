# AgreeWise: an evidence-grounded auditor for Terms & Conditions and Privacy Policies

**Author:** Shreyas N Biradar, Shravya 
**Course:** Prompt Engineering (CSAEC510), Case Study Based Learning

AgreeWise reads a Terms & Conditions or Privacy Policy and returns:

- **Flags**: statements that are a privacy or security concern, each with the verbatim policy quote and a cited provision of real law (India's DPDP Act 2023 or the EU GDPR).
- **Contradictions**: pairs of clauses that cannot both be relied on.
- **An ELI5 summary** and a **prioritized checklist** of what the user should do or ask.

It is a course case study, not a shippable product, and **not legal advice**.

---

## 1. Idea in one paragraph

A single prompt over a whole policy is fast, but it is conservative on long text and gives citations from memory that nobody can check. AgreeWise splits the work into small stages, each with its own prompt, and lets **code verify the model**: every quote must exist in the policy and every citation must be a provision that was actually retrieved. The rule is **evidence or nothing**.

I built two systems and compared them on three policies:

| Version | What it is |
|---|---|
| **v0** | Baseline: one prompt, whole policy, structured output (`prompts/baseline/v0.txt`, never edited) |
| **v1** | Multi-stage pipeline with RAG and validators |
| **v2** | v1 with a revised grounding prompt, one added rule in the contradiction prompt, and two added law provisions |

## 2. Pipeline

```mermaid
flowchart LR
  A[Policy text] --> B[Clean + 300-word windows]
  B --> C[Extract statements<br/>role + few-shot, JSON]
  C --> D{Quote found in policy?}
  D -- no: retry once, else drop --> C
  D -- yes --> E[FAISS: 2 DPDP + 2 GDPR provisions]
  E --> F[Ground + cite<br/>LLM sees only retrieved text]
  F --> G{Cited ID was retrieved?}
  G -- no: retry once, else no_provision_found --> F
  G -- yes --> H[Flags]
  C --> I[Contradiction check<br/>chain-of-thought by category]
  H --> J[ELI5 summary + checklist]
  I --> J
  J --> K[JSON + Markdown report + LangFuse trace]
```

Design decisions that matter:

- **Windows, not sentences.** Real policies pasted from the web have link text on separate lines, so sentence-level chunks came out fragmented. The pipeline reads ~300-word, boundary-aware windows (max 400, 40-word overlap only after a forced break).
- **Tolerant but strict quote check.** The validator ignores whitespace and `*` markup but nothing else, so web-paste noise is accepted and a changed or invented word is rejected.
- **Quotes are never retyped by later stages.** Contradiction and summary stages refer to statements by number; code attaches the exact quote.
- **Retrieval returns both laws.** Each statement gets 2 DPDP and 2 GDPR candidates (a flat top-4 let four GDPR-33 paragraphs crowd out DPDP-8(6)).
- **Law corpus:** 70 provisions copied verbatim from the official sources (DPDP Act 2023 from the eGazette PDF, GDPR from the EU Publications Office). The Act only, not the DPDP Rules.

## 3. Syllabus coverage

| Unit | Topic | Where it is used |
|---|---|---|
| I | Five principles of prompting (give direction, specify format, provide examples, evaluate quality, divide labour) | Role and task in every prompt; fixed JSON schemas; few-shot examples; the evaluation harness; the work divided into stages |
| II | Role prompting, JSON output, chunking, ELI5, hallucination control via references | Analyst and reviewer roles; Pydantic structured output; `chunker.py`; `summ_v1.txt`; quote and citation validators |
| III | Prompt templates, LCEL, few-shot templates, structured extraction | `ChatPromptTemplate`, `FewShotChatMessagePromptTemplate`, `prompt \| llm.with_structured_output(...)` in every stage |
| IV | RAG with FAISS, chain-of-thought | `retriever.py` (FAISS, normalized vectors); `reasoning` field before the verdict in `contra_*.txt` |
| V | LangFuse tracing | `tracing.py`: one trace per run, one span per stage, every LLM call recorded |

Deliberately skipped: Pinecone, ReAct agents, memory, parallel function calling, streaming, translation, YAML, mock CSV.

## 4. Setup (Windows, PowerShell)

Tested with Python 3.14, LangChain 1.5, Gemini free API key (AI Studio).

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install langchain==1.5.2 langchain-core==1.8.5 langchain-google-genai==4.5.3 pydantic==2.14.4 faiss-cpu==1.16.0 langfuse==5.2.0 python-dotenv==1.2.4
```

Create a `.env` file in the project root (never commit it):

```
LLM_PROVIDER=<provider name used in llm.py>
LLM_API_KEY=<your Gemini API key>
LLM_MODEL=gemini-3.5-flash-lite
LLM_EMBED_MODEL=gemini-embedding-001
LLM_RPM=8
LLM_CACHE=on

# optional tracing
LANGFUSE_PUBLIC_KEY=<pk-lf-...>
LANGFUSE_SECRET_KEY=<sk-lf-...>
LANGFUSE_HOST=https://cloud.langfuse.com
# LANGFUSE_TRACING=off      (uncomment to disable tracing)
```

A harmless `Failed to find real location of ...python.exe` message can appear on venv runs.

## 5. Running it

All commands run from the project folder with the venv active. `<stem>` is a policy file name without `.txt`.

**One policy**

```powershell
python -m src.baseline.run_baseline data/policies/<stem>.txt        # v0  -> results/baseline_v0/<stem>.json
python -m src.pipeline.run_pipeline data/policies/<stem>.txt        # v1  -> results/pipeline_v1/<stem>.json + .md

$env:PROMPT_VERSION="v2"                                            # v2  -> results/pipeline_v2/<stem>.json + .md
python -m src.pipeline.run_pipeline data/policies/<stem>.txt
Remove-Item Env:PROMPT_VERSION
```

The `.md` file is the readable report (summary, checklist, concerns with quote and law reference, contradictions, run statistics).

**A test set of several policies**

```powershell
$set = "synthetic_acmefit","spotify","whatsapp"

foreach ($s in $set) { python -m src.baseline.run_baseline "data/policies/$s.txt" }
foreach ($s in $set) { python -m src.pipeline.run_pipeline "data/policies/$s.txt" }

$env:PROMPT_VERSION="v2"
foreach ($s in $set) { python -m src.pipeline.run_pipeline "data/policies/$s.txt" }
Remove-Item Env:PROMPT_VERSION

python -m src.eval.compare @set          # writes results/comparison.md and comparison.json
```

**Adding your own policy**

1. Save the plain text as `data/policies/<stem>.txt`. An optional metadata header is stripped if it ends with a line of 10 or more `=` characters.
2. Run the commands above. No answer key is needed to get a report.
3. To score it, write `data/policies/<stem>.truth.json` and validate it with `python -m src.eval.check_truth <stem>` (add `--sheet` to write a numbered clause sheet that helps annotation):

```json
{"policy": "<stem>", "issues": [
  {"id": "X1", "type": "flag", "category": "storage",
   "quote": "one exact sentence from the policy.", "note": "why it is a concern"},
  {"id": "X2", "type": "contradiction",
   "quote": "first sentence.", "quote_b": "second sentence.", "note": "why they conflict"}
]}
```

Categories: `collection`, `sharing`, `storage`, `user_rights`, `security`.

**Reproducibility and cost**

- Responses are cached in `.cache/llm`, so re-running the same input is instant and free. Set `LLM_CACHE=off` for fresh measured runs.
- The chat model ignores the temperature setting (fixed sampling), so caching is the only way to reproduce a run exactly.
- A long policy costs about 28 LLM calls and 100k tokens. With `LLM_RPM=8` that is about 3.5 minutes.

## 6. Evaluation

**Data.** One synthetic policy with 7 planted issues (5 flags, 2 contradictions), and excerpts of the real Spotify and WhatsApp policies (9 and 11 issues). The real-policy answer keys were drafted with AI assistance before any model output on those policies existed, then reviewed by the author, and validated with `check_truth`. Single annotator.

**Scoring.** A flag-type issue is *caught* if an output flag or contradiction quote overlaps the truth quote (whitespace-insensitive, containment). A contradiction needs both sides for full credit. Flags matching no truth quote are listed as *extras* and reviewed manually, because a valid issue the annotator missed should not count as an error.

### Results (`results/comparison.md` has the full tables)

| Policy | System | Issues caught | Flags | Precision (extras) | Fabricated quotes | LLM calls | Tokens (in + out) |
|---|---|---|---|---|---|---|---|
| Synthetic | v0 | 4 of 7 (+1 partial) | 5 | 1.00 (0) | 0 / 11 | 1 | 2,224 |
| | v1 | 6 of 7 | 6 | 1.00 (0) | 0 / 16 | 12 | 26,475 |
| | v2 | 6 of 7 | 7 | 0.86 (1) | 0 / 19 | 13 | 29,467 |
| Spotify | v0 | 2 of 9 | 2 | 1.00 (0) | 0 / 5 | 1 | 4,021 |
| | v1 | 2 of 9 | 8 | 0.25 (6) | 0 / 18 | 28 | 97,773 |
| | v2 | 7 of 9 | 14 | 0.50 (7) | 0 / 24 | 28 | 101,410 |
| WhatsApp | v0 | 0 of 11 | 2 | 0.00 (2) | 0 / 4 | 1 | 3,738 |
| | v1 | 4 of 11 | 9 | 0.44 (5) | 0 / 17 | 28 | 97,568 |
| | v2 | 7 of 11 | 15 | 0.47 (8) | 0 / 22 | 28 | 102,424 |

Totals over all 27 issues: **v0 6, v1 12, v2 20**. On the two real policies alone (20 issues): **v0 2, v1 6, v2 14**.

### How to read this

- **v1 beat v0 on the held-out real policies** (6 against 2 of 20), at about 25 times the tokens and about 20 times the wall-clock time (about 215 s against 11 s). The baseline's weakness on long text was that it returned only 2 flags per policy.
- **v2's gain is optimistic.** v2 was designed after I had seen which issues v1 missed on Spotify and WhatsApp, and its list of typical concerns resembles the categories in the answer keys. Treat v0 to v1 as the held-out result and v2 as a post-error-analysis improvement; a third unseen policy is needed to test it properly.
- **Recall rose, precision stayed low.** Roughly half of the extras are defensible findings the keys did not list (open-ended retention, cross-border transfer); the rest are weak or near-duplicate flags (for example a public support-forum profile name, or a user-chosen sharing feature).
- **The v0 baseline was never tuned**, while v1 and v2 were. A tuned baseline might close part of the gap; that was not tested.
- **Latency is throttle-bound**: with 8 requests per minute, time is about 7.5 s times the number of calls. Calls and tokens are the cost metrics to trust.
- **Citations all exist in the corpus, but existence is not fit.** The validator proves an ID was among the retrieved provisions, not that it is the best one (for example, GDPR-15(1) was cited for a statement about sharing with other users).

### Evidence-or-nothing validators

- **Fabricated quotes: 0** in every output of every system on every policy. The baseline did not fabricate quotes either on this sample, so the validators are protection, not a measured improvement.
- **Quote validator fired** on both real policies (3 invalid first-pass quotes each). On Spotify all 3 stayed invalid and were dropped; on WhatsApp the retry recovered all 3.
- **Citation validator fired once** (synthetic, v2): the model cited an ID outside the candidate list, the retry fixed it, and nothing was dropped.

## 7. Prompt iteration log

| # | Change | Why (evidence) | Result |
|---|---|---|---|
| 1 | Sentence clauses to 300-word windows | Web-paste policies fragment sentences and drift section labels | 7 to 8 windows per real policy, no dropped text |
| 2 | Retrieval: flat top-4 to 2 DPDP + 2 GDPR | All first-run citations were GDPR; for breach notice, four GDPR-33 paragraphs displaced DPDP-8(6) | DPDP-8(6) cited correctly |
| 3 | Retrieval search width 20 to all provisions | Issue I7 lost its DPDP candidates and flipped to "no flag" | I7 caught again |
| 4 | **Grounding prompt v1 to v2** (below) | 13 of 14 v1 misses on the real policies were lost at grounding, with the right provision already retrieved | Spotify 2 to 7, WhatsApp 4 to 7, synthetic 6 to 6 |
| 5 | Contradiction prompt: one added "does not count" rule (risk plus its safeguard) | One Spotify pair looked like a false positive | **No effect**: the same pair is still reported |
| 6 | Corpus: added DPDP-2(f) "child" and GDPR-8(1) | Hypothesis: the model cannot judge "13 and above" without the definition of a child | **Hypothesis rejected** (below) |

**Grounding v1 to v2.** v1 flagged only statements that clearly conflicted with a candidate provision. v2 adds typical concern patterns (undefined or open-ended retention, weaker-protection transfers, conditional or discretionary rights, broad onward sharing, vague notice), says to flag unless the statement itself fixes the problem, tells the model to pick the provision whose subject matches rather than the first listed, and requires the explanation to name only the cited law (0 law-name mismatches in all three v2 runs).

**What did not work.**

- **Age limits stay undetected** (I4 and S9: 0 of 2 in every version). After adding the definition of a child, DPDP-2(f), GDPR-8(1) and DPDP-9 were all retrieved at ranks 1 to 3 and the model still judged "13 and above" as no concern. A likely reason is that GDPR-8(1) allows member states to lower the age to 13; this was not investigated further.
- **DPDP citations dropped.** v1: 9 of 23 flags cite DPDP. v2: 2 of 36. The model prefers GDPR provisions when both are offered. The India-law angle is therefore only partly delivered by v2.
- **Contradiction precision on real policies is 0 of 1.** The one Spotify pair confirmed in both v1 and v2 contrasts "countries with weaker laws" with "countries covered by adequacy decisions", which are different country sets. It also led the user-facing Spotify summary. No real contradictions are annotated, so contradiction recall was only measured on the synthetic policy (v1 and v2 both 2 of 2; v0 1 full and 1 partial).
- **Other v2 misses:** S5 (rights depend on the legal basis), W3 (location used for diagnostics), W5 (extraction miss), W9 (deletion does not remove others' copies), W11 (broad activity collection).

## 8. Tracing (LangFuse)

Each run is one trace tagged with the version and policy. The pipeline trace has a span per stage (`extract`, `ground`, `contradictions`, `summary`) with every LLM call recorded as a generation underneath (17 observations for the synthetic run: 1 root, 4 stages, 12 generations). Tracing is a no-op when the keys are missing. A screenshot of a trace is in `docs/langfuse_trace.png`.

## 9. Project layout

```
data/policies/           policy .txt files and .truth.json answer keys
data/law_corpus/         provisions.json (70 verbatim provisions) and _sources/
prompts/baseline/        v0.txt
prompts/pipeline/        extract_v1.txt, extract_v1_examples.json, ground_v1.txt, ground_v2.txt,
                         contra_v1.txt, contra_v2.txt, summ_v1.txt
src/common/              llm.py, schema.py, text.py, tracing.py
src/baseline/            run_baseline.py
src/pipeline/            chunker.py, classifier.py, validators.py, retriever.py, grounder.py,
                         contradictions.py, summarizer.py, run_pipeline.py
src/eval/                check_truth.py, compare.py
results/                 baseline_v0/, pipeline_v1/, pipeline_v2/, comparison.md, comparison.json
```

## 10. Limitations

- **Small, single-annotator evaluation:** 27 issues over 3 policies, one annotator, answer keys drafted with AI assistance. One run per configuration; the model's fixed sampling means results can change between uncached runs (issue I7 flipped between two v1 runs).
- **v2 is not held-out** (section 6). Its numbers show what error analysis can fix, not how it generalizes.
- **Precision is judged by one reader** and the strict quote-overlap scoring penalizes valid flags on neighbouring sentences.
- **Law corpus:** the DPDP Act and selected GDPR provisions only; the DPDP Rules are not covered. Grounding is a model judgment over the retrieved text, and a citation that exists is not always the best fit.
- **v0 citation counts are approximate**: free-text citations are parsed with a regular expression. On the synthetic policy the v0 count moved after the corpus gained GDPR-8(1) because a combined citation was parsed as GDPR article 8, so treat v0 citation columns as indicative.
- **Cost:** v1 and v2 use about 25 times the tokens of v0 and are throttle-bound on a free API key.
- Free-tier quota was never verified; no rate-limit errors occurred in any run.
- This is a study of prompting techniques, not legal advice.

## 11. Future work

- Ask the grounder for one reference per law so DPDP is always cited alongside GDPR.
- Add a deterministic check for numeric age limits against the cited provision.
- Re-evaluate v2 on a third, unseen policy and repeat runs to measure variance.
- Annotate real contradictions to measure contradiction recall and precision.
- Tune the baseline equally, for a fairer v0 comparison.

## 12. AI assistance disclosure

The code and prompts were developed with AI assistance (Claude, via an agentic IDE). The real-policy answer keys were drafted with AI assistance and reviewed by the author. All results in this README come from runs of the code in this repository.
