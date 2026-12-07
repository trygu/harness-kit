# harness-kit

**harness-kit is a framework for standardizing how coding agents work across
projects.** It provides a common structure for context, guidance, verification
and human governance. You populate that structure with the knowledge, working
steps and completion criteria needed for the project you are solving.

The approach grew out of project harnesses built for both migrating roughly
20-year-old code and creating brand-new Apple iOS apps. These projects need
different domain knowledge, tools and evidence, while sharing the same working
model: read the guides, work within declared boundaries, run the agreed proof,
correct and rerun or escalate, and present evidence for human review.

The kit packages that working model as an adaptable **outer harness**: a small
core, rules, generic checkers, and a convention that done means *proven*, not
*looks done*. Each project's content defines its concrete development loops
and definition of done. That project harness persists across sessions and
changes of agent runtime or model. Both are replaceable; neither is
harness-kit itself.

It is built for serious work with LLMs, especially small ones: a minimal,
enforced context is what keeps a small model sharp instead of hedging.

*(This kit does not run an agent and is not a runtime — it disciplines the
runtime you already use. The framing follows current "harness engineering"
usage: guides steer feed-forward, sensors correct feed-back.)*

This README explains how to use it. `HARNESS.md` is the reference manual —
the verification contract, checker table and configuration reference. Start with
`AGENTS.md`, the always-loaded core, then come back here.

## Adapt the framework to your project

The starting point can be an existing product or an idea you have not built
yet. The framework standardizes how the work is organized and verified; each
project supplies its architecture, domain rules, concrete workflow and
definition of done. Populate those from what you intend to build and the
evidence the project needs:

| Area | The kit supplies | You populate for your project |
| --- | --- | --- |
| Product | A project-facts template and a separate-product convention | What you are building, who it serves, its stack, repo and constraints |
| Guides | A small core, reusable rules and pointers to detail | Domain knowledge, specifications, architecture decisions and canonical sources |
| Working process | A proof-first correction and escalation convention | The work sequence, tools, responsibilities and any roles or runtime permissions needed |
| Definition of done | A rule requiring explicit, repeatable proof | Product acceptance criteria and the build, test and validation commands that establish them |
| Sensors | Generic harness checkers and their tests | The product's own suite, relevant quality gates and checks earned through real corrections |

Put the project map and proof commands in `AGENTS.md` section 5, using
`templates/project-facts.md`. Keep detailed knowledge in the documents that
own it and point to them; populating the harness does not mean loading the
whole library into the core. Declare product paths and checker scope in
`harness.json`.

**An unpopulated kit has no product-specific development loop or definition
of done.** The kit's own checks cover harness hygiene within their configured
scope. Once populated, the agent uses your guides to do the work, runs your
declared proof, corrects and reruns on failure, and reports passing evidence
for review. That is the project's feedback loop; the runtime executes it.

For a legacy migration, this content can include existing behavior,
compatibility requirements, a migration plan and regression comparisons.
For a new iOS app, it can include the product experience, platform and design
decisions, build and test commands, UI validation and release criteria. The
framework standardizes the working discipline; the content makes that
discipline useful for the particular project.

The running example below, **planner**, keeps adoption concrete: what the CLI
must do, where its behavior is specified, and its `pytest` proof. It is one
application of the framework, not a workflow every product must copy.

## How a populated harness works

![Architecture: human governance directs an outer harness of guides and sensors around a replaceable agent runtime and model. Failed proof returns to the agent; passing evidence goes to human review. Product code and tests remain across a separate boundary.](docs/harness-architecture.svg)

The diagram shows a populated harness in the recommended superproject shape
("Products" below). The kit provides starting guides and generic harness
sensors; you add the project's content and proof. Runtime, model and product
are supplied separately. The runtime drives the loop: red means fix and
rerun, or escalate when blocked; green proves only the declared checks passed.
It does not approve a release. `check-all.py` checks harness policy, including the product
artifact boundary; it does not run the product's tests. Product proof belongs
in `AGENTS.md` section 5 and runs separately inside the product repo.

The human owns intent, architecture, acceptance criteria and one-way-door
decisions (`rules/one-way-doors.md`). Corrections can improve a guide or earn
a new sensor through the test-first pattern in `HARNESS.md`. The harness is
durable, not frozen; it keeps sources of truth and git history rather than
an automatic memory service.

## Who this is for

Anyone doing serious work with LLMs — especially smaller ones — and who is not
one-shotting Candy Crush clones in Claude Code.

You keep agents in real repos across sessions, you make multi-file changes you
have to maintain, and you ship the products they touch. You want to *trust* the
agent between checkpoints, so the harness carries the discipline — guides that
steer it before it acts, sensors that make drift loud before it reaches you —
and you review its evidence and decisions against explicit criteria.

It is **not** for throwaway prototypes, single-prompt toys, or anyone who enjoys
reviewing every line by hand anyway. Disposable change needs no harness; this
earns its keep when the work repeats, the repo is real, and the model is small
enough that context discipline is the difference between a reliable agent and a
drifting one.

## The problem it solves

Coding agents fail in two opposite ways. Drown them in context and they
lose the thread: a 40-file briefing produces hedged, generic work. Give
them no guardrails and discipline decays: the rule you wrote last week is
invisible next week, the doc nobody references is a lie, "done" means
"looks done".

This harness attacks both with the same mechanism: a small always-loaded
core that points instead of contains, and deterministic checkers that make
drift loud instead of gradual. A rule alone is aspirational. A rule with a
script, a test, and a CI step can detect the specific violation it encodes
when those checks run. Other concerns still need review.

## What you get

The kit provides:

- **A small core.** `AGENTS.md` stays under an enforced line budget
  (`scripts/check-budget.py`). It holds rules and pointers — the model's
  working memory, not its library.
- **One source of truth per concern.** Detail lives in `rules/`,
  `runbooks/`, or the project's own docs; the core points at it.
  `scripts/check-orphans.py` flags scanned docs unreachable by filename or
  path mentions from the configured entry points. `scripts/check-pointers.py`
  checks recognized backtick-quoted paths in the core, with declared skips.
  Semantic duplication and whether docs tell the truth remain review's job.
- **Enforcement for selected concerns.** Seven checkers under `scripts/`
  have unit tests under `tests/`; `.github/workflows/drift.yml` runs both on
  pull requests when that workflow is enabled. Scope and exclusions are
  declared in `harness.json`; `HARNESS.md` states what each checker proves.
- **A lifecycle rule.** Finished work leaves the live tree: summarized into
  `ARCHIVE.md`, deleted, recoverable from git history. The agent performs
  this step; no automatic archival or archive-integrity checker is shipped.
- **A convention for defining done.** `rules/done.md` requires proof before
  completion. You populate the actual product criteria and proof commands
  in `AGENTS.md` section 5; the generic harness checks do not define them.

## Getting started

What you need: git, Python 3.12+ (standard library only — no pip
installs), and a coding agent — [opencode](https://opencode.ai) or
[Pi](https://pi.dev), or anything that reads markdown and runs shell
commands. About 15 minutes. Set your git identity first —
`runbooks/adoption.md` step 1 explains why.

**The first thing you owe the agent is what you are making.** The name,
what it is, the stack, how you know it works — one or two sentences in
the first prompt. The agent writes that declaration into section 5 of
`AGENTS.md` (the project's facts), and every later task is measured by
it. An agent you do not tell what it is building will guess; an agent
told will hold itself to your sentence.

The agent helps populate the harness from that brief and the product's
existing sources. It records the workflow, guides and initial definition of
done, wires the proof, and reports back for your review. Missing product
decisions come back to you; the agent must not invent them. "Who runs the
scripts" below explains why the terminal stays mostly closed.

Both paths use one running example, so you can see exactly where your
own words go: **planner**, a small command-line tool, written in Python,
that keeps one week's plan in a plain-text file.

### Path A — the project already exists

planner lives at `https://github.com/you/planner` and works today.

1. Get the scaffold into a repo of its own:

   ```
   git clone --depth 1 https://github.com/trygu/harness-kit my-harness
   rm -rf my-harness/.git
   ```

   (Prefer one repo? Copy the harness files into your project's root
   instead — "Products" gives the trade-off.)

2. Open the agent in that repo and paste — your declaration in place of
   planner's:

   > Read `AGENTS.md`. This project is **planner**: a small command-line
   > tool, written in Python, that keeps one week's plan in a plain-text
   > file; its tests are `pytest`. My working repo is
   > `https://github.com/you/planner`. Initialize git in this repo and
   > commit the scaffold; attach my repo as a product
   > (`scripts/add-product.py`) so it lands at `repos/planner`, keeping
   > its code pristine ("Products" below explains why). Then fill
   > section 5 of `AGENTS.md` with these facts (shape:
   > `templates/project-facts.md` — it starts with what the project is).
   > Populate the harness from the product's sources: point to its domain
   > knowledge and specifications, record its working process, and declare
   > its definition of done and proof commands. Surface missing product
   > decisions for me to resolve. Declare the product in `harness.json`
   > (`product.paths`), run `pytest` inside `repos/planner`, and run
   > `./init.sh` and the harness unit tests until all declared proof is green.
   > Commit the result. Do not push or publish anything.

3. Review the diff. Adoption is done when the checklist below is green.

### Path B — the project does not exist yet

planner is an idea; you are starting it from zero.

1. Clone the scaffold exactly as in Path A step 1.

2. Open the agent in that repo and paste:

   > Read `AGENTS.md`. This project is **planner**: a small command-line
   > tool, written in Python, that keeps one week's plan in a plain-text
   > file. It does not exist yet — create its repo with a first commit,
   > attach it as a product (`scripts/add-product.py`) so it lands at
   > `repos/planner`, and scaffold a Python package with a CLI entry
   > point and a passing `pytest` suite. Initialize git in this repo and
   > commit the scaffold, then fill section 5 of `AGENTS.md` with these
   > facts (shape: `templates/project-facts.md` — it starts with what
   > the project is). Populate the harness with the initial product brief,
   > sources of truth, working process, definition of done and proof commands;
   > keep detail in referenced documents. Surface missing product decisions
   > for me to resolve. Declare the product in `harness.json`
   > (`product.paths`), run `pytest` inside `repos/planner`, and run
   > `./init.sh` and the harness unit tests until all declared proof is green.
   > Commit the result. Do not push or publish anything.

3. Review the diff — in both repos: the harness wiring and the first
   product code.

### What both paths end with

The agent should report back: what was red, what it changed, what is
green now. These three commands verify the harness; an attached product
also needs its own proof, declared in `AGENTS.md` section 5:

```
python3 scripts/check-all.py          # every checker, one command
python3 -m unittest discover -s tests # every checker's contract
./init.sh                             # submodule check + check-all; no unit tests
```

If the defaults don't fit — a relocated core, a bigger line budget —
the agent declares that in `harness.json` (schema: `HARNESS.md`). CI
(GitHub Actions, optional — any CI will do) runs the proof on every
pull request, checking out submodules recursively.

Recommended next step — wire code intelligence: ask the agent to wire
gitnexus; the paste-ready prompt is in "Paste-ready prompts" below. It
installs, indexes, and commits the managed block. One time per machine:
`gitnexus setup` writes the editor MCP configs.

### Adoption is done when

- `./init.sh` exits 0 and prints `all checkers pass`
- section 5 of `AGENTS.md` holds your project's facts — starting with
  what the project is — and no template tokens are left
- the harness points to the project's domain knowledge and specifications,
  and states the working process the agent must follow
- the product's definition of done and proof commands are declared, and
  that product proof has been run successfully
- your product is declared and scanned — the product checker exits 0
- you have reviewed the populated harness and the agent's diff

The step-by-step adoption runbook, including the superproject shape, is
`runbooks/adoption.md`.

## Who runs the scripts

The agent runs them as part of the working process you have defined. It
reads the populated `AGENTS.md`, does the work, and runs the
declared proof — harness checks, unit tests and any product proof — as its
exit condition. Green satisfies that proof; red keeps the loop alive or
requires escalation. The kit supplies no scheduler or runtime stop hook to
force this behavior. You review what the agent reports and what CI says.
The three commands above are the contract between you and the agent, not
homework for either of you.

Any agent that reads markdown and runs shell commands can drive it — the
scripts use only Python's standard library. Two
recommendations from practice:

- **[opencode](https://opencode.ai)** — the recommended driver. It reads
  `AGENTS.md` natively, and small local models work well behind the
  gitnexus MCP: the graph carries the structural knowledge the model does
  not have to guess.
- **[Pi](https://pi.dev)** — a minimal agent harness; sufficient for the
  same job. Adapt it to the workflow, not the other way around.

The harness is optimized for small and local models — **Qwen 4 35B
(MoE)**, **Qwen 3.8 27B**, and their class. That is the design target,
not an afterthought: a core with an explicit line budget, a code
graph that carries the structural knowledge a 27B model should not have
to hold, and checkers that turn "looks done" into "exits 0". The claim
is narrower than "small matches large": a small enforced context and a
proof loop narrow the gap, which is what makes a 27B model driveable. It
is a design bet, dogfooded in sessions driven by exactly these models —
not a benchmarked result; test it against your own workload before you
believe it. The docs are the prompt; the proof commands are the feedback
loop.

The paste-ready prompts are the interface: the first-session handoffs
are the two paths in "Getting started", and the reusable ones are
collected in "Paste-ready prompts" below.

The tool matters less than the contract: the agent exits on proof, never
on the appearance of completion (`rules/done.md`), and it names a one-way
door before walking through it (`rules/one-way-doors.md`).

For larger work, bound the agents themselves by domain: one launcher per
role, a canonical skill owning the detail, permissions denying what the
role must never touch, builder apart from grader (`rules/agent-roles.md`).

## Paste-ready prompts

The two handoffs in Getting started are the first prompts you paste;
this is the rest of the library, for the loop after adoption. Every
block has the same shape as those handoffs: an imperative task, the
proof it must exit on, and the guardrails it must not cross — above
all, never pushing or publishing without your explicit yes (the agent
names a one-way door before walking through it,
`rules/one-way-doors.md`). Each block also carries the reasoning behind
its key move, not just the command: a small model that understands why
a rule exists applies it where you did not think to instruct, and the
linked rule holds the detail.

The templates take `<angle-bracket>` parts. Here is the first one —
"Do a task" — written out in full for the running example, planner, on
an ordinary day two:

> Read `AGENTS.md`. Then do this: add a `planner done` command that
> marks a task complete in the plan file. Consult the code graph before
> editing — impact first, never a text search as a substitute: a small
> model pays for every guessed relationship, so the graph is its
> scaffolding, not a luxury (`rules/code-intelligence.md`). Write the
> failing test first for any new checker — a test never seen failing
> proves nothing (`rules/tdd.md`). Run the declared proof in section 5
> and the unit tests until they are green; done means proven, not
> finished-looking (`rules/done.md`). Report what you changed and the
> proof output. Do not push or publish anything.

Adapt the `<angle-bracket>` parts of the remaining templates to your
workflow, then paste.

**Do a task**

> Read `AGENTS.md`. Then do this: <the task>. Consult the code graph
> before editing — impact first, never a text search as a substitute: a
> small model pays for every guessed relationship, so the graph is its
> scaffolding, not a luxury (`rules/code-intelligence.md`). Write the
> failing test first for any new checker — a test never seen failing
> proves nothing (`rules/tdd.md`). Run the declared proof in section 5
> and the unit tests until they are green; done means proven, not
> finished-looking (`rules/done.md`). Report what you changed and the
> proof output. Do not push or publish anything.

**Review a change**

> Review the current working diff against `AGENTS.md` and `rules/`. A
> diff nobody ran is a hypothesis, so review checks that the proof is
> real and the boundaries held, not that it looks finished: confirm the
> declared proof is green, no agent artifact leaked into a product, every
> commit subject is conventional, and no one-way door was walked without
> an explicit yes. Report findings as a short list. Do not commit, merge,
> or push.

**Fix a red check**

> Run `python3 scripts/check-all.py` and `python3 -m unittest discover
> -s tests`. Red keeps the loop alive, so fix what is red at the root
> cause — test-first if a checker changed — rather than working around
> it. Do not weaken a check to make it pass; when the proof will not go
> green honestly, stop and escalate, never ship on optimism
> (`rules/done.md`). Do not push.

**Wire or refresh code intelligence**

> Wire gitnexus per `runbooks/gitnexus.md`: install it, run `gitnexus
> setup`, index this repo and every product, and commit the managed
> block in `AGENTS.md`. Keep `.gitnexus/` gitignored and never commit
> the index — it is local state, and a stale index is a wrong answer.
> Re-run when the index reports stale. Do not push.

**Add a product**

> Add <product-url> as a product: run `scripts/add-product.py
> <product-url>`, declare it in `harness.json` (`product.paths`), fill
> section 5 of `AGENTS.md` with its proof, and re-run the proof until it
> is green. The product repo is what everyone else sees and should see
> only the product, so keep its code pristine (`rules/product-clean.md`).
> Do not push or publish.

**Scope a change before editing**

> Before touching code, map the blast radius with the code graph
> (`rules/code-intelligence.md`): run `context` on the symbols involved,
> then `impact` (upstream) on each. The graph answers before the grep
> guesses, so know what an edit would break before you make it. Report
> what calls them, the execution flows they sit in, and any HIGH or
> CRITICAL risk. This is a read-only pass — change nothing. Do not push
> or publish.

**Refactor a symbol safely**

> Refactor `<the symbol>` per `rules/code-intelligence.md`: run `impact`
> first to know the blast radius, then rename or extract through the
> graph — never find-and-replace a symbol that has callers, because the
> call graph, not the text, is the source of truth. After editing, run
> `detect_changes` to bound the blast radius, then the declared proof in
> section 5 and the unit tests until they are green. Do not push or
> publish anything.

**Archive finished work**

> Read `rules/lifecycle.md`. Finished work leaves the live tree, so
> summarize this work into an `ARCHIVE.md` entry (`## Title (YYYY-MM-DD)`,
> appended at the end — entries are never rewritten; corrections go in a
> new entry), and delete the files that have left the tree. A doc nothing
> references is stale by definition. Run `python3 scripts/check-all.py`
> until it is green. Do not push.

## Tour of the repo

```
AGENTS.md          always-loaded core: rules and a map — the model reads
                   this first; you edit it least
HARNESS.md         the manual: verification contract, checker table, config,
                   the extension pattern
README.md          this file: how to use the harness
rules/             the discipline, one file per concern: context budget,
                   single source of truth, lifecycle, enforcement, TDD
                   order, done=proven, code intelligence, one-way doors,
                   product-clean
runbooks/          operational guides, each with a status line: adopting
                   the harness, wiring gitnexus
scripts/           the checkers (check-*.py), the shared config loader
                   (harness_config.py), and check-all.py, the runner
tests/             one unit test per checker, plus smoke and dogfood
                   tests — the harness runs its own proof on itself
templates/         harness.json and project-facts.md, the two copies you
                   make when adopting
.github/           CI: unit tests + check-all on every pull request
ARCHIVE.md         append-only log of finished work
init.sh            check submodules and run check-all; no unit tests
```

The checkers need no package manager or third-party runtime dependencies.
Each is a standalone script with a `main()` that returns an exit code, so
any CI system, git hook, or human can run it.

## Day to day: how an agent works under this harness

1. **Read the core.** `AGENTS.md` has a default budget of 150 handwritten
   lines; declared generated blocks are excluded, but still loaded. It says
   what the rules are and where the detail lives. The agent follows pointers
   instead of carrying the library.
2. **Consult the graph.** Before editing, the agent looks up the symbols
   it will touch (`rules/code-intelligence.md`): what they are, who calls
   them, what an edit would break. For small local models the graph is
   not a luxury — it is the difference between a targeted edit and a
   guess.
3. **Test first when adding a checker.** The contract is written before
   the code that satisfies it (`rules/tdd.md`): a test never seen failing
   proves nothing.
4. **Edit, then gate.** After the edit, `detect_changes` reports the indexed
   blast radius. Verify gaps in source before treating it as complete
   (`rules/code-intelligence.md`).
5. **Run the declared proof.** The definition of done lives in
   `AGENTS.md` section 5. Green satisfies the declared checks; red keeps
   the loop alive; un-greenable means stop and escalate, never ship on
   optimism (`rules/done.md`).
6. **Respect one-way doors.** Reversible moves happen fast. Irreversible
   moves — pushing, publishing, migrating data, rewriting shared history —
   get named and a human's explicit yes before anyone walks through
   (`rules/one-way-doors.md`).
7. **Archive when finished.** Completed work is summarized into
   `ARCHIVE.md` and leaves the live tree (`rules/lifecycle.md`). A doc
   nothing references is stale by definition; the orphan checker says so.

## Adding your own checker

One human correction earns one check; a speculative one is maintenance
debt wearing a badge. The pattern — rule, failing test, script, wiring —
lives in `HARNESS.md` ("Extending it"); the test-first order and its
review backstop in `rules/tdd.md`. Some concerns earn no checker at all —
loop behavior (did the agent verify from the user's view?) is not
tree-checkable; those stay rules, with fresh-context review as the
backstop. Do not add a checker until a project earns it.

## Products: the superproject shape

The recommended topology keeps product code free of agent tooling. The
harness is its own repo; each product is a git submodule under it:

```
my-harness/           <- AGENTS.md, rules/, scripts/, CI
└── repos/<product>   <- git submodule; product code only, no AI artifacts
```

Why: the product repo is what everyone else sees, and it should see only
the product. Agent instructions, skills, and MCP config belong in the
harness — product-side hooks would themselves be the banned artifacts.
The embedded shape — harness files copied into the product's root —
works too, but then product and harness share a tree, and there is no
product boundary for the policy to protect.
`scripts/check-product.py` scans each declared product
(`product.paths` in harness.json) and fails on any AI artifact:
`CLAUDE.md`, `AGENTS.md`, `.claude/`, and their kind — including
uncommitted ones. The one declared exception is `.gitnexus/`, a local
gitignored index. The full policy: `rules/product-clean.md`; the topology
steps: `runbooks/adoption.md`.

When the product moves, commit the updated submodule pointer in the
harness repo: that commit is the snapshot — rules and product version
together. CI checks out recursively, and `init.sh` fails loudly on
uninitialized submodules with the exact remedy.

The harness checkers watch the harness. A product's code quality is the
product's own business: each product declares its proof (its test suite)
in section 5, run inside the product repo — `check-all` proves the
superproject, not the product's code.

## Troubleshooting

- **init.sh: "FILL marker not removed"** — a slot in the core was never
  claimed. Fill it (section 5 of `AGENTS.md`) and delete the marker, or
  the build stays red. With `fill.placeholders` enabled, leftover
  `<PROJECT-NAME>`-style tokens are flagged the same way.
- **"core file not found"** — harness.json's `core` points somewhere that
  does not exist. Relative values resolve against `--root` (default: the
  repo root), never the calling directory.
- **"declared product not found" / "empty directory (uninitialized
  submodule?)"** — a declared product is missing or was never checked
  out: `git submodule update --init --recursive`.
- **`git submodule add` fails: "transport 'file' not allowed"** — git
  blocks the file transport for submodules by default (a security
  default since git 2.38). Use `scripts/add-product.py <path>` — it adds
  the `-c protocol.file.allow=always` opt-in for local URLs — or point at
  a real remote URL instead.
- **"product artifact: repos/x/CLAUDE.md"** — an AI artifact leaked into
  a product. Delete it; if the project genuinely needs the path, declare
  it in `product.allow` — exceptions are written down, not silent.
- **CI red, local green** — usually config drift: a checker reads a
  harness.json that CI sees but you edited locally, or the CI checkout
  lacks `submodules: recursive` and the product scan saw nothing.
- **Dangling pointer / orphan doc** — either the referenced file moved
  (update `AGENTS.md`; `scripts/check-pointers.py` verifies recognized
  backtick-quoted paths there, apart from declared skips) or a doc stopped
  being referenced (link it from the core, or archive it).
- **AGENTS.md over budget** — the core grew. Move detail into `rules/` or
  `HARNESS.md` and leave a pointer; that is what the budget is for.

## Design principles

- **Rules and pointers, not knowledge.** The core is working memory. If a
  fact has a source of truth elsewhere, the core points at it.
- **Enforcement is a ladder, not a switch.** Rule, script, test, CI —
  each rung makes the one below it stick.
- **Proof over appearance.** Done is a command that exits 0, declared
  before the work starts.
- **Earned machinery.** Every checker traces back to a real correction.
  Speculative checkers are maintenance debt wearing a badge.
- **What does not belong here:** project domain facts (they live in the
  project's own `AGENTS.md` section 5), and a rule for every possible
  concern — over-generalizing recreates the monolith the harness exists
  to prevent.

## License

MIT — see [LICENSE](LICENSE). © 2026 trygu.
