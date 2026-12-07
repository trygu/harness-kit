# harness-kit

A kit for the **outer harness** around coding agents. An agent is a model
plus everything wrapped around it, and most of its reliability lives in that
wrap: the instructions it reads before acting (**guides**) and the checks that
catch it after (**sensors**). harness-kit is that wrap — a small always-loaded
core, rules enforced by scripts, tests and CI instead of exhortation, and a
definition of done that means *proven*, not *looks done*.

It is built for serious work with LLMs, especially small ones: a minimal,
enforced context is what keeps a small model sharp instead of hedging.

*(This kit does not run an agent and is not a runtime — it disciplines the
runtime you already use. The framing follows current "harness engineering"
usage: guides steer feed-forward, sensors correct feed-back.)*

The mechanism in one picture:

```mermaid
flowchart TD
    H["You — declare what you are making:<br/>name, what it does, stack, how it's proven"]
    C["Guides · feed-forward<br/>AGENTS.md, the always-loaded core:<br/>rules and pointers, your facts in section 5"]
    R["rules/ — one short file per concern,<br/>the library the core points into"]
    W["The agent works<br/>graph before edits, tests before code"]
    P{"Sensors · feed-back<br/>proof green? check-all + unit tests"}
    F["Red keeps the loop alive:<br/>fix the root cause, re-run —<br/>never ship on optimism"]
    D["Done = proven — you review the diff;<br/>one-way doors need your explicit yes"]
    A["Finished work leaves the live tree:<br/>summarized into ARCHIVE.md"]

    H --> C --> W
    R -. steers .-> W
    W --> P
    P -->|red| F --> W
    P -->|green| D --> A
```

This README explains how to use it. `HARNESS.md` is the reference manual —
the guarantees, the checker table, the full configuration schema. Start with
`AGENTS.md`, the always-loaded core, then come back here.

## Who this is for

Anyone doing serious work with LLMs — especially smaller ones — and who is not
one-shotting Candy Crush clones in Claude Code.

You keep agents in real repos across sessions, you make multi-file changes you
have to maintain, and you ship the products they touch. You want to *trust* the
agent between checkpoints, so the harness carries the discipline — guides that
steer it before it acts, sensors that make drift loud before it reaches you —
and you stop re-reading every diff and re-explaining every rule.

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
script, a test, and a CI step is a guarantee.

## What you get

By construction, a project using this harness has:

- **A small core.** `AGENTS.md` stays under an enforced line budget
  (`scripts/check-budget.py`). It holds rules and pointers — the model's
  working memory, not its library.
- **One source of truth per concern.** Detail lives in `rules/`,
  `runbooks/`, or the project's own docs; the core points at it.
  `scripts/check-orphans.py` flags any doc the core cannot reach, and
  `scripts/check-pointers.py` fails a broken pointer — dead docs and dead
  links are loud. (Semantic duplication is review's job, not a machine
  check.)
- **Enforcement, not exhortation.** Every concern that can be checked
  from the file tree has a checker under `scripts/`, a unit test under
  `tests/`, and a CI step (`.github/workflows/drift.yml` runs both on
  every pull request).
- **A lifecycle.** Finished work leaves the live tree: summarized into
  `ARCHIVE.md`, deleted, recoverable from git history.
- **A written definition of done.** The project declares the commands
  whose green means done, in `AGENTS.md` section 5. An agent loop exits
  on that proof, never on the appearance of completion
  (`rules/done.md`).

## Getting started

What you need: git, Python 3.12+ (standard library only — no pip
installs), and a coding agent — [opencode](https://opencode.ai) or
[Pi](https://pi.dev), or anything that reads markdown and runs shell
commands. About 15 minutes. Set your git identity first
(`git config user.name`, `git config user.email`) — the runbook's step 1
explains why. Your job is to create the repo, tell the agent what you
are making, and review what it reports; the agent runs the commands —
"Who runs the scripts" below explains why.

**The first thing you owe the agent is what you are making.** The name,
what it is, the stack, how you know it works — one or two sentences in
the first prompt. That declaration is what the agent writes into section
5 of `AGENTS.md` (the project's facts), what the product scan judges
against, and what every later task is measured by. An agent you do not
tell what it is building will guess; an agent told will hold itself to
your sentence.

Both paths below use one running example, so you can see exactly where
your own words go: **planner**, a small command-line tool, written in
Python, that keeps one week's plan in a plain-text file.

### Path A — the project already exists

planner lives at `https://github.com/you/planner` and works today.

1. Create the harness repo and attach the product as a submodule:

   ```
   git clone --depth 1 https://github.com/trygu/harness-kit my-harness
   rm -rf my-harness/.git
   cd my-harness
   git init && git add -A
   git commit -m "feat: adopt the harness-kit scaffold"
   scripts/add-product.py https://github.com/you/planner
   ```

   (Or use GitHub's "Use this template" button instead of the clone.)
   The product lands at `repos/planner`; the helper opts into the file
   transport git ≥ 2.38 blocks by default (for local paths only) and
   derives the name from the URL. This is the recommended shape —
   harness and product apart, the product repo clean of agent tooling
   ("Products" below explains why). If you would rather keep one repo,
   copy the harness files into the product's root instead (the embedded
   shape); the trade-off is one paragraph in "Products".

2. Open the agent in the harness repo and paste this — the whole
   handoff, with your own declaration in place of planner's:

   > Read `AGENTS.md`. This project is **planner**: a small command-line
   > tool, written in Python, that keeps one week's plan in a plain-text
   > file. Its repo is the submodule at `repos/planner`; its tests are
   > `pytest`. Run `./init.sh` and the unit tests, and report what is
   > red. Then fill section 5 of `AGENTS.md` with these facts (shape:
   > `templates/project-facts.md` — it starts with what the project is),
   > declare the product in `harness.json` (`product.paths`:
   > `repos/planner`), and re-run the proof until it is green. Do not
   > push or publish anything.

### Path B — the project does not exist yet

planner is an idea; you are starting it from zero. Same shape, with one
difference: the product repo is created first, because a submodule must
point at a real commit.

1. Create the harness repo exactly as in Path A step 1, minus the
   add-product line.

2. Create the product repo, give it its first commit, and attach it:

   ```
   cd ..                                   # next to the harness repo
   mkdir planner && cd planner
   git init && echo "# planner" > README.md
   git add -A && git commit -m "chore: initial scaffold"
   cd my-harness                           # back into the harness repo
   scripts/add-product.py ../planner       # a local path; a forge URL works the same
   ```

3. Open the agent in the harness repo and paste — the same declaration,
   plus the instruction that the product is empty and gets scaffolded
   first:

   > Read `AGENTS.md`. This project is **planner**: a small command-line
   > tool, written in Python, that keeps one week's plan in a plain-text
   > file. It does not exist yet — `repos/planner` holds one commit with
   > a README. Scaffold it first: a Python package with a CLI entry
   > point and a passing `pytest` suite. Then run `./init.sh` and the
   > unit tests, and report what is red. Fill section 5 of `AGENTS.md`
   > with these facts (shape: `templates/project-facts.md` — it starts
   > with what the project is), declare the product in `harness.json`
   > (`product.paths`: `repos/planner`), and re-run the proof until it
   > is green. Do not push or publish anything.

### What both paths end with

The agent should report back: what was red, what it changed, what is
green now. The proof is always these three commands — the contract
between you and the agent:

```
python3 scripts/check-all.py          # every checker, one command
python3 -m unittest discover -s tests # every checker's contract
./init.sh                             # layout + everything above
```

Green looks like this (excerpt):

```
pointers OK (29 references, skipped .gitnexus/, .claude/)
all checkers pass
```

If the defaults don't fit — a relocated core, a bigger line budget —
the agent declares that in `harness.json` (schema: `HARNESS.md`). CI
(GitHub Actions, optional — any CI will do) runs the first two commands
on every pull request, checking out submodules recursively.

Recommended next step — wire code intelligence: ask the agent to wire
gitnexus; the paste-ready prompt is in "Paste-ready prompts" below. It
installs, indexes, and commits the managed block. One time per machine:
`gitnexus setup` writes the editor MCP configs.

### Adoption is done when

- `./init.sh` exits 0 and prints `all checkers pass`
- section 5 of `AGENTS.md` holds your project's facts — starting with
  what the project is — and no template tokens are left
- your product is declared and scanned: `1 product repos clean`
- you have reviewed the agent's diff

The step-by-step adoption runbook, including the superproject shape, is
`runbooks/adoption.md`.

## Who runs the scripts

In day-to-day work, not you. The harness is built to be driven by a
coding agent: the agent reads `AGENTS.md`, does the work, and runs the
declared proof — `scripts/check-all.py` and the unit tests — as its exit
condition. Green is done; red keeps the loop alive. You review what the
agent reports and what CI says. The three commands above are the contract
between you and the agent, not homework for either of you.

Any agent that reads markdown and runs shell commands can drive it — the
scripts are plain stdlib Python, no framework, nothing to install. Two
recommendations from practice:

- **[opencode](https://opencode.ai)** — the recommended driver. It reads
  `AGENTS.md` natively, and small local models work well behind the
  gitnexus MCP: the graph carries the structural knowledge the model does
  not have to guess.
- **[Pi](https://pi.dev)** — a minimal agent harness; sufficient for the
  same job. Adapt it to the workflow, not the other way around.

The harness is optimized for small and local models — **Qwen 4 35B
(MoE)**, **Qwen 3.8 27B**, and their class. That is the design target,
not an afterthought: a core small enough for any context window, a code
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
HARNESS.md         the manual: guarantees, checker table, config schema,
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
init.sh            validate the layout, check submodules, run everything
```

A few things are deliberately absent: no package manager, no runtime
dependencies, no framework. Every checker is a standalone script with a
`main()` that returns an exit code, so any CI system, git hook, or human
can run it.

## Day to day: how an agent works under this harness

1. **Read the core.** `AGENTS.md` is under ~150 lines by construction. It
   says what the rules are and where the detail lives. The agent follows
   pointers instead of carrying the library.
2. **Consult the graph.** Before editing, the agent looks up the symbols
   it will touch (`rules/code-intelligence.md`): what they are, who calls
   them, what an edit would break. For small local models the graph is
   not a luxury — it is the difference between a targeted edit and a
   guess.
3. **Test first when adding a checker.** The contract is written before
   the code that satisfies it (`rules/tdd.md`): a test never seen failing
   proves nothing.
4. **Edit, then gate.** After the edit, `detect_changes` bounds the blast
   radius mechanically, before any human review spends attention on it.
5. **Run the declared proof.** The definition of done lives in
   `AGENTS.md` section 5. Green means done; red keeps the loop alive;
   un-greenable means stop and escalate, never ship on optimism
   (`rules/done.md`).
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
  (update `AGENTS.md`; `scripts/check-pointers.py` verifies every
  backtick-quoted path resolves) or a doc stopped being referenced (link
  it from the core, or archive it).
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