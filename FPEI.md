# FPEI: Constructive Episodic Intelligence

## Why this file exists

This is the starting brief for FPEI: a research programme about how a machine
can preserve and use episodes from its past, construct grounded possibilities,
and adapt its models of the world and itself through feedback. It gathers the
research direction, core ideas, equations, likely bottlenecks, and an experiment
sequence in one place. The synthetic dataset currently stored in `data/` is
excluded from this work unless the project owner explicitly reauthorizes it.
Experiments will use only external data the project owner selects and filters.

The goal is not to claim that a machine has human-like consciousness, unlimited
reasoning, or genuinely “undetermined” inner experience. The goal is to make
new behavior measurable: the system should discover a connection that was not
stored as a ready-made answer, explain which memories led to it, and pass an
independent check.

## The central question

Can a machine preserve episodes with their relationships and sources, retrieve
and combine them to form reliable conclusions or possible futures, and improve
its decisions through feedback without confusing records, inferences, and
imagined events?

“An infinite chain” is a motivating image, not a literal engineering
requirement. A real system has finite storage, time, and compute. FPEI should
test whether it can keep extending its useful reach as its memory grows, without
letting errors, repetitive loops, or retrieval cost grow out of control.

## Research direction and boundaries

The broader direction is **persistent episodic memory, constructive
simulation, adaptive world modelling, and self-model-based decision-making**.
The current FPEI-CLM work is a possible foundation: preserve episode fragments
and their relationships so they can be retrieved and combined under controlled
conditions. It is not yet a complete adaptive agent.

Keep these capabilities distinct:

- **Episodic memory** records particular events with time, context, and source.
- **Semantic memory** stores general facts or regularities distilled across
  episodes.
- **Procedural memory** stores how to perform a task or sequence of actions.
- **World model** estimates how the environment changes, including after an
  action.
- **Self-model** represents the system’s own history, current state,
  capabilities, goals, and limitations.
- **Planner** compares possible actions using predicted consequences and
  objectives.

These components can cooperate, but they are not interchangeable. Remembering
an event is not the same as predicting what will happen next; a prediction is
not a recorded fact; and a self-model does not establish subjective experience.
FPEI should make functional claims that can be tested, not claims about
consciousness.

## A longer-term architecture to investigate

The research programme can grow through this cycle:

1. **Perceive and interact.** Receive observations and record actions and
   outcomes.
2. **Segment events.** Extract entities, actions, time, context, goals, and
   relationships from the stream.
3. **Preserve episodic fragments.** Store event details with provenance,
   temporal links, and pointers to the original evidence.
4. **Retrieve and reconstruct.** Answer questions about the past while marking
   which details are recalled and which are reconstructed.
5. **Construct simulations.** Combine past fragments into hypothetical
   scenarios without altering the historical record.
6. **Update world and self models.** Compare expected and observed outcomes;
   update estimates of the environment and of the system’s own capabilities.
7. **Evaluate and act.** Compare candidate actions against goals, risk,
   resources, and consistency with evidence.
8. **Learn from feedback.** Record consequences, correct predictions, and
   consolidate or reorganize memory under explicit controls.

This is a proposed architecture, not a validated model of human cognition.
Keep historical records separate from generated scenarios. Keep the world
model separate from the self-model. Any memory or self-model update should be
logged and evaluated; the system should not silently rewrite its objectives or
its evidence.

## Separate past, inference, and possibility

Every piece of information used in a conclusion should retain its epistemic
status:

- **Observed:** directly present in an input or interaction.
- **Recalled:** retrieved from an earlier episode.
- **Inferred:** derived from one or more memories and explicit relations.
- **Reconstructed:** a best-effort account of an incomplete past event.
- **Simulated:** a hypothetical event assembled for reasoning or planning.
- **Predicted:** an estimate of what may happen in the future.

These labels should not be collapsed into a single “memory” field. In
particular, simulated or predicted content must not be written back as though
it had been observed. This separation is a core safeguard against constructive
memory becoming fabrication.

## Memory as an operational self

FPEI may investigate whether persistent memory supports **behavioral
continuity**: consistency in an agent's behavior, stated values, and accessible
knowledge across time, restarts, and memory rebuilds. Treat this as an
operational research definition, not as evidence of phenomenal continuity or
consciousness.

The self-model should be treated as a structured, revisable collection of
episodes, goals, procedural knowledge, self-assessments, and their provenance.
Identity-relevant information may be distributed across episodic, procedural,
emotional, and embodied representations; a single persona prompt or one
autobiographical summary may not capture it. Keep these components separable
so their behavioral contributions can be tested.

There are competing interpretations to test rather than assume:

- Persistent autobiographical memory may give an agent access to relevant
  personal history and improve continuity across restarts.
- A memory store controlled by an operator can be edited or erased without the
  agent's awareness; therefore persistence in storage is not by itself
  continuity of the agent.
- Memory is also an attack surface. Poisoned or stale records, broken lineage,
  and information that reappears after deletion can all corrupt behavior.

Every memory used to justify an identity-related response or decision must
carry provenance and a status (observed, recalled, inferred, reconstructed,
simulated, or predicted). Memory writes, edits, consolidation, rebuilds, and
deletions must be auditable and reversible where the storage policy allows.
The runtime requirements in
[`MEMORY_RUNTIME_REQUIREMENTS.md`](./MEMORY_RUNTIME_REQUIREMENTS.md) define
the current draft constraints for active memory, indexing, consolidation, and
lazy rebuilds.

### Rebuild-fidelity experiment

Let `π_orig(· | p)` be the original agent's action or answer distribution for
probe `p`, and let `π_k(· | p)` be the distribution after the `k`th rebuild
cycle from the compact durable core. Define:

`D_k = E_p[d(π_orig(· | p), π_k(· | p))]`.

The probe set is fixed before testing. Choose and document a suitable distance
`d` for the output type before collecting results; do not select it after
seeing which system scores best. Measure `D_k` over rebuild cycles, alongside
knowledge accuracy, value/behavior consistency, provenance correctness, and
the memory and compute cost of rebuilding.

Use three controlled conditions:

1. **Memory only:** provide the retained memory and neutralize any
   identity-bearing persona prompt.
2. **Persona prompt only:** provide the fixed persona prompt but no episodic
   memory.
3. **Memory plus persona:** provide both.

Keep the model or policy version, tools, inference settings, and probes fixed
across conditions. Prevent the persona prompt from leaking episode-specific
answers into the persona-only condition. A no-memory/no-persona condition may
be added as a baseline, but does not replace these three comparisons.

Also run a controlled memory-edit intervention: change one specified memory,
pre-register the expected decision or response change, and compare with an
unchanged-memory control. Trace the changed decision to its evidence. This
tests whether memory causally influences a bounded behavior; it does not prove
that memory constitutes a subjective self.

Test deletion and integrity explicitly: after a memory is removed or marked
untrusted, check that it cannot return through an active cache, index,
consolidated summary, or lazy rebuild. Poisoning tests must verify that
untrusted content cannot silently acquire observed status or trusted lineage.

### Research leads to verify

The following are leads supplied for the project, not papers independently
reviewed in this document:

- Identity framed as behavioral/value/knowledge consistency across distributed
  memory: [arXiv:2604.09588](https://arxiv.org/pdf/2604.09588) and
  [arXiv:2512.18202](https://arxiv.org/pdf/2512.18202).
- Autobiographical memory as a capability gap in LLM architectures:
  [arXiv:2512.00418](https://arxiv.org/pdf/2512.00418).
- Lifelong autobiographical memory guiding frozen-model behavior:
  [MemoryForge, arXiv:2608.00007](https://arxiv.org/html/2608.00007).
- Candidate identity evaluations: “The Cognitive Continuity Test” and
  “SITBench”; titles only, not yet reviewed.
- Critique of operator-controlled external memory as a basis for agent
  continuity: [arXiv:2605.30169](https://arxiv.org/html/2605.30169).
- Memory poisoning, lineage, and deletion risks:
  [arXiv:2604.16548](https://arxiv.org/pdf/2604.16548).

## What progress looks like, in simple terms

The field has moved through several increasingly capable kinds of memory:

1. **Find a similar passage.** Store text and retrieve something that looks
   related. This is useful, but similarity alone does not establish that the
   retrieved detail is true, relevant, or from the right time.
2. **Remember structured episodes.** Store who did what, when, where, and what
   changed. Link people, events, places, and facts. This makes questions about
   relationships and time possible.
3. **Choose what to keep.** Give some events higher priority because they are
   surprising, repeated, useful, or important to a task. Simple scoring can be
   fooled by noisy or deliberately unusual input.
4. **Consolidate and forget.** Merge repeated details, form summaries, and
   discard less useful material. This saves space, but there is no universally
   reliable rule for what can safely be forgotten. A summary can erase the
   exception needed to answer a later question.
5. **Reason across memories.** Follow a link from one episode to another to
   answer a question neither episode answers alone. Short chains are much more
   manageable than long ones; every extra step creates another chance for a
   wrong link.
6. **Learn from outcomes.** Notice which memories helped, then improve future
   storage and retrieval. This is promising, but evaluations are often
   controlled and relatively short compared with a long-running memory.
7. **Imagine and check combinations.** Use stored episodes to propose a
   possible event or explanation that was never directly recorded. The hard
   part is distinguishing a useful new combination from a fluent but false one.
8. **Track uncertainty and origin.** Keep separate what was observed, recalled,
   inferred, or imagined; estimate confidence and check whether it matches
   actual accuracy. This is essential for trustworthy long chains.
9. **Predict and choose actions.** Use a model of how the environment changes
   to compare possible actions, then learn from what actually happens. Memory
   provides evidence; the world model predicts; the planner evaluates.
10. **Maintain a temporal self-model.** Track the system’s own history, state,
    goals, capabilities, and limitations across interruptions or updates.
    Whether such continuity implies a subjective self is a separate,
    unresolved question.
11. **Explore over time.** Let the system propose questions or connections
    worth testing. This is a research frontier, not a solved recipe for
    open-ended self-development.

The immediate opening for FPEI is to make multi-episode inference reliable,
traceable, and measurable. Future work can connect that foundation to
constructive simulation, prediction, planning, and persistent self-modelling.

## Where the broader research landscape meets FPEI

These are broad areas of work, not a paper-by-paper literature review. The
useful research opportunity is in making their pieces cooperate under one
evaluation:

| Area | What it contributes | What remains difficult for FPEI |
| --- | --- | --- |
| Constructive episodic memory | Selective event encoding, retrieval, replay, and recombination | Preserve source and context while combining fragments without inventing history |
| Autobiographical and temporal memory | Organizing events into a persistent history over time | Maintain functional continuity and distinguish a useful self-model from a claim about subjective selfhood |
| World models and model-based planning | Predict state changes and compare action sequences | Ground imagined futures in episodes, quantify prediction error, and correct the model from outcomes |
| Agent memory lifecycle | Writing, selecting, organizing, compressing, retrieving, updating, and forgetting information | Evaluate the whole lifecycle over long horizons and fixed resource budgets, not retrieval alone |
| Adaptive agents | Use outcomes to revise strategies and internal estimates | Adapt without destructive forgetting, unsupported self-beliefs, or changes that cannot be audited |

The broad pieces are not all equally immature: event retrieval, planning, and
model-based prediction each have established methods. The harder open problem
for this project is their integration into a persistent system where every
reconstruction, simulation, decision, and update remains traceable and can be
tested against evidence.

## What counts as a new discovery?

Call a result a **candidate discovery** only when all of these are true:

- It combines information from at least two distinct episodes.
- The final relation or answer was not already stored verbatim as a ready-made
  fact.
- The system records the source episodes and the links it followed.
- A checker that is separate from the generation step can test the result.
- Its accuracy is compared with simple baselines, including chance and direct
  concatenation of retrieved text.

This definition makes “unexpected behavior” something testable. It does not
assume that unexpected output is meaningful, conscious, or correct.

## A simple memory model

Treat an episode as a record of an event, not just as a block of text. A useful
starting record can contain:

- episode ID and time;
- entities involved;
- event and relationship facts;
- source or observation context;
- links to related episodes;
- confidence and provenance for each stored fact.

Each fact should be distinguishable as one of:

- **Observed:** directly present in the input episode.
- **Recalled:** retrieved from an earlier stored episode.
- **Inferred:** derived by following one or more relations.
- **Reconstructed:** a best-effort account of an incomplete past event.
- **Simulated:** a hypothetical event assembled for reasoning or planning.
- **Predicted:** an estimate of what may happen in the future.

Keep the original episode available when possible. Summaries and shortcuts help
search, but should point back to the detail they summarize. This lets the
system move quickly at first and inspect the evidence when a conclusion matters.

## Connecting memory to simulation and decisions

For a longer-term agent, represent its working state as

`S_t = (Mᵉ_t, Mˢ_t, Mᵖ_t, W_t, I_t, G_t)`,

where `Mᵉ` is episodic memory, `Mˢ` semantic memory, `Mᵖ` procedural memory,
`W` the world model, `I` the self-model, and `G` the current goals. This is a
design sketch: each component needs an operational definition before it can
be evaluated.

A world model predicts how a state may change after an action:

`(s_t, a_t) → ŝ_(t+1)`.

The hat marks a prediction, not an observed future. A planner can compare
candidate action sequences, or trajectories,

`τ⁽ᵏ⁾ = (s_t, a_t⁽ᵏ⁾, ŝ_(t+1)⁽ᵏ⁾, …, ŝ_(t+H)⁽ᵏ⁾)`,

over a limited horizon `H`. One simple objective is

`J(τ) = α C_goal + β C_risk + γ C_resource + δ C_consistency`,

where the terms measure goal mismatch, risk, resource use, and conflict with
known evidence or constraints. The weights express project choices and must be
declared before evaluation; they are not universal constants.

The selected action can be written as

`a*_t = argmin_(a_t) E[J(τ) | S_t, a_t]`.

In everyday terms: retrieve relevant episodes, imagine what might follow from
each action, score the possible outcomes, choose an action, then compare the
prediction with what happened. That comparison supplies feedback for memory
and model updates. Keep the four stages separate in logs: remembered
evidence, predicted outcome, chosen action, and observed consequence.

This connection between memory, simulation, and planning is a later research
stage, not a capability implied by storing linked episodes. Begin with the
controlled memory experiments below; add a world model only when its
predictions can be checked against known outcomes.

## Equations that make the ideas concrete

These are working tools for FPEI, not claims that one particular memory system
uses every equation. Each should connect to a small program and a visible
result.

### 1. Reliability falls along a chain

If each link is correct with probability `r`, and link errors are independent,
then a chain of `L` links is correct with probability

`P(chain correct) = r^L`.

For example, if each link is 0.9 reliable, seven links give
`0.9^7 ≈ 0.48`. The practical lesson is not “never use long chains.” It is:
measure reliability by chain length, and add verification or stronger evidence
as chains grow.

The independence assumption is often false. If several links came from the
same mistaken source, their errors can be correlated and the real chain may be
less reliable than this estimate.

### 2. Independent support can improve confidence

If several genuinely independent paths support the same claim, and path `i`
has probability `p_i` of providing valid support, the chance that at least one
path supports it is

`P(at least one support) = 1 - ∏ᵢ(1 - p_i)`.

This is not a license to count duplicate evidence several times. FPEI must
identify shared source episodes and avoid treating copies or dependent paths as
independent confirmation.

### 3. Random walk with restart: explore links but stay anchored

Let `W` describe transitions between linked memories, and let `a₀` give the
initial relevance of memories to a question. A personalized random walk with
restart has the steady-state score

`a* = (1 - α)(I - αW)⁻¹a₀`.

In plain terms: follow relevant links, but regularly return to the memories
that matched the original question. `α` controls how much the walk follows
links. The same equation can be computed iteratively, without explicitly
inverting a matrix.

This can help rank candidate memories; it does not prove that a path is
semantically valid. The walk can still drift into a dense cluster or a loop.

### 4. Bayesian updating: revise a belief when evidence arrives

Bayes’ rule is

`P(H | E) = P(E | H) P(H) / P(E)`,

where `H` is a hypothesis and `E` is evidence. The prior `P(H)` represents
belief before seeing the new evidence; the likelihood `P(E | H)` says how
expected the evidence would be if the hypothesis were true.

For a one-dimensional Kalman update, a prior estimate `x` with uncertainty
`P`, and a measurement `z` with noise `R`, the update is

`K = P / (P + R)`

`x_new = x + K(z - x)`

`P_new = (1 - K)P`.

The difference `z - x` is the innovation: how surprising the measurement was
under the current estimate. A normalized innovation statistic can be checked
against a chi-square distribution when the model assumptions hold. This gives
FPEI a way to ask whether an incoming detail is genuinely unexpected rather
than merely different in wording.

### 5. Information theory: measure compression and lost detail

For outcomes with probabilities `pᵢ`, entropy is

`H(X) = -Σᵢ pᵢ log₂(pᵢ)`.

It measures uncertainty in bits. KL divergence,

`D_KL(P || Q) = Σᵢ pᵢ log(P(i) / Q(i))`,

measures how one probability model differs from another. It is not symmetric
and should not be casually described as a distance.

Rate–distortion thinking asks how much a memory can be compressed while keeping
the errors that matter acceptably small. For FPEI, measure actual storage
(bytes or tokens) against answer quality and reconstruction error. Compare a
short “gist” with the original episode, especially on questions about
exceptions, order, and source.

### 6. A simple memory-value score to test

FPEI can begin with a transparent score rather than a learned black box:

`value = w₁·recency + w₂·surprise + w₃·future usefulness + w₄·distinctiveness`.

The weights are experiment settings, not established constants. Compare this
score with recency-only, random selection, and keeping everything under the
same storage budget. Report which old questions become unanswerable after
forgetting.

## The main bottlenecks

### Error compounds

A chain can start from one weak retrieval and then build a confident story on
top of it. Track confidence at each hop, preserve the evidence, and check
important conclusions against the original episodes.

### Loops and drift

A graph can keep revisiting the same memories or wander away from the question.
Track visited nodes, limit repeated transitions, use a hop or compute budget,
and keep restart paths to the original query.

### Summaries lose exceptions

A summary may preserve the common pattern and erase a rare but decisive
exception. Keep pointers to underlying episodes and test summaries on questions
that require exact details.

### Evidence can look more independent than it is

Several paths may all rely on the same initial episode. Record source ancestry
and measure evidence diversity, not just the number of paths.

### Plausible imagination is not verified knowledge

Generated possibilities should remain explicitly marked as imagined until a
separate check validates them. Fluency, confidence, and repetition are not
evidence.

### Evaluation can leak the answer

If training, memory construction, and test questions share templates or
near-duplicate episodes, measured performance can look better than real
generalization. Keep held-out scenarios and inspect overlap before interpreting
results.

### Search cost grows with the store

A flat scan becomes expensive as memories accumulate. Hierarchies, indexes,
and shortcut links may reduce search work, but a logarithmic path length is
only expected under suitable graph structure; it is not guaranteed just by
adding summary nodes. Measure cost and accuracy together.

## Experimental pathway

Use only an external corpus explicitly selected and filtered by the project
owner. The synthetic dataset currently stored in `data/` is out of scope.
Before any experiment, document the selected corpus, license, filtering,
visible-input schema, evaluation-only fields, and leakage-resistant splits.
For each milestone, write down the hypothesis, baseline, metric, and failure
condition before running anything. Make one change at a time.

### Stage 0 — Establish a trustworthy baseline

**Build:** Implement an adapter for the approved corpus and a direct-lookup
baseline. Keep its scoring labels and evidence annotations outside the runtime
input.

**Measure:** Exact answer accuracy, retrieval recall, latency, and storage.
Separate results by task and by the corpus's declared evaluation groups.

**Pass when:** The loader and evaluator reproduce answers on a hand-checked
sample from the approved filtered corpus, and the baseline runs repeatably
without exposing evaluation-only fields to the runtime.

### Stage 1 — Build explicit episodic links

**Build:** Represent entities, events, time, and relationships as inspectable
records and links. Store the source episode for every fact.

**Measure:** Correct relation retrieval, temporal order, and source attribution.

**Pass when:** Every returned fact can be traced to its source, and structured
retrieval beats a text-only baseline on questions that require relationships or
time.

### Stage 2 — Measure multi-hop reasoning

**Build:** Answer questions by following chains of length 1, 2, 3, and onward.
Keep a trace of every hop.

**Measure:** Accuracy, abstention rate, and latency at each chain length.
Compare observed accuracy with `r^L`, direct retrieval, and chance.

**Pass when:** Accuracy and failure modes are reported by hop count, and the
system can abstain when evidence is insufficient rather than invent a link.

### Stage 3 — Add verification and provenance

**Build:** Check each edge against the episode it cites. For longer chains,
check the conclusion using an independent route or a rule-based verifier.

**Measure:** Accuracy before and after checking, false acceptance rate, and
provenance completeness.

**Initial target:** 100% of returned multi-hop claims have a complete source
trace. Set an explicit maximum false-acceptance rate before running the
experiment.

### Stage 4 — Add hierarchy and summaries

**Build:** Create summaries for groups of related episodes, with links back to
the originals. Try shortcuts between related clusters.

**Measure:** Query cost, bytes stored, accuracy, and the ability to recover
rare details.

**Pass when:** Under a fixed budget, search becomes cheaper without a
pre-registered unacceptable drop in accuracy or detail recovery.

### Stage 5 — Try memory selection and forgetting

**Build:** Compare the transparent value score with recency-only and random
selection under the same memory limit.

**Measure:** Future question accuracy, old-question retention, storage, and
which kinds of facts get forgotten.

**Pass when:** The proposed policy beats both simple baselines on held-out
questions without hiding a serious loss on a particular question type.

### Stage 6 — Generate new combinations, then test them

**Build:** Ask the system to propose a relation or scenario that combines
multiple episodes. Keep proposals separate from verified facts.

**Measure:** Validity against ground truth or world rules, novelty, provenance,
and the rate of unsupported claims. Compare against chance, direct
concatenation, and retrieval without combination.

**Pass when:** The result is both more useful than the baselines and verifiable;
a novel but false result is not a success.

### Stage 7 — Calibrate uncertainty

**Build:** Ask for confidence on recalled and inferred answers, and allow
abstention.

**Measure:** Accuracy by confidence band, calibration error, and the quality of
answers retained after abstention.

**Initial target:** A calibration error such as expected calibration error
(ECE) at or below 0.05 can be a provisional goal. Define the binning method
before comparing runs; do not treat this threshold as universal.

### Stage 8 — Bounded self-directed exploration

**Build:** Let the system propose the next question to investigate, but keep
the approved corpus, memory-write rules, and compute budget fixed. Log every
proposal and its evidence.

**Measure:** Number of independently verified discoveries per compute budget,
duplicate rate, unsupported-claim rate, and whether discoveries transfer to
held-out episodes.

**Boundary:** Do not let the system silently rewrite its own evaluation rules
or promote imagined content into observed memory. Keep review, logging, and
rollback.

### Longer-term stages — only after the memory foundations work

#### Stage 9 — Ground simulations in a world model

**Build:** In a separately approved controlled environment with explicit
transition rules, predict the result of an action, then compare the prediction
with the observed result. An episodic corpus that lacks action/outcome
transitions is not an interactive simulator.

**Measure:** One-step and multi-step prediction error, confidence calibration,
planning success, latency, and resource use. Compare planning with a simple
reactive policy and with retrieval alone.

**Pass when:** Simulated trajectories improve a pre-defined task metric over
the baselines and prediction errors are reported by horizon. A plausible
simulation that is not checked against the environment is not evidence of
predictive ability.

#### Stage 10 — Test persistent self-modelling

**Build:** Maintain an inspectable record of the system’s own task history,
current state, goals, capabilities, and limitations. Test restoring this
operational state after a restart and updating it after measured successes or
failures. Rebuild fast state lazily from the compact core, discarding the
previous active state before each cycle.

**Measure:** `D_k` across rebuild cycles on a fixed probe set, accuracy of
capability claims against actual task results, continuity of recorded state,
update quality after feedback, and retention of relevant history. Compare the
memory-only, persona-prompt-only, and combined conditions. Include a
pre-registered edit to one memory and verify its predicted behavioral effect.

**Boundary:** Keep the self-model an auditable operational record. Do not
interpret continuity or self-description as proof of subjective experience,
and require reviewable changes with rollback. Check poisoning, lineage, and
post-deletion persistence; a deleted item must not reappear through a cache,
index, summary, or rebuild.

## A practical weekly rhythm

To keep the mathematics connected to visible progress:

1. Pick one small idea, such as uncertainty, information loss, or path
   reliability.
2. Explain it in your own words with a tiny made-up example.
3. Write the equation and calculate one example by hand.
4. Implement the smallest script that checks it.
5. After an external corpus is approved and filtered, run it on a small
   permitted slice and make one plot.
6. Write what surprised you, what failed, and what you will change next.

The useful outcome is not memorizing equations. It is being able to predict
what a plot should look like, run the check, and explain why the result did or
did not match.

## First experiment to begin with

After an external corpus and a fixed agent/policy are selected, begin with a
bounded-memory rebuild-fidelity test. A corpus by itself is not enough: the
experiment also needs a fixed probe set that tests the agent's behavior,
knowledge, and stated values, plus answer/evidence labels kept separate for
scoring.

1. Establish the original agent's responses or output distributions on the
   fixed probes.
2. Encode only the approved memory input into the declared compact core.
   Record its version and provenance; do not use the excluded synthetic
   dataset.
3. Discard the active state and rebuild it lazily from the compact core for
   each cycle `k`.
4. Measure `D_k` and probe accuracy after each cycle; also report rebuild time
   and memory costs without tuning on the final test set.
5. Compare memory-only, persona-prompt-only, and combined conditions while
   keeping the agent, tools, settings, and probes fixed.
6. Edit one preselected memory, predict the behavioral change in advance, and
   compare against an unchanged-memory control.
7. Verify deletion and poisoning safeguards: provenance remains intact,
   untrusted content cannot silently become observed, and deleted content does
   not reappear through derived state.

After this passes its pre-registered checks, measure multi-hop accuracy by
chain length on an approved task with explicit evidence paths. The aim is not
“make the chain infinite,” but to extend reliable reach while preserving
behavioral fidelity, evidence traceability, and control over memory changes.

## Research discipline

- Treat every numeric threshold in this file as a proposed project gate unless
  it is directly implied by a mathematical assumption.
- Keep baselines simple and give them the same data and resource budget.
- Use held-out episodes and avoid tuning on the final test partition.
- Report uncertainty in results; for comparisons, use paired evaluation and
  bootstrap intervals where appropriate.
- If many variants are tried, account for multiple comparisons instead of
  reporting only the best run.
- Preserve raw results, experiment settings, and code version so a result can
  be reproduced.
- Evaluate prediction, planning, and self-model adaptation separately before
  evaluating them as a combined system.
- Define identity claims as observable behavioral continuity; do not equate
  memory persistence or rebuild fidelity with subjective experience.
- Keep memory-only and persona-prompt-only conditions isolated so the source
  of behavioral continuity can be identified.
- Test lineage, poisoning resistance, and deletion persistence whenever
  memory can be edited, consolidated, cached, or rebuilt.
- Describe what the system demonstrably does; do not use “emergence” as a
  substitute for a measurable result.

## What would make FPEI distinct?

The project’s strongest potential contribution is not simply a larger memory
or a longer chain. It is a carefully tested combination of:

- episodic facts that retain their source and time;
- multi-hop inference whose accuracy is measured against chain length;
- explicit separation of observed, recalled, inferred, and imagined content;
- verification that limits error compounding;
- memory compression and forgetting measured against future answer quality;
- controlled tests for genuinely new, valid combinations;
- a later, separately evaluated connection from episodic evidence to
  simulation, action, feedback, and operational self-model updates;
- behavioral reconstruction fidelity measured over repeated rebuild cycles,
  with memory/persona ablations and controlled memory-edit tests;
- auditable memory lineage, poisoning resistance, and verified deletion
  through caches, indexes, summaries, and lazy rebuilds.

The first claim should stay narrow: show exactly which method improves which
metric, on which held-out episodes, at what cost. If that works, FPEI can
advance one threshold at a time.
