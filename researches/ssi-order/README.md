# Problem Statement — SSI Fill-Reducing Ordering (self-sustaining engine input)

  This document is the **complete, self-contained input** for an autonomous
  optimization/research engine. It defines the task, the exact inputs and outputs,
  how to download everything, how to evaluate a candidate, the hard constraints, how
  to run the engine, and how to submit. An engine should be able to read only this
  file and operate end-to-end.

  ---

  ## 0. Links

  | What | Link |
  |---|---|
  | Challenge repo (source of truth for the harness, corpus, rules) | https://github.com/Lulu-Zhou-EigenLabs/ssi-ordering-challenge |
  | Benchmark source pin (current graded commit) | https://github.com/Lulu-Zhou-EigenLabs/ssi-ordering-challenge/tree/5edec5c |
  | Yukon benchmark API (submit / leaderboard backend) | https://yukon-api-dev.fly.dev |
  | Benchmark id (for `yukon submit`/`submissions`) | `e646b167-e559-496d-bfb6-3df6c8284e9c` |
  | `feral` numerical library (ordering backends live here) | https://github.com/jkitchin/feral |
  | GEPA — Claude CLI as proposer (engine pattern used) | https://gepa-ai.github.io/gepa/guides/claude-cli-as-proposer/ |
  | Rust toolchain (setup dependency) | https://rustup.rs |

  Local clones (working copies the engine actually reads/writes):
  - Challenge repo: `/Users/bxue/Documents/llm/ssi-ordering-challenge-2`
  - Engine repo: `/Users/bxue/Documents/llm/evo-research`

  ---

  ## 0b. Download & setup (get all inputs from scratch)

  Prerequisites: `git`, the Rust toolchain (https://rustup.rs), Python 3.12+, and the
  `yukon` CLI (for cloning/submitting). The Claude CLI (`claude`) is the proposer.

  **Option A — via the Yukon CLI (recommended; pins the graded commit):**
  ```bash
  yukon login                                   # authenticate
  yukon clone e646b167-e559-496d-bfb6-3df6c8284e9c   # downloads the challenge repo + corpus
  cd ssi-ordering-challenge*                    # enter the clone
  bash scripts/prepare-build.sh                 # vendor deps + generate Cargo.toml (needs network once)
  cargo build --release                         # build the harness
  ```

  **Option B — via git:**
  ```bash
  git clone https://github.com/Lulu-Zhou-EigenLabs/ssi-ordering-challenge
  cd ssi-ordering-challenge
  git checkout 5edec5c                          # the current benchmark source pin
  bash scripts/prepare-build.sh                 # vendor deps + generate Cargo.toml
  cargo build --release
  ```

  **Python environment (for the engine loops):**
  ```bash
  python3 -m venv .gepa-venv
  ./.gepa-venv/bin/pip install gepa            # + any libs the engine imports
  ```

  After setup you will have:
  - `src/ordering/mod.rs` — the artifact to optimize,
  - `corpus/dev/patterns.jsonl` — the 300-matrix dev corpus (~100 MB),
  - `src/ordering/deps.toml` — the frozen backend list,
  - `README.md`, `RULES.md` — full rules,
  - a working `cargo run --release -- --note eval` that writes `score.json`.

  ---

  ## 1. Task

  Produce a Rust function that computes a **fill-reducing elimination ordering** for
  sparse symmetric matrices, minimizing the cost of a subsequent Cholesky
  factorization. Lower score is better.

  **The single artifact to optimize** is the full contents of:
  ```
  <challenge-repo>/src/ordering/mod.rs
  ```
  It must define, exactly:
  ```rust
  pub fn order(pattern: &crate::Pattern) -> Vec<usize>
  ```
  returning a permutation (bijection of `0..n`), **deterministically** (the grader
  runs it twice and requires byte-identical output).

  ---

  ## 2. Inputs (where to find them)

  | Input | Path (relative to challenge repo) | Format |
  |---|---|---|
  | Optimizable source | `src/ordering/mod.rs` | Rust; edit `order()` only |
  | Dev corpus (300 matrices) | `corpus/dev/patterns.jsonl` | JSONL, one matrix/line: `{"n":int,"indptr":[…],"indices":[…],"hash":str,"source":str}` (CSC sparsity pattern) |
  | Allowed backend crates | `src/ordering/deps.toml` | `feral-amd, feral-amf, feral-metis, feral-scotch, feral-kahip, feral-ordering-core, feral` — FROZEN, no additions |
  | Rules / constraints | `RULES.md`, `README.md` | prose |
  | Python venv (has gepa, deps) | `.gepa-venv` | virtualenv |
  `Pattern` = `ssi_scoring::Pattern { n: usize, col_ptr: Vec<usize>, row_idx: Vec<usize> }`,
  re-exported as `crate::Pattern`. Load the corpus in Rust via
  `ssi_scoring::load_corpus_jsonl(path) -> Vec<(String, Pattern)>`.

  ---

  ## 3. Output (what the engine produces)

  1. **Primary:** a modified `src/ordering/mod.rs` whose `order()` lowers the score.
  2. **Score artifact:** running the harness writes `<challenge-repo>/score.json`:
     ```json
     {"score": float, "metrics": {"geomean_flop_ratio":…, "geomean_fill_ratio":…,
       "buckets": {"lt_1k":{"count","geomean_flop_ratio",…}, "1k_10k":{…}, "gt_10k":{…}}, "weights":{…}}}
     ```

  ---

  ## 4. Evaluation (how to score a candidate — this IS the objective)

  Write the candidate to `src/ordering/mod.rs`, then from the challenge repo root:
  ```bash
  cargo build --release --offline --locked
  cargo run   --release --offline --locked -- --note eval      # writes score.json
  ```
  - **Objective** = `score.json["score"]` = weighted mean over size buckets of the
    per-matrix geomean of `flops(your_order) / flops(AMD_order)`.
    Buckets by `n`: **lt_1k (<1000), 1k_10k (<10000), gt_10k (≥10000)**, weights
    **0.30 / 0.30 / 0.40**. AMD baseline = 1.0. **Lower is better.**
  - flops of an ordering = `Σ_j c_j²` where `c_j` is the column count of the
    Cholesky factor (fill). Exact scorer (reuse in probes):
    `permute_pattern` + `EliminationTree::from_pattern` + `column_counts_gnp`
    from crate `feral` (`feral::ordering::…`, `feral::symbolic::column_counts_gnp`).


  **Option B — via git:**
  ```bash
  git clone https://github.com/Lulu-Zhou-EigenLabs/ssi-ordering-challenge
  cd ssi-ordering-challenge
  git checkout 5edec5c                          # the current benchmark source pin
  bash scripts/prepare-build.sh                 # vendor deps + generate Cargo.toml
  cargo build --release
  ```

  **Python environment (for the engine loops):**
  ```bash
  python3 -m venv .gepa-venv
  ./.gepa-venv/bin/pip install gepa            # + any libs the engine imports
  ```

  After setup you will have:
  - `src/ordering/mod.rs` — the artifact to optimize,
  - `corpus/dev/patterns.jsonl` — the 300-matrix dev corpus (~100 MB),
  - `src/ordering/deps.toml` — the frozen backend list,
  - `README.md`, `RULES.md` — full rules,
  - a working `cargo run --release -- --note eval` that writes `score.json`.

  ---

  ## 1. Task

  Produce a Rust function that computes a **fill-reducing elimination ordering** for
  sparse symmetric matrices, minimizing the cost of a subsequent Cholesky
  factorization. Lower score is better.

  **The single artifact to optimize** is the full contents of:
  ```
  <challenge-repo>/src/ordering/mod.rs
  ```
  It must define, exactly:
  ```rust
  pub fn order(pattern: &crate::Pattern) -> Vec<usize>
  ```
  returning a permutation (bijection of `0..n`), **deterministically** (the grader
  runs it twice and requires byte-identical output).

  ---

  ## 2. Inputs (where to find them)

  | Input | Path (relative to challenge repo) | Format |
  |---|---|---|
  | Optimizable source | `src/ordering/mod.rs` | Rust; edit `order()` only |
  | Dev corpus (300 matrices) | `corpus/dev/patterns.jsonl` | JSONL, one matrix/line: `{"n":int,"indptr":[…],"indices":[…],"hash":str,"source":str}` (CSC sparsity pattern) |
  | Allowed backend crates | `src/ordering/deps.toml` | `feral-amd, feral-amf, feral-metis, feral-scotch, feral-kahip, feral-ordering-core, feral` — FROZEN, no additions |
  | Rules / constraints | `RULES.md`, `README.md` | prose |
  | Python venv (has gepa, deps) | `.gepa-venv` | virtualenv |

  `Pattern` = `ssi_scoring::Pattern { n: usize, col_ptr: Vec<usize>, row_idx: Vec<usize> }`,
  re-exported as `crate::Pattern`. Load the corpus in Rust via
  `ssi_scoring::load_corpus_jsonl(path) -> Vec<(String, Pattern)>`.

  ---

  ## 3. Output (what the engine produces)

  1. **Primary:** a modified `src/ordering/mod.rs` whose `order()` lowers the score.
  2. **Score artifact:** running the harness writes `<challenge-repo>/score.json`:
     ```json
     {"score": float, "metrics": {"geomean_flop_ratio":…, "geomean_fill_ratio":…,
       "buckets": {"lt_1k":{"count","geomean_flop_ratio",…}, "1k_10k":{…}, "gt_10k":{…}}, "weights":{…}}}
     ```

  ---

  ## 4. Evaluation (how to score a candidate — this IS the objective)

  Write the candidate to `src/ordering/mod.rs`, then from the challenge repo root:
  ```bash
  cargo build --release --offline --locked
  cargo run   --release --offline --locked -- --note eval      # writes score.json
  ```
  - **Objective** = `score.json["score"]` = weighted mean over size buckets of the
    per-matrix geomean of `flops(your_order) / flops(AMD_order)`.
    Buckets by `n`: **lt_1k (<1000), 1k_10k (<10000), gt_10k (≥10000)**, weights
    **0.30 / 0.30 / 0.40**. AMD baseline = 1.0. **Lower is better.**
  - flops of an ordering = `Σ_j c_j²` where `c_j` is the column count of the
    Cholesky factor (fill). Exact scorer (reuse in probes):
    `permute_pattern` + `EliminationTree::from_pattern` + `column_counts_gnp`
    from crate `feral` (`feral::ordering::…`, `feral::symbolic::column_counts_gnp`).

  A candidate's evaluation is a **pure function of the artifact** (deterministic).

  ---

  ## 5. Hard constraints (a violation FAILS the whole submission)

  1. **Time cap: 2 s per matrix**, ENFORCED — `order()` runs in a child process
     SIGKILLed at 2 s (`main.rs: TIME_CAP_PER_MATRIX`). The grader is assumed
     **~3–5× slower than local**, so keep worst-case LOCAL `order()` time
     **≤ ~0.35 s** (≈1.75 s at 5×). Candidates run SEQUENTIALLY per matrix, so the
     SUM of all candidate orderings' times must fit the cap.
  2. **Determinism:** the candidate SET must be a pure function of `(n, nnz)` — never
     wall-clock — so two runs are byte-identical.
  3. **Purity gate:** no new crates, no FFI / `build.rs` / `#[no_mangle]` / `asm!` /
     `include!` outside the dir; only the frozen backends + pure Rust. Enforced.
  4. **Validity:** `order()` must return a bijection of `0..n`; `catch_unwind` around
     risky candidates; always fall back to AMD (`feral_amd::amd_order`).
  5. **Monotonic best-of is safe:** the working design scores several candidate
     orderings and returns the min-flops valid one. Adding a timing-safe candidate
     can only lower or tie the score — never regress.

  ---

  ## 6. How to run the engine

  From the engine repo (`evo-research`), with `SSI_REPO` pointing at the challenge repo:
  ```bash
  # (a) evolutionary framework (QD cells + age-layering + reflect/recombine/synthesize):
  SSI_REPO=<challenge-repo> EVO_MAX_PROPOSALS=20 \
    <challenge-repo>/.gepa-venv/bin/python examples/ssi_ordering/run.py

  # (b) hypothesis idea-loop (auto-probes hypotheses against the corpus):
  SSI_REPO=<challenge-repo> <venv>/bin/python ideas/run_idea_loop.py 3

  # (c) surprise-driven live research loop (compiles+runs novel variants):
  SSI_REPO=<challenge-repo> <venv>/bin/python research_loop/run_live.py 20
  ```
  Proposer = `claude -p` (local Claude subscription, no API key). The evaluator
  (`examples/ssi_ordering/evaluator.py`) writes the candidate, builds, runs the
  harness, parses `score.json`, and returns per-bucket rewards + timing. Each run
  restores the original `mod.rs` on exit and writes the best candidate to
  `examples/ssi_ordering/best_mod.rs`.

  ---

  ## 7. Submission

  ```bash
  cd <challenge-repo>
  # ensure src/ordering/mod.rs is the verified candidate, then:
  yukon submit --model "<model name>" --note "<public markdown note>"
  yukon submissions        # poll: status validating -> promoted/rejected + graded score
  ```
  - Benchmark id: `e646b167-e559-496d-bfb6-3df6c8284e9c`.
  - Requires a running trace-gate session (`yukon trace status`).
  - **Grader corpus is LARGER than dev** (e.g. 243 vs 147 in lt_1k), so graded score
    reads ~0.01 higher than local, and **local gains < ~0.003 do NOT transfer** (a
    submission that only improves locally is rejected at 0.00% diff).

  ---

  ## 8. Current state (baseline to beat)

  - **Best promoted graded score: 0.894471** (submission `6af8f00`).
  - Verified findings the engine may exploit or must respect (see `FORMULATIONS.md`):
    - AMF (min-fill) is optimal / near-optimal on ~90% of the corpus (proven by exact
      DP for n≤18 and by global search); flops are **peak-dominated** (top 10% of
      columns = 60–85% of flops).
    - The one robust place greedy is suboptimal is **clique-partition structure**
      (~6–18%), but it is **fundamentally non-greedy** (no per-step rule captures it;
      global search needed, infeasible under the 2 s cap at scale).
    - AMD dense_alpha parameter space is exhausted; `dense_alpha=-1` (dense-detection
      off) is already used and moved gt_10k.

  ---

  ## 9. Success criteria

  - **Primary:** lower `score.json["score"]` by a margin that survives the grader
    (**local improvement > ~0.003**), timing-safe, deterministic, purity-clean —
    then a promoted submission with graded score < 0.894471.
  - **Research (equally valid):** a characterized, reproducible finding about WHERE
    the current best fails and WHY, plus a mechanism — logged with evidence (the
    form the project has been delivering; see `FORMULATIONS.md`).
  - **Stop condition:** a promoted improvement, OR a mechanism-backed argument (with
    measurements) that no further timing-safe gain is reachable.
