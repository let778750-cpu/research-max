# Pairing with a Research Base Workspace: From a Method Library to a Complete Research Workbench

**中文**：[pairing-with-base.md](pairing-with-base.md) · **Back to README**：[README.en.md](../README.en.md)

`research-max` is a **domain-neutral method library**: its seven skills answer questions such as “how to check novelty for a topic, how to freeze experiments, how to write a paper, how to produce figures, and how to report conclusions,” and it ships with offline mechanical check scripts and optional cross-model research procedures.

Real research, however, has another half: private literature originals and full-text conversions, unpublished ideas and shelved hypotheses, domain-specific numerical solvers and verification code, state continuity across weeks and months, accumulated reviewer counterexamples, and boundaries around “which material may be sent to which model.” Forcing all of this into a general-purpose skill library would erode the library’s domain neutrality; leaving it entirely to the model to recall ad hoc during conversation would lose evidence and authorization.

A **domain base workspace** is the local, private skeleton that carries this other half. `research-max` pairs with it through skill mounting: **the base manages materials, state, tools, and permission boundaries, while the method library governs working procedures and quality standards.**

> Boundary note: Both this guide and `base-template/` are domain-neutral templates. They contain and reference no specific user’s private literature, unpublished topics, local directories, or project state. Copy the templates into your own private repository to fill them in.

---

## 1. The Four-Layer Pairing Architecture

<p align="center">
  <img src="assets/pairing-architecture.svg" alt="Four-layer pairing architecture of research-max and a domain base workspace" width="100%">
</p>

<details>
<summary>View the editable Mermaid architecture source</summary>

```mermaid
flowchart TB
  subgraph L4["Layer 4 · External support (optional, independent of each other)"]
    LIT["Central literature library<br/>Bibliographic metadata & versions · originals · full-text page anchors · neutral exports"]
    MEM["Research memory layer (optional)<br/>Three-way separation: raw transcript archive / PLAN+TASKS / insight cursors"]
    EXP["Submission & review experience base (optional)<br/>Look up counterexamples by problem · three-tier evidence grading"]
    ECO["Public ecosystem tools<br/>transfer-plus · dialogue-trace · autofigure"]
  end

  subgraph L3["Layer 3 · Domain base workspace (your private repository)"]
    RULE["Thin persistent shared rules AGENTS.md<br/>Role distinction · authorization & D8 · task-based method selection"]
    MAP["README.md directory map & project conventions<br/>Storage / evidence read-only / external sharing authorization"]
    PROJ["Projects organized by research question<br/>README · PLAN.md · TASKS.md · isolated discussions/ · process records/"]
    DET["Domain deterministic execution framework (optional)<br/>LLM proposes · deterministic verification & transactional commit<br/>LLM has no direct state-write permission"]
  end

  subgraph L2["Layer 2 · Skill mounting & client entry points"]
    LINK["Flat single-skill mounting<br/>.claude/skills/skill-name · .agents/skills/skill-name<br/>junction / symlink / --copy"]
    CLI["Client entry points share root rules<br/>AGENTS.md · .claude/CLAUDE.md · GEMINI.md"]
  end

  subgraph L1["Layer 1 · Method library: research-max"]
    S1["Seven self-contained skills (13–29 line thin entry points)<br/>Load references / templates / scripts on demand"]
    S2["Offline deterministic checks (no network, no model calls)<br/>writing_lint · figure_lint · reply_lint · research_infra"]
    S3["Optional integrations (require per-turn authorization)<br/>Cross-Harness bridging · multi-model independent research & anonymous peer review"]
  end

  USER["Researcher (source of final judgment and authorization)"] --> L3
  CLI --> RULE
  LINK --> S1
  RULE --> S1
  PROJ --> S1
  PROJ --> LIT
  LIT -->|neutral export with annotations stripped| S3
  MEM -.->|no reading in invited blind review| S3
  EXP -.->|query counterexamples on demand| PROJ
  DET --> S2
  S3 --> PROJ
```

</details>

| Layer | What it holds | Who maintains it | Typical scale |
|---|---|---|---|
| Layer 1 · Method library | The seven `research-max` skills, offline lint tools, optional `integrations/` | Versioned independently in the upstream repository; users use it read-only or submit PRs | `SKILL.md` is 13–29 lines per skill; detailed rules read on demand |
| Layer 2 · Mounting & entry points | Skill-directory junctions/symlinks (or copies), root `AGENTS.md`, `.claude/CLAUDE.md`, `GEMINI.md` | Configured once on the machine; upstream updates to source directories take effect immediately (`--copy` requires re-copying) | Root `AGENTS.md` is about 45 lines |
| Layer 3 · Base workspace | Root `README.md` project conventions and directory map, question-organized project directories, `PLAN.md`/`TASKS.md`, isolated discussions and process records, domain deterministic tool code | Your private Git repository; large originals and frozen archives can be ignored from Git at different tiers while remaining 100% retained locally | Grows with research scale |
| Layer 4 · External support | Central literature library, optional research memory base, optional submission experience base, public sister tools | Separate directories or separate private repositories, registered and referenced by path in the root `README.md` | Reused across projects, single source of truth |

---

## 2. Distinguish Roles First: Who Can Read What, and Who Can Write What

The most common failure when pairing with a base workspace is not technical—it is **role conflation**: placing a model invited to independently find flaws inside the host’s memory store, or letting it “review independently” while reading the author’s notes. The table below gives the default permission contracts for four common roles in this architecture (stricter project-specific rules take precedence):

| Data / capability | Host session (Host) | Invited independent research lane (Peer lane) | Scoped reviewer lane (Scoped reviewer) | System-under-test session (System under test) |
|---|---|---|---|---|
| Shared rules `AGENTS.md` and the seven-skill catalog for this run | Read; select methods on demand | Read the same version of the shared rules and method catalog approved for provision | Read only the rules and materials required by this lane’s task | Read only the tested system’s own role prompts and rules (do not read host research rules) |
| Originals and materials approved for this run and lane | Read | Read (search, query, and request supplements within this lane’s visible scope) | Read only materials within the scoped range | Read only inputs explicitly provided for that sample or run |
| Central literature library **originals and matching-version full text** | Read | Read via neutral export packages (do not browse the central library directory directly) | Provided within the authorized scope | Not open (prevents test items from leaking into the system under test) |
| Library `notes.md`, reading status, annotations, `claims` excerpts | Readable (still verify against the original text) | **Invisible** (stripped during export) | **Invisible** | **Invisible** |
| Project `PLAN.md` / `TASKS.md` / current gap list | Read; update within authorized scope | Does not read the host’s PLAN by default (prevents anchoring on host conclusions); receives only the neutral task brief for this run | Does not read (unless explicitly required by the task) | Does not read |
| Research memory base / Vault / raw conversation archive | Read and write as authorized (discussions may be recorded) | **No reading, no writing** | **No reading, no writing** | **No reading, no writing** |
| Other participants’ reports, code, and peer-review remarks | Host may read only after all are collected and sealed; if the host also competes, seal this lane’s output first | Invisible until first answers are sealed; during peer review, read the complete anonymous originals of the other lanes per the run’s rules | Does not read (sees only the manuscript/comments given by the user) | Invisible |
| Domain deterministic execution framework state store / formal evaluator | Host reviews results; does not hand-edit frozen evidence | If approved to invoke via an independent copy for this lane, use read-only or controlled transactional interfaces | No write access | Invoked only through the tested interface; no background database modification rights |

> **Key distinction**: Directory junctions, temporary working directories, and “telling it in the prompt not to look” **do not equal OS-level isolation**. If the environment allows a tested session to traverse the disk freely, test answers, other lanes’ reports, and private memory must be placed outside its readable scope, or exposed only through read-only service interfaces that do not leak information. Cross-model agreement is also not independent verification, let alone self-granted scientific acceptance.

---

## 3. Six Core Pairing Mechanisms

### Mechanism 1: Thin Persistent Constitution + Task-Based Method Selection (Rejecting Context Bloat)

- **Practice**: Copy `research-max`’s [`project-agents/AGENTS.md`](../project-agents/AGENTS.md) (R25, about 45 lines, under 2 KB) directly as the base’s root `AGENTS.md`. It states only five things: entry and resumption, independent judgment, cross-model research and delegation, research integrity and evidence (including D8), and task-based selection among the seven method-library skills plus authorization and communication bottom lines.
- **On-demand triggering**: Handle everyday Q&A and clearly scoped small edits directly. For concrete tasks such as topic novelty checking, experiment design, manuscript drafting, or figure production, the model then opens the corresponding skill’s `SKILL.md` (13–29 lines) and reads only the needed `references/` files according to its rules map. **You do not need to run all 35 stages or load 13 roles just to check one figure.**
- **Clients share one root specification**:
  - Claude Code: In the root `.claude/CLAUDE.md`, put `@../AGENTS.md` on the first line (resolved relative to the `.claude/` directory to the root `AGENTS.md`), with only Claude-specific additions below (such as hook or permission differences).
  - Gemini / Antigravity: In the root `GEMINI.md`, state “when hosting, read `AGENTS.md` and `README.md`; when invited, rely only on the materials for this run,” and specify local artifact locations and terminal output style.
  - Codex / Kimi Code / general agents: Read the root `AGENTS.md` directly; if the client supports `.agents/skills/`, all seven skills are automatically discoverable at `.agents/skills/<name>/SKILL.md`.
- **Relationship to single projects**: The base is a cross-project host skeleton. A standalone research project outside a base can also use `project-agents/` directly (see [`project-agents/README.md`](../project-agents/README.md) for companion instructions). If a project’s more specific authorization, checkpoint, or submission procedures differ from the template, **merge the differences and keep the project’s stricter requirements** rather than overwriting the whole file.

### Mechanism 2: Flat Single-Skill Mounting + Non-Admin Junctions

- **Why mount individual skill directories instead of linking the entire `research-max` root into `.claude/skills`?**
  - Hosts such as Claude Code scan **flatly** at `<skills-dir>/<skill-name>/SKILL.md`. Linking the seven subdirectories of `research-max` separately to `.claude/skills/research-topic`, `.claude/skills/figure-craft`, etc. yields a standard flat skills directory.
  - If you treat the entire `research-max` root as `.claude/skills` (i.e., `.claude/skills` points directly to the repository root), you do get `<skills>/research-topic/SKILL.md`, but you also pull non-skill content such as `docs/`, `integrations/`, `examples/`, `base-template/`, and `.git/` into the skills scan root—which is untidy and makes it harder to expose only a subset of skills to a given base.
  - Cross-skill collaboration inside `research-max` is **mentioned in plain text by skill name** (for example, “use `research-topic` D8”), and does not rely on out-of-bounds relative links like `../paper-writing/...`. Therefore installing a single skill independently (e.g., `npx skills add ... --skill figure-craft`) will not break internal links. The caveat: if a companion script mentioned across skills (such as `paper-writing`’s `writing_lint.py` mentioned by `report-writing`) is not found alongside a partial installation in the current project, the AI should honestly state that the tool is not installed and fall back to plain-text rules or ask you to install it, rather than fabricating a check result.
- **Tool-based mounting**: Use [`base-template/link_skills.py`](../base-template/link_skills.py):
  - Writes both `.claude/skills/<name>` and `.agents/skills/<name>` at once, serving Claude Code as well as hosts that follow `.agents/skills` such as Codex, Cursor, Kimi, and Gemini.
  - On Windows, creates **directory junctions** with `mklink /J` (**no administrator privileges and no Developer Mode required**, and works across local drives); falls back to symbolic links on failure, or copies directly with `--copy`.
  - **Whole-batch preflight check**: Checks all target locations first; if any location already contains a user directory with the same name or a link pointing elsewhere, it writes nothing for the entire batch, exits non-zero, and lists the conflicts—never silently overwriting.
  - **Inspectable and uninstallable**: `--check` is strictly read-only and writes nothing to disk. Uninstall with `--unlink`, which removes only links/copies recorded in the script’s own manifest (`.research-max-links.json`) whose targets are unchanged; directories created manually by the user or links later repointed by the user are always left untouched.
  - Automatically adds `/.claude/skills/`, `/.agents/skills/`, and the manifest file to the base’s `.gitignore` (on local disk they are links or copies, so Git does not track the source code twice).

### Mechanism 3: Central Literature Library × D8 Full-Text Pause × Neutral Export

This mechanism grounds `research-topic`’s literature verification rules in a concrete filesystem layout while solving a subtle problem in multi-model collaboration: **notes read by the host can “leak the answer.”**

#### 3.1 Identity, Versions, and Full-Text Assets

- **Unique bibliographic records and a single source of truth**: Use one `catalog.json` (or equivalent index) to register all entries, with `stable_id` as the unique machine key (directory names may carry human-readable title suffixes; tools resolve by `stable_id`). DOI and title + year + lead-author keys are used for deduplication; **put the preprint, conference, and journal versions of the same study in the `versions` list of one entry—do not split them into separate literature items**—otherwise three versions of the same conclusion get miscounted as “three independent papers supporting it” (pseudo-replication).
- **Per-entry file contract** (template in `base-template/literature/README.md`):
  - `source.pdf` (or the true format of the webpage/source code): legitimately obtained original, with source and `acquisition` information recorded;
  - `fulltext.md`: readable full text with PDF physical page anchors (such as `<!-- PDF physical page 4 -->`), with images stored in `assets/`;
  - `conversion.json`: conversion receipt (source SHA-256, conversion tool and version parameters, page-count audit, defect flags);
  - `notes.md`: **exists only for entries actually read**; do not pre-fill “seed conclusions” for unread entries (if empty, honestly record 0 items rather than fabricating filler);
  - Derived navigation (BibTeX, categorized READMEs) is generated by scripts from `catalog.json`; never hand-edit a second copy of the bibliography.
- **Reading and cross-checking discipline**: A format-conversion tool (such as a PDF parser) reporting “conversion succeeded” only means the mechanical pipeline finished; **it does not prove that formula symbols, sub/superscripts, table rows and columns, and captions are unshifted**. Before writing into `PLAN.md`, freezing experiments, citing in the manuscript, or claiming priority, read the full Markdown text continuously and cross-check key formulas, numbers, and figures/tables against the original pages (rendering the original page image by physical page number to verify). Reuse already-verified full text of the same version instead of converting repeatedly.

#### 3.2 Closed Loop with D8 Missing-Full-Text Pause

`research-topic`’s D8 defines “what to do when required full text is missing”; the base handles “where to put it, where to drop supplements, and how to notify”:

1. **Consolidated missing-items brief**: Combine all blocking missing items from the current round into one list (title, missing version or attachment, known DOI/official link, full path of the unified supplement drop directory) instead of interrupting the user piecemeal for each paper.
2. **Pause and collect in-flight work**: Pause the close-reading/research lines that depend on that full text; truthfully collect already-issued in-flight requests and mark the reason for pausing. Preserve checkpoints and do not truncate reports to pass them off as complete conclusions.
3. **Verify after supplementation, then resume**: After the user places files in the agreed supplement location and notifies you, verify version, hash/page count, ingest and convert for verification, and only then continue close reading. Proceed with stated limitations within a specified scope **only when the user explicitly releases the pause**, and record “which parts of the conclusions have not yet been checked against the original text.”
4. **Consistent status semantics**: Review D8 pause status **based on current evidence needs**—a past task missing a given paper does not mean a new question still lacks it. The host judges based on the actual dependencies of the current task: neither keeping historical D8s permanently latched mechanically, nor auto-clearing a new task’s required missing items because of a past release.

#### 3.3 Neutral Export: Giving Independent Research Lanes “Clean Ammunition”

In multi-model independent research or anonymous peer review, if you give each model only your own abstract or reading notes, they merely orbit your viewpoint. The base literature library should provide a **neutral export interface** (a script or controlled export workflow):

| Allowed in an export package | Forbidden in an export package |
|---|---|
| Original PDF/originals (or licensed attachment page images) | `notes.md`, personal reading notes, rewritten literature summaries |
| Same-version `fulltext.md` and necessary `assets/` images | Reading status, `reading` fields, and `claims` tables from `catalog.json` |
| **Neutral manifest**: only entry identifier, version label, title (provided the title itself does not leak the host’s stance), relative file names, page count, SHA-256 | Highlight annotations, bookmark notes, your credibility judgments of the paper, or “pro/con” labels |
| Shared rules and method catalog common to this run (same version) | Other participants’ names, model identity mappings, Q&A from past runs, private directory structure |

Operational boundaries:
- Place export directories in the approved directories for the current run (do not create shared subdirectories directly inside the central library directory, to avoid polluting central library structure); exporting itself **does not modify the central bibliography or process other to-dos**.
- A single item may support exporting only specified physical page images (to check formulas or figures without extra context, or conversely to reduce material size).
- **Copyright and subscription licenses come first**: PDFs downloaded via institutional subscriptions often restrict redistribution. Before exporting to external cloud-model clients, verify licensing and per-turn user authorization; unpublished manuscripts and confidentiality-bound data require separate authorization. When no shareable version is available, the invitee identifies the gap and the host verifies against originals or reports limitations within authorization—**never silently substituting an unverified paraphrase**.

### Mechanism 4: Three-Layer Memory/Record Separation + Blind-Review Isolation of Research Memory

Many AI research workspaces mix “chat history,” “project progress,” and “idea notes” in one `memory.md`. The result is either accumulating clutter or blind-review models reading all of the author’s prior reasoning leanings. We recommend a strict three-layer separation:

| Layer | What it stores | What it does not store | When to read/write |
|---|---|---|---|
| ① Raw transcript archive | Verbatim visible dialogue, timestamps, and session identifiers (can be written automatically via host hooks) | Rewritten “conclusion summaries” | Append-only, read-only for traceability; used to verify “what the user actually said at the time” |
| ② Project documentation layer | Each project’s `README.md` (entry point for question and facts), `PLAN.md` (adopted designs, rationale, and acceptance), `TASKS.md` (current status, blockers, evidence, and next steps) | Unadopted brainstorming, unverified conjectures | Edit `PLAN` when a design is adopted; update only the responsible `TASKS` when status changes; reference across projects without copying |
| ③ Research memory base (optional) | Divergent insights, shelved hypotheses, key disagreements, important negative results, uninitiated questions, cross-session **thread cursors** (`_threads/INDEX.md`-style indexes) | Code, raw data, long logs (store relative-path pointers only); routine progress running logs | Incrementally written when the host session produces new insights; new sessions read cursors first and then read specific nodes—never dump the whole base |

Supporting discipline (templates in `base-template/memory/`):

- **Long sessions and post-compaction resumption**: When taking over, switching windows, or after automatic context compaction, first check the user’s current question and latest corrections, then consult the owning `TASKS.md` and gap evidence. Summaries and older records may stem from the same statement: even if they agree on the surface, they can both miss a later verbal correction. When wording is unclear and affects the next decision, look up the user’s exact words in this session at the specific point. Historical delegations, referenced attachments, or other models’ opinions do not expand authorization or lift pauses.
- **Minimal Vault discipline**: Zero writes when nothing changed; capture at most 3 high-value nodes per turn; deduplicate by title/alias/tag before creating a node (update the existing node on a match); budget recall briefs (e.g., ≤15 items, roughly ≤2,000 characters/words); record negative results and dead ends on equal footing with positive results and tag them. Capture immediately when the user says “note this down”; do not log purely routine Q&A.
- **Hard isolation red lines**: **Invited independent research, anonymous peer review, blind review, and system-under-test sessions must neither read nor write the research memory base**; do not write during purely read-only review or when disk-write authorization has not been granted. This is the enforcement guarantee at the intersection of “distinguish roles first” in `project-agents/AGENTS.md` and the memory-base protocol—physically separate via directory permissions or session working directories, or at minimum write the read ban into this lane’s initial task brief and inspect tool events.
- **Directly replaceable external tools**: The research memory base is an interface, not mandatory software. You can build your own Markdown Vault from the templates in this directory, or integrate the public project [`dialogue-trace`](https://github.com/let778750-cpu/dialogue-trace) (cross-task research workflow memory for Codex with an optional Obsidian timeline, MIT license; its current preview version explicitly states support for Codex on Windows only—refer to that repository’s README).

### Mechanism 5: Domain Deterministic Execution Framework — LLM Proposes, Program Commits

If you research task planning, scheduling, control, simulation, optimization, or any system with explicit constraints, your base typically also contains a **domain software framework/solver**. Keep a clear division of labor with `research-max`’s methodological gates:

- **`research-max` governs “whether the research process is honest and compliant”**: whether protocols are frozen, data splits isolated, baselines fair, negative results retained, and conclusion evidence anchors complete (`research-execution` G0–G9 and statistical evaluation rules).
- **The domain deterministic framework governs “whether system state is changed legitimately”**: for a model proposal to become system state, it must pass through a deterministic validator and a transactional commit boundary.

Generalized engineering contracts distilled from this:

1. **Three-layer responsibilities and four kinds of division of labor**: Treat “modeling/solution proposal,” “candidate solving/algorithm selection,” and “verification and failure diagnosis” as business responsibilities—**not as a fixed number of three LLM calls**. If a simple task can be solved directly by known algorithmic rules, go straight to the algorithm rather than forcing an LLM pass.
2. **Three chains that must be connected**:
   - Natural-language task → **consumable problem model** (explicit input sources, units/coordinate systems/spatiotemporal reference frames, decision variables, objectives, constraints, and unknowns, checked by typed contracts);
   - Problem model → **work declarations and tool-invocation graph** (recording why a role or tool is called, dependency and barrier relationships; independent tools can run in parallel, and required results form barriers);
   - Structured diagnostics → **bounded method revision** (classify failures into “missing data / infeasible constraints / algorithm failure / insufficient budget,” then decide whether to supply data, revise the model, switch algorithms, or stop at budget—**not repeatedly throwing an error string back at the same model**).
3. **No direct write permission for LLMs**: LLMs in a system under test or execution framework **have no right to directly write to the state store, plan tables, or execution records**. They may submit only **complete candidate objects**, which a deterministic validator checks against all hard constraints; upon passing, a transactional store commits them and issues a receipt (when commit outcome is unknown, reconcile via receipts/queries rather than guessing through blind retries).
4. **Separate new-algorithm R&D from online operation**: When an LLM genuinely needs to generate new algorithm code, follow an offline R&D chain of “independent verification → baseline comparison → review → registration as a managed tool.” When this chain is not wired up, write “not implemented” honestly—do not claim capability by merely creating a directory.
5. **Default offline/fake + three separate tiers of evidence**: Default daily engineering regression to fake models and small synthetic cases, consuming no API quota and requiring no GPU. **Passing engineering tests, a real model run actually succeeding, and physical/scientific metrics being valid** are three different things, evidenced separately. A multi-agent scheme must be compared fairly—under equal data, tools, budget, information, and parallelism—against classical adaptive workflows and a single agent; any extra value from multi-agent orchestration must come from better modeling, method selection, or diagnosis, not from passing off decomposition and parallelism that a single agent can also do as an advantage.
6. **Single source for code and contracts**: Domain models, units, and constraints live in domain adapters and numerical backends; the generic collaboration controller does not hardcode domain-specific formulas. Configuration is derived from code contracts (with `--check` guarding against drift), not kept consistent by hand-editing multiple JSON/YAML files.

### Mechanism 6: Submission and Review Experience Base — Query Counterexamples on Demand, Don’t Turn Cases into Dogma

`research-execution`’s archival and reuse rules allow consulting external submission/review experience on demand. The base (or an external private directory) can provide an organizational template for such an experience base (see `base-template/experience/`):

- **Query by problem, not by emotion**: When facing concrete problems such as “extrapolating local success rate to end-to-end success,” “comparing the whole pipeline but not knowing which component works,” “rankings flipping whenever a scoring metric changes,” or “contradictory reviewer comments,” consult **contrastive cases** through the problem index—look both at papers rejected over this criticism and at papers accepted despite the same issue, avoiding searches that only confirm your own judgment (survivorship bias).
- **Record decision states separately**: Desk rejection, post-review rejection, author withdrawal, resubmission after rejection, formal acceptance, proof stage, formal publication, and post-publication correction/retraction are distinct events. Record personal scores, author responses, and formal decisions separately, marking missing items as “unknown.”
- **Deduplicate common provenance**: Multiple reviewers for the same manuscript, multiple rounds of versions, and repeated resubmissions must first be tagged with their **common-source relationship**—do not treat five reviews of the same case as five independent pieces of statistical evidence.
- **Three-tier evidence grading and revocability**:
  - `case lead`: a single case or unverified explanation; kept only as a reminder;
  - `conditional caution`: a risk independently verifiable in a single case, with applicable conditions and counterexamples explicitly stated;
  - `general method`: backed by multiple independent lines of evidence and tested across different contexts, considered for promotion into the method layer **only when counterexample-narrowing conditions can be stated** (and even then, formally modifying `research-max` rules must still follow the repository maintenance procedure and `SOURCES.md` audit).
- **Three non-oversteps**: Cases cannot replace literature verification, cannot lift a D8 pause, and cannot enter the system under test as ground-truth answers; do not use a non-random case collection to estimate a journal’s true acceptance rate; others’ unpublished review comments and manuscripts are bound by confidentiality and copyright—store and read them locally only within permitted scope, and verify authorization separately before putting them in a public repository or sending them to external models.

---

## 4. Building Your Own Base from Scratch: A 6-Step Checklist

Below, `<research-max路径>` denotes the absolute path of this repository on your machine, and `<基座根>` denotes your newly created private base directory (replace the placeholders with your own paths; directory names such as `projects/` and `literature/` may be changed to Chinese names—just update the directory map in the root `README.md` accordingly).

### Option A: Windows PowerShell

```powershell
# 1. Create the private base directory (do not put it inside the research-max repository)
$repo = '<research-max路径>'
$base = '<基座根>'
New-Item -ItemType Directory -Force -Path $base | Out-Null

# 2. Copy the thin shared rules and base README template (do not overwrite existing files: compare and merge first if present)
if (-not (Test-Path "$base\AGENTS.md")) { Copy-Item "$repo\project-agents\AGENTS.md" "$base\AGENTS.md" }
if (-not (Test-Path "$base\README.md")) { Copy-Item "$repo\base-template\workspace-README.template.md" "$base\README.md" }

# 3. Copy the base directory skeleton and client entry-point templates
Copy-Item "$repo\base-template\projects" "$base\projects" -Recurse -ErrorAction SilentlyContinue
Copy-Item "$repo\base-template\literature" "$base\literature" -Recurse -ErrorAction SilentlyContinue
# Optional: research memory and submission experience base
Copy-Item "$repo\base-template\memory" "$base\memory" -Recurse -ErrorAction SilentlyContinue
Copy-Item "$repo\base-template\experience" "$base\experience" -Recurse -ErrorAction SilentlyContinue
New-Item -ItemType Directory -Force -Path "$base\.claude" | Out-Null
if (-not (Test-Path "$base\.claude\CLAUDE.md")) { Copy-Item "$repo\base-template\.claude\CLAUDE.md" "$base\.claude\CLAUDE.md" }
if (-not (Test-Path "$base\GEMINI.md")) { Copy-Item "$repo\base-template\GEMINI.md" "$base\GEMINI.md" }

# 4. Run a read-only check of mount status first, then create junctions (no admin privileges required)
python "$repo\base-template\link_skills.py" --root $base --check
python "$repo\base-template\link_skills.py" --root $base
python "$repo\base-template\link_skills.py" --root $base --check

# 5. Edit the <angle-bracket placeholders> in $base\README.md and each subdirectory README
```

### Option B: macOS / Linux (bash)

```bash
repo='<research-max路径>'
base='<基座根>'
mkdir -p "$base/.claude"

[ -f "$base/AGENTS.md" ] || cp "$repo/project-agents/AGENTS.md" "$base/AGENTS.md"
[ -f "$base/README.md" ] || cp "$repo/base-template/workspace-README.template.md" "$base/README.md"
cp -rn "$repo/base-template/projects" "$base/"
cp -rn "$repo/base-template/literature" "$base/"
cp -rn "$repo/base-template/memory" "$base/"        # optional
cp -rn "$repo/base-template/experience" "$base/"    # optional
[ -f "$base/.claude/CLAUDE.md" ] || cp "$repo/base-template/.claude/CLAUDE.md" "$base/.claude/CLAUDE.md"
[ -f "$base/GEMINI.md" ] || cp "$repo/base-template/GEMINI.md" "$base/GEMINI.md"

# 6. Check first, then mount (symbolic links)
python3 "$repo/base-template/link_skills.py" --root "$base" --check || true
python3 "$repo/base-template/link_skills.py" --root "$base"
python3 "$repo/base-template/link_skills.py" --root "$base" --check
```

After mounting:
- Treat `AGENTS.md` as a local thin specification—when upstream `research-max` updates `project-agents/AGENTS.md`, review the diff before deciding whether to sync (if local base-specific clauses have been added, merge manually while keeping authorization and pause red lines).
- Once mounted via junction/symlink, running `git pull` in `research-max` to update skill bodies immediately propagates to all clients in the base; if using `--copy`, re-run `--copy` after updating sources to sync (be sure to unlink first or confirm the targets are copies managed by this tool).

---

## 5. The Four-Piece Public Ecosystem: Chaining Them into One Complete Research Workflow

The four public repositories below are each installed independently and carry different licenses. Pick and choose as needed; none requires the others:

| Public project | License | Stage it addresses | Where it combines with this base |
|---|---|---|---|
| [**research-max**](https://github.com/let778750-cpu/research-max) | MIT (`ai_tone_detect.py` / `ai_tone_report.py` under CC BY-NC 4.0; see `NOTICE`) | Seven research procedures, offline mechanical checks, isolated multi-model research and peer-review custody | Layer 1 method library (this repository) |
| [**transfer-plus**](https://github.com/let778750-cpu/transfer-plus) | AGPL-3.0 | Chinese parallel-text reading of Zotero papers: local BabelDOC layout, vector math preserved, paper files never leave the machine; translation backend supports any OpenAI-compatible endpoint | On the Layer 4 literature-reading side: after reading the original for understanding, originals still enter the central literature library for verification under `research-topic` D8 / close-reading rules |
| [**dialogue-trace**](https://github.com/let778750-cpu/dialogue-trace) | MIT | Research memory for Codex: connects discussions across different tasks by research question, preserves original messages and evidence, optional Obsidian timeline | Can replace or serve as the Layer 4 research memory layer (current preview supports only Codex on Windows; still obey the no-reading rule for invited/blind-review sessions when integrating) |
| [**autofigure**](https://github.com/let778750-cpu/autofigure) | MIT | Rebuilds paper figure PNGs into native editable PowerPoint (text and formulas remain editable), auditing quality with hashes, object binding, and metrics | Follows `report-writing` (defense/group-meeting slides): first produce figures with `figure-craft` or start from finalized paper figures, then rebuild them as editable PPT graphics |

**A typical combined pipeline**:

1. **Read the original** (`transfer-plus` local bilingual parallel text aids comprehension) → originals and full text enter the library (`literature/` contract, `catalog.json` records versions, `fulltext.md` page anchors, `research-topic` D8 handles missing items).
2. **Define the question and check novelty** (`research-topic` nearest-neighbor falsification and full-text close reading) → adopted topics are written into a project’s `PLAN.md`; uninitiated inspirations stay in the research memory layer for now.
3. **Experiment design and freezing** (`research-execution` G0–G9, `research_infra.py` offline task/snapshot tools) → if the base has a domain deterministic framework, model proposals enter the system through deterministic verification and transactional commit, with negative results and failure ledgers retained as usual.
4. **Critical cross-model checks** (`integrations` multi-model independent research and anonymous peer review, or single-module cross-Harness bridging) → supply original texts to each independent lane via **neutral export packages**; the host seals its own judgment first, exchanges complete anonymous reports once all are collected, and reports to the researcher only after archiving and recomputation checks.
5. **Writing, figures, presentation, and delivery** (`paper-writing` drafting and manuscript audit → `figure-craft` journal figures and grayscale self-checks → `report-writing` defense slides and speaker notes, optionally with `autofigure` for editable reconstruction → `turn-report` conclusion-first formal deliverables with evidence anchors, running the corresponding offline lint before delivery).

---

## 6. Common Misuses and Correct Practices

| Misuse | Why it causes problems | Correct practice |
|---|---|---|
| Giving invited “independent” models direct access to the research memory base or historical conversations | Anchored by the host’s preferences and old conclusions before it even starts thinking, losing its independent value | Give invited sessions only this run’s neutral task brief + approved originals + method catalog; combine physical working-directory separation with a read-ban rule for double protection |
| Sending invited models your own `notes.md` or a summary saying “this paper proves XX” | You have done the literature selection and conclusion judgment for it; it merely paraphrases you | Export originals, same-version `fulltext.md`, and a pure-metadata manifest via neutral export |
| Assuming directory junctions / separate temporary directories = a security sandbox | A process with system read permissions can still scan other lanes’ files or private libraries | Verify real sandbox boundaries in sensitive settings; place only this lane’s readable materials within its readable scope |
| Counting a paper’s arXiv, conference, and journal versions as 3 independent supporting papers | Same-source results are treated as independent corroboration from multiple sources | Group versions by `stable_id`; count citations and evidence as one study |
| Skipping PDF cross-checks of formulas and tables once Markdown conversion succeeds | Misaligned sub/superscripts, fractions, and table rows/columns directly change scientific meaning | Read the full text continuously + check original page images by physical page at key points; receipts record only the range actually read |
| Asking the model to “write a draft from the abstract and common sense first” when required full text is missing | Abstracts cannot support mechanism details and easily produce unverified assertions | Trigger D8: consolidated short brief of missing items, unified supplement directory stated, and this line paused—unless the user explicitly releases it with limitations stated |
| Writing LLM-returned JSON directly into the execution framework state store | Missed constraints, illegal states, or hallucinated tool names pollute system state | Complete candidates pass through a deterministic validator and transactional commit; LLMs have no direct write permission |
| Hardcoding a piece of “experience” into general rules after a single rejection | Single cases carry domain and reviewer idiosyncrasy, inviting over-defensiveness | Record as a `case lead` first; consider promotion through the three-tier grading only after verifying applicable conditions and counterexamples |

---

## Related Entry Points

- Thin per-project rules template and onboarding guide: [`project-agents/`](../project-agents/README.md)
- Blank base templates and mounting script: [`base-template/`](../base-template/README.md)
- Independent research and anonymous peer-review procedure guide: [`integrations/独立研究.md`](../integrations/独立研究.md)
- Cross-client experiment bridging and comparison boundaries: [`integrations/README.md`](../integrations/README.md)
- Rule sources, applicability boundaries, and counterexamples: [`SOURCES.md`](../SOURCES.md)
