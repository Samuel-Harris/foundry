# Phase `board` checks

Phase `board` ships `packages/s-stack/.apm/skills/sam-mode/assets/status-board.html`, the status board template. An orchestrator publishes it once per feature and then writes only to the page's database. The behavioural checks render the template with a stubbed database in headless Chrome and compare what the page shows with exact expected values.

## Rerun

### Rendered board in headless Chrome

The script writes its harness to a fresh `mktemp` directory and never writes into the repository. It wraps the template in the skeleton the Artifact tool publishes, which includes `[hidden]{display:none!important}`, and defines `window.claude.use("db")` as a stub. The stub serves placeholder documents, live (`fromCache: false`) or cached (`fromCache: true`), on a timeline the scenario sets, and deep-freezes every body it delivers, so a page that edits delivered data in place fails. The database and every reference are proxies: `onSnapshot`, `get`, `doc`, `collection`, `where`, `orderBy`, `limit`, `id` and `path` read, and any other member, such as `set`, `update`, `delete`, `add`, `acquire` or one not yet in the API, records a write. The stub also records each subscription. The page's clock starts at 2026-01-31T09:05:00Z and runs with Chrome's virtual time, or stands still with `freeze`, so every age is exact. Chrome runs under `TZ=UTC` and the stub makes `en-GB` the default date locale, so every visible time is exact text. Headless Chrome will not make a window narrower than 500 px, so the page runs in an `iframe` of width `w` (400 by default) and height `h` (1400 by default), and the script reads that frame's own sizes. Chrome resolves no host name, so the run touches nothing outside the machine, the template's web fonts never load, and every measurement uses the fallback faces a viewer sees when Google Fonts does not answer. A line break inside a word counts only between two letters or digits, because the browser may break between punctuation marks such as `>` and `<` and the line still reads.

Every Chrome call runs under a 30-second wall-clock bound, through `timeout`, `gtimeout` or a `perl` fallback that runs Chrome in its own process group, in the order `tests/structural/run-tier1.sh` uses. A call that times out has its process group killed and runs once more. A second timeout fails that scenario, and every later scenario is reported as skipped and fails. An exit trap kills any Chrome process still using the run's profile directories and removes the directory, also after an interrupt.

Each line of the `LIST` block is one scenario: a virtual-time budget in milliseconds, extra Chrome flags (`-` for none) and the query string the stub and collector read.

- `theme` is `light` or `dark`, set as `data-theme`, or `os`, which sets no `data-theme` and runs Chrome with `--blink-settings=preferredColorScheme=0` so the page's own `prefers-color-scheme: dark` block must apply.
- `tick` is the age of `tick_at` in minutes (5 by default), `tickms` the age in milliseconds, or `bad` for an unreadable 71-character string. `stale` sends `stale_after_min`; without it the field is absent. `hostile` sends a `feature` carrying markup and a `javascript:` architecture URL. `afk` sends `board/meta.afk`: `full` with every part, `notify` with no return time, one session, one round and notifications on, `bad` with every field unreadable, or `null`; without it the field is absent.
- `fixture` names the first data set (`full` by default). `deliver` is `live` (data after 20 ms), `silent` (never), `late` (after 11 s), `cached` (cached only), `live-cached` (live, then the same data cached at 300 ms, or with a tick `ctick` minutes old when `ctick` is set), `live-cached-error` (that, then the failing listeners fail at 600 ms), `nodb` (`use("db")` resolves `null`), `error-before` or `error-after` (at 300 ms). `error` lists the sources whose listeners fail with `permission-denied`. `swap` sends every source the data of another fixture, live, at 300 ms, and `tick2` sends the same fixture again at 300 ms with a new tick age.
- `at` lists the virtual times at which the page is read. `interact=focus` focuses the `octo-org/api#21` link in Ready for your review, the first pull request of its second group, scrolls the map to 80 px and the page to its end, then sends every listener a second, identical snapshot, and reads the page again after it and after the 30-second re-render. `interact=scroll` widens both tables to 1200 px with a test style, scrolls the Pull requests table to its end, the Phases table to 37 px and the map to its end, then does the same. `words` checks word breaks.

| Fixture | Holds |
| --- | --- |
| `full` | A 66-character orchestrator branch with no hyphen or other break point, and one repository, `octo-org/api`, in `board/meta.repos`. Every phase and pull request is in that repository, and a pull request's id is `octo-org/api#<number>`. This run's phase shape: `foundation` with `[]`, six middle phases on `foundation` until `merged`, `default-stack` on the other seven until `done`, unsorted, every state tone and all four scheduling values. Drafts #11 (rank 1, on #12, `needs_update: true`), `"12"` (rank 2, a digit string, the only one that is ready) and #13 (rank 3, on #11, #12, #100 and #9, failing checks, markup in its title, a `javascript:` URL), open `"100"` with an `http:` URL and `needs_update: true`, merged #9 with `needs_update: null`. Joined through #13, #11, #12 and #100 are one stack of four with one ready pull request. `board` live with `pane: null`. Eight needs out of order: two AFK decisions, one with a door, markup in its `detail` and `prs` of `[11, "100", 77]` (an `https` pull request, an `http` one and one with no document), the other with a 200-character unbroken string in its `detail` and `prs` of `["12"]`; two decisions, one with a `javascript:` link in its summary, the other with a `ref`, a two-line `detail` and a pane; two prompts, one with a 61-character pane; and two of unknown kinds, each with a door: the retired `restack` and an older `handover`. 22 recent items, two out of time order. |
| `review` | Eleven pull requests, unsorted. Ready: a rank tie between two drafts, a null rank, an open pull request, and two drafts in a dependency cycle, which is also a stack of two. Not ready: one with failing checks that depends on a closed pull request, one with `needs_update` true, one with it missing, one with it null, and the closed one. |
| `stacks` | `full`'s phases and thirteen pull requests in `octo-org/api` and `octo-org/web`. Two stacks of three. In one, a middle pull request needs an update, so the other two are ready and share a stack only through it. The other runs from an `api` pull request to a `web` one. The first group is the stack whose first ready pull request has the lowest rank, which is not the stack with the lowest numbers. Not stacked: the ready pull request with the lowest rank of all, a ready open one with a null rank, one with `merge_after` on the `web` pull request, and one that depends on a merged pull request. Two more are not ready, one needing an update and one with failing checks. |
| `loose` | Two ready pull requests joined to no stack, one on a merged pull request, and a stack of two in which neither pull request is ready. |
| `lanes-a`, `lanes-b` | Five phases in three columns and two skipping edges. They differ only in which first-column phase each skipping edge leaves from. |
| `share` | Four columns and three skipping edges: two share a source, two share a target, and two overlap without sharing an end. Solid and dashed edges share each end. |
| `long` | Ids of 40 characters that share their first 39, one of 41 characters, and `spec-planner-handbooks`, and a recent item with an unreadable 71-character time. |
| `missing`, `cycle`, `unreadable`, `flat`, `empty` | A dependency with no phase document and unknown state and scheduling values; a dependency cycle; unreadable `depends_on` entries, among them one of 102 characters and a string `depends_on`; phases with no dependencies; no documents. |

| Promise | Scenarios that assert it |
| --- | --- |
| Eight sections, in order, under exact headings | every scenario |
| No `<title>` element, and the tab title from `board/meta.feature` | every scenario; `full` |
| Header: feature, both branches, an `https` architecture link; markup in `feature` shown as text and a non-`https` architecture link shown as plain text | `full`, `hostile` |
| Decisions: every item but prompts, AFK decisions then decisions then unknown kinds, the retired `restack` among them, oldest first within a kind; an "AFK decision" chip, door chip only on AFK decisions and decisions, `ref` before the summary, `detail` in full as text with its line break, a long unbroken `detail` wrapping inside the page at every width, `prs` linked to an `https` pull request and plain otherwise, no pane, waiting time, count, empty state | `full`, `empty`, `swap`, every width scenario |
| Permission prompts: only prompts, oldest first, with summary, phase, pane and waiting time, count, empty state | `full`, `empty`, `swap` |
| AFK notice in the header, in the notice style and not the stale banner's: every part in order, "back about" only with a readable `until`, singular and plural counts, notifications on or off, unreadable fields skipped; no notice when `afk` is null or absent | `afk=full`, `afk=notify`, `afk=bad`, `afk=null`, every other scenario |
| Ready for your review: draft and open pull requests whose `needs_update` is exactly false and whose checks do not fail, rank order with null last and ties by number, dependencies first, cycle fallback, "after" and "merge after" notes for unmerged pull requests only, chips, empty state | `full`, `review`, `stacks`, `loose`, `empty` |
| Ready for your review grouped by stack. A stack is the draft and open pull requests joined by `depends_on`, in any repository, counted over every unmerged pull request, so two ready pull requests joined only through one that is not ready share a stack. `merge_after` and a merged dependency join none. Stacks of two or more come first, in the order of each stack's first ready pull request, each under an `h3` that reads `Stack of n`, with `, m ready` when fewer than n are ready. Pull requests in no stack, and stacks with no other ready member, follow under `Not stacked`. With no stack group there is one list and no heading. The count is every ready pull request, each row keeps its `data-pr`, and focus survives a re-render in a later group | `full`, `review`, `stacks`, `loose`, `interact=focus` |
| Gates: the heading and the empty state | every scenario, `empty` |
| Pull requests: every row and cell, ordered by number, digit strings read as numbers, no update chip for a null `needs_update`, empty state | `full`, `review`, `empty` |
| Phases: every row and cell, scheduling phrases, unknown values, Depends on, a live session with and without a pane, relative time with its `datetime`, empty state | `full`, `missing`, `unreadable`, `cycle`, `flat`, `empty` |
| Phases: under each state chip a stepper of the seven states, Spec to Done, in order, on one line inside its cell and hidden from screen readers. Passed steps have an accent bar at 0.55 opacity, the current step a full accent bar and a label at weight 600 in `--fg`, later steps a `--line` bar, read by computed style. For `board`, in Verify, Spec, Plan and Implement are passed, Verify is current, and Review, PR and Done are later. An unknown state marks no step. The rows' cell text leaves the stepper out | every scenario, in light, dark and OS dark, at 320 to 1000 px; `full`; `missing` |
| Recent changes: first 20 in stored order, each time's visible text and `datetime`, null `from`, empty state | `full`, `empty` |
| Heartbeat: last tick's visible time and `datetime`, age, Fresh or Stale chip, banner minutes, no tick, unreadable tick | every scenario with `board/meta` |
| Staleness: more than 40 minutes by default and more than `stale_after_min` when sent, above or below 40, exact to the millisecond | `freeze` scenarios |
| Staleness re-judged every 30 seconds with no write | `tickms=2380000` read at 29.9 s and 30.1 s; `stale=10&tickms=555000` read at 59.9 s and 60.1 s |
| A later live tick replaces the verdict either way; a cached tick never judges; a live verdict survives cached data, also with another tick, and a dead listener | `tick2`, `cached`, `live-cached`, `ctick`, `live-cached-error`, `error-after`, `error-before` with `meta` |
| Every section follows later snapshots | `swap` both ways |
| Every section reads Loading before data and while the store is silent; no database, data unreachable after 10 s and cleared by data, cached data counted as unreachable | `nodb`, `silent`, `late`, `cached`, `live-cached` |
| A failed subscription marks only its section, before and after data, for every source | `error-before`, `error-after` |
| Exactly one subscription per source, never renewed | every scenario |
| The page never writes | every scenario |
| Only text, never markup, from data, anywhere on the page; only `https://` links | every scenario |
| Chip tones, the same palette for state chips and map nodes, in light, dark and OS dark | every scenario |
| Phone tables show column names; wider tables show a header | every scenario |
| No page scroll at 320, 400, 601, 700 and 1000 px; at 1000 px no line break between two letters or digits of a word of up to 16 characters, and no clipped chip | width scenarios, `words` |
| Map columns by layer, ids sorted in each column, columns centred, 168 by 44 nodes, gaps 56 and 12, padding 12 | every map |
| One 24-unit lane per skipping edge, including shared sources, shared targets and overlaps, above every node | `full`, `lanes-a`, `lanes-b`, `share` |
| SVG size equal to the layout and holding every node and edge; nodes as wide as labels up to 40 characters and at most 20 units wider; a cut with "…" above 40 | every map, `long` |
| Edges from the source's right middle to distinct points on the target's left side, dashed exactly for `done`, with arrowheads, crossing no other node | every map |
| Node state line and tone; unknown nodes; the legend; the cycle line; unreadable entries; no map without edges | `full`, `missing`, `cycle`, `unreadable`, `flat` |
| The map scrolls inside its own box | every map |
| Focus, page scroll and the scroll of the map and both tables kept across a snapshot and the 30-second re-render | `interact=focus`, `interact=scroll` |

Run it from the repository root. It needs Google Chrome at `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`, or the path in `CHROME`. Without Chrome it prints `PENDING: Google Chrome not found at <path>, so the board cannot be rendered here` and exits `0`. `TEMPLATE` points it at another copy of the template, which is how the mutation proof under Evidence runs it.

```bash
bash <<'EOF'
set -euo pipefail
template="${TEMPLATE:-$PWD/packages/s-stack/.apm/skills/sam-mode/assets/status-board.html}"
chrome="${CHROME:-/Applications/Google Chrome.app/Contents/MacOS/Google Chrome}"
if [ ! -x "$chrome" ]; then echo "PENDING: Google Chrome not found at $chrome, so the board cannot be rendered here"; exit 0; fi
[ -f "$template" ] || { echo "FAIL: $template is missing"; exit 1; }
dir="$(mktemp -d)"
trap 'pkill -KILL -f "user-data-dir=$dir/" 2>/dev/null || true; rm -rf "$dir"' EXIT
trap 'exit 1' INT TERM HUP
limit=30

bounded() {
  if command -v timeout >/dev/null 2>&1; then
    timeout -k 5 "$limit" "$@"
  elif command -v gtimeout >/dev/null 2>&1; then
    gtimeout -k 5 "$limit" "$@"
  else
    perl -e 'my $t = shift; my $pid = fork // die "fork: $!";
      if (!$pid) { setpgrp(0, 0); exec @ARGV or exit 127 }
      setpgrp($pid, $pid);
      $SIG{ALRM} = sub { kill "KILL", -$pid; waitpid($pid, 0); exit 124 };
      alarm $t; waitpid($pid, 0); kill "KILL", -$pid;
      exit($? & 127 ? 128 + ($? & 127) : $? >> 8)' "$limit" "$@"
  fi
}

cat > "$dir/stub.js" <<'JS'
(() => {
  const q = new URLSearchParams(location.search);
  const theme = q.get("theme") || "light";
  if (theme !== "os") document.documentElement.setAttribute("data-theme", theme);
  const T0 = Date.UTC(2026, 0, 31, 9, 5);
  const RealDate = Date;
  const started = performance.now();
  const now = () => (q.has("freeze") ? T0 : T0 + Math.floor(performance.now() - started));
  window.Date = class extends RealDate {
    constructor(...args) { super(...(args.length ? args : [now()])); }
    static now() { return now(); }
  };
  const toLocale = RealDate.prototype.toLocaleString;
  RealDate.prototype.toLocaleString = function (locale, options) { return toLocale.call(this, locale ?? "en-GB", options); };
  window.__T0 = T0;
  const iso = (ms) => new RealDate(T0 - ms).toISOString();
  const ago = (min) => iso(Math.round(min * 60000));
  const metaWith = (tick, tickms) => {
    const meta = {feature: "placeholder-feature", orchestrator_branch: "placeholder_feature_orchestrator_with_a_long_unbroken_branch_name", repos: [{repo: "octo-org/api", default_branch: "main"}],
      architecture_url: "https://example.com/architecture",
      tick_at: tickms != null ? iso(Number(tickms)) : tick === "bad" ? "unreadable-" + "0123456789".repeat(6) : ago(Number(tick || 5))};
    if (q.has("stale")) meta.stale_after_min = Number(q.get("stale"));
    if (q.has("hostile")) Object.assign(meta, {feature: "placeholder-feature <b>bold</b><img src=x>", architecture_url: "javascript:alert(3)"});
    if (q.has("afk")) meta.afk = {
      full: {since: ago(180), until: ago(-180), sessions: 2, rounds: 3, notify: false},
      notify: {since: ago(180), until: null, sessions: 1, rounds: 1, notify: true},
      bad: {since: "soon", until: 5, sessions: "2", rounds: null, notify: "yes"},
      null: null}[q.get("afk")];
    return meta;
  };
  const dep = (phase, until) => ({phase, until});
  const REPO = "octo-org/api", WEB = "octo-org/web";
  const prId = (number, repo = REPO) => repo + "#" + number;
  const middle = ["launcher", "board", "orchestrator-handbook", "phase-handbooks", "pr-handbook", "spec-planner-handbooks"];
  const onFoundation = [dep("foundation", "merged")];
  const phase = (id, state, scheduling, min, depends_on, more) =>
    ({phase: id, repo: REPO, state, scheduling, waits_for: null, session_live: false, pane: null, changed_at: ago(min), depends_on, ...more});
  const plan = (id, depends_on, state = "Plan") => phase(id, state, "queued", 5, depends_on);
  const LONG = "orchestrator-handbook-and-phase-handboo";
  const lanes = (skips) => [plan("a1", []), plan("a2", []), plan("b1", [dep("a1", "merged")]), plan("b2", [dep("a2", "merged")]),
    ...skips.map(([c, a]) => plan(c, [dep("b" + c[1], "merged"), dep(a, "merged")]))];
  const pr = (number, state, review_rank, depends_on, checks, needs_update, more) => ({number, repo: REPO, url: "https://example.com/pull/" + number,
    title: "Review fixture " + number, phase: "alpha", state, checks, base: "main", depends_on, review_rank, needs_update, ...more});
  const recentItems = Array.from({length: 22}, (_, i) => ({
    at: ago([0, 10, 5][i] ?? i * 5), phase: "p" + String(i + 1).padStart(2, "0"), from: i === 0 ? null : "Plan", to: "Implement"}));
  const fullPhases = [
    phase("pr-handbook", "Plan", "queued", 50, onFoundation),
    phase("default-stack", "Spec", "blocked", 90, ["foundation", ...middle].map((p) => dep(p, "done"))),
    phase("foundation", "PR", "closed", 120, []),
    phase("launcher", "Implement", "live", 3, onFoundation, {session_live: true, pane: "%12"}),
    phase("board", "Verify", "live", 20, onFoundation, {session_live: true, pane: null}),
    phase("orchestrator-handbook", "Review", "queued", 30, onFoundation),
    phase("phase-handbooks", "Spec", "blocked", 45, onFoundation, {waits_for: "a decision on the handbook layout"}),
    phase("spec-planner-handbooks", "Done", "closed", 240, onFoundation)];
  const build = (meta) => ({
    full: {
      "board/meta": meta,
      "board/recent": {items: recentItems},
      phases: fullPhases,
      prs: [
        {number: 13, repo: REPO, url: "javascript:alert(1)", title: "Pull request C <b>not bold</b><img src=x>", phase: "board", state: "draft", checks: "failing", base: "main", depends_on: [prId(11), prId(12), prId(100), prId(9)], review_rank: 3, needs_update: false},
        {number: 11, repo: REPO, url: "https://example.com/pull/11", title: "Pull request A", phase: "launcher", state: "draft", checks: "passing", base: "placeholder-feature-orchestrator", depends_on: [prId(12)], review_rank: 1, needs_update: true},
        {number: "100", repo: REPO, url: "http://example.com/pull/100", title: "Ready for a human", phase: "foundation", state: "open", checks: "none", base: "main", depends_on: [prId(9)], review_rank: null, needs_update: true},
        {number: "12", repo: REPO, url: "https://example.com/pull/12", title: "Pull request B", phase: "launcher", state: "draft", checks: "pending", base: "main", depends_on: [], review_rank: 2, needs_update: false},
        {number: 9, repo: REPO, url: "https://example.com/pull/9", title: "Merged groundwork", phase: "foundation", state: "merged", checks: "passing", base: "main", depends_on: [], review_rank: null, needs_update: null}],
      needs: [
        {kind: "afk-decision", phase: "launcher", summary: "Keep the launcher's retry at three attempts.", ref: "AFK-2",
          detail: "Chose three attempts <b>not bold</b><img src=x> because the reviews passed with three.", prs: [prId(11), prId(100), prId(77)], door: "two-way", pane: null, since: ago(30)},
        {kind: "prompt", phase: "launcher", summary: "Allow the launcher to run tmux.", door: null, pane: "%12", since: ago(15)},
        {kind: "afk-decision", phase: "board", summary: "Name the board's section Decisions.", ref: "AFK-1",
          detail: "Chose Decisions. Reason: " + "0123456789".repeat(20), prs: [prId(12)], door: null, pane: null, since: ago(40)},
        {kind: "restack", phase: "launcher", summary: "Restack launcher onto the merged foundation.", door: "two-way", pane: null, since: ago(50)},
        {kind: "handover", phase: "board", summary: "Hand the board session over.", door: "one-way", pane: "%3", since: ago(60)},
        {kind: "prompt", phase: "board", summary: "A permission prompt waits in the session.", door: null, pane: "%" + "1234567890".repeat(6), since: ago(4)},
        {kind: "decision", phase: "phase-handbooks", summary: "Choose the handbook layout.", ref: "alpha-r1",
          detail: "Options: one page per phase, or one page for all.\nRecommendation: one page per phase.", prs: [], door: "two-way", pane: "%7", since: ago(10)},
        {kind: "decision", phase: "default-stack", summary: "Approve the tag <a href=\"javascript:alert(2)\">now</a>", door: "one-way", pane: null, since: ago(23)}],
    },
    review: {"board/meta": meta, prs: [pr(36, "draft", 2, [], "passing", false), pr(30, "draft", null, [], "none", false),
      pr(34, "draft", 2, [], "passing", false), pr(31, "draft", 2, [prId(32)], "passing", false), pr(32, "draft", 3, [prId(31)], "pending", false),
      pr(33, "draft", 1, [prId(35)], "failing", false), pr(35, "closed", 0, [], "none", false), pr(37, "draft", 4, [], "passing", undefined),
      pr(38, "open", 5, [], "pending", true), pr(39, "open", 6, [], "none", false), pr(40, "draft", 7, [], "passing", null)]},
    stacks: {"board/meta": meta, phases: fullPhases, prs: [
      pr(21, "draft", 2, [], "passing", false), pr(22, "draft", 3, [prId(21)], "passing", false),
      pr(7, "draft", 4, [prId(22)], "pending", false, {repo: WEB, url: "https://example.com/web/pull/7"}),
      pr(31, "draft", 1, [], "passing", false), pr(32, "draft", 5, [prId(31)], "passing", true), pr(33, "draft", 6, [prId(32)], "passing", false),
      pr(41, "draft", 0, [], "none", false), pr(42, "open", null, [], "passing", false), pr(43, "draft", 9, [], "passing", true),
      pr(44, "draft", 10, [], "failing", false), pr(45, "draft", 7, [], "passing", false, {merge_after: [prId(7, WEB)]}),
      pr(10, "merged", null, [], "passing", null), pr(46, "open", 8, [prId(10)], "passing", false)]},
    loose: {"board/meta": meta, prs: [pr(51, "draft", 1, [], "passing", false), pr(52, "open", 2, [prId(50)], "none", false),
      pr(50, "merged", null, [], "passing", null), pr(61, "draft", 3, [], "passing", true), pr(62, "draft", 4, [prId(61)], "failing", false)]},
    missing: {"board/meta": meta, phases: [phase("alpha", "Shipping", "weird", 5, [dep("ghost", "merged"), dep("<b>ghost</b>", "done")])]},
    cycle: {"board/meta": meta, phases: [plan("alpha", [dep("beta", "merged")]), plan("beta", [dep("alpha", "done")]), plan("gamma", [dep("alpha", "merged")])]},
    unreadable: {"board/meta": meta, phases: [
      plan("alpha", [{phase: 5, until: "merged"}, dep("beta", "later"), "beta", dep("x".repeat(80), "soon")]),
      plan("beta", "alpha"), plan("gamma", [dep("alpha", "merged")])]},
    flat: {"board/meta": meta, phases: [plan("alpha", []), plan("beta", null), {...plan("gamma", []), depends_on: undefined}]},
    "lanes-a": {"board/meta": meta, phases: lanes([["c1", "a1"], ["c2", "a2"]])},
    "lanes-b": {"board/meta": meta, phases: lanes([["c1", "a2"], ["c2", "a1"]])},
    share: {"board/meta": meta, phases: [plan("a", [], "Done"), plan("b", [dep("a", "merged")], "PR"),
      plan("c", [dep("b", "merged"), dep("a", "done")], "Implement"), plan("d", [dep("c", "merged"), dep("a", "merged"), dep("b", "done")], "Verify")]},
    long: {"board/meta": meta, "board/recent": {items: [{at: "unreadable-" + "0123456789".repeat(6), phase: LONG + "cd", from: "Review", to: "Implement"}]},
      phases: [plan(LONG + "a", []), plan(LONG + "b", [dep(LONG + "a", "merged")], "Review"),
      plan("spec-planner-handbooks", [dep(LONG + "a", "done")], "Done"), plan(LONG + "cd", [dep(LONG + "b", "merged")], "Implement")]},
    empty: {},
  });
  const name = q.get("fixture") || "full";
  const data = build(metaWith(q.get("tick"), q.get("tickms")))[name];
  const cachedData = q.has("ctick") ? build(metaWith(q.get("ctick"), null))[name] : data;
  const later = q.has("swap") || q.has("tick2") ? build(metaWith(q.get("tick2") ?? q.get("tick"), null))[q.get("swap") || name] : null;
  const deliver = q.get("deliver") || "live";
  const failing = (q.get("error") || "").split(",").map((s) => ({meta: "board/meta", recent: "board/recent"}[s] || s));
  window.__writes = [];
  window.__subs = [];
  const listeners = [];
  const frozen = (v) => { if (v && typeof v === "object") { Object.values(v).forEach(frozen); Object.freeze(v); } return v; };
  const snapshotOf = (set, path, fromCache) => {
    const metadata = {fromCache, hasPendingWrites: false};
    if (path.includes("/")) return {id: path.split("/")[1], exists: path in set, data: () => frozen(structuredClone(set[path])), metadata};
    const docs = (set[path] || []).map((body, i) => ({id: String(i), exists: true, data: () => frozen(structuredClone(body)), metadata}));
    return {docs, size: docs.length, empty: !docs.length, docChanges: () => [], metadata};
  };
  const ref = (path) => ({
    id: path.split("/").pop(),
    path,
    onSnapshot(next, fail) {
      window.__subs.push(path);
      const emit = (set, fromCache = false) => () => next(snapshotOf(set, path, fromCache));
      const error = () => fail({code: "permission-denied", message: "stub"});
      const fails = failing.includes(path);
      listeners.push(emit(later || data));
      if (["live", "error-after", "live-cached", "live-cached-error"].includes(deliver)) setTimeout(emit(data), 20);
      if (deliver === "error-before") setTimeout(fails ? error : emit(data), 20);
      if (deliver === "cached") setTimeout(emit(data, true), 20);
      if (deliver === "late") setTimeout(emit(data), 11000);
      if (deliver.startsWith("live-cached")) setTimeout(emit(cachedData, true), 300);
      if (deliver === "error-after" && fails) setTimeout(error, 300);
      if (deliver === "live-cached-error" && fails) setTimeout(error, 600);
      if (later) setTimeout(emit(later), 300);
      return () => {};
    },
    get: async () => snapshotOf(data, path, false),
  });
  const READS = new Set(["onSnapshot", "get", "doc", "collection", "where", "orderBy", "limit", "id", "path"]);
  const guarded = (target) => new Proxy(target, {
    has: () => true,
    get(t, key) {
      if (typeof key !== "string" || key === "then" || READS.has(key)) return t[key];
      return () => { window.__writes.push(key); return Promise.resolve({ok: true}); };
    },
  });
  const collection = (p) => guarded(Object.assign(ref(p), {doc: (id) => guarded(ref(p + "/" + id)),
    where: () => collection(p), orderBy: () => collection(p), limit: () => collection(p)}));
  const db = guarded({doc: (p) => guarded(ref(p)), collection});
  window.__reemit = () => listeners.forEach((emit) => emit());
  window.claude = {use: async (n) => (n === "db" && deliver !== "nodb" ? db : null)};
})();
JS

cat > "$dir/collect.js" <<'JS'
(() => {
  const q = new URLSearchParams(location.search);
  const text = (n) => (n ? n.innerText.trim().replace(/\s*\n\s*/g, " | ") : null);
  const shown = (n) => !!n && !n.closest("[hidden]") && n.getClientRects().length > 0;
  const bySection = (title) => [...document.querySelectorAll("main section")].find((s) => s.querySelector("h2")?.textContent === title);
  const cs = (n, pseudo) => getComputedStyle(n, pseudo);
  function tokens() {
    const probe = document.createElement("div");
    document.body.append(probe);
    const out = {};
    for (const t of ["fg", "muted", "chip-bg", "chip-fg", "line", "accent", "accent-bg", "good", "good-bg", "warn", "warn-bg", "crit", "crit-bg"]) {
      probe.style.color = `var(--${t})`;
      out[t] = cs(probe).color;
    }
    probe.remove();
    return out;
  }
  function mapOf(section) {
    const svg = section.querySelector("svg");
    if (!svg) return null;
    const W = Number(svg.getAttribute("width")), H = Number(svg.getAttribute("height"));
    const nodes = [...svg.querySelectorAll("g")].filter((g) => g.querySelector("rect")).map((g) => {
      const texts = [...g.querySelectorAll("text")];
      const rect = g.querySelector("rect");
      const m = g.transform.baseVal.consolidate()?.matrix || {e: 0, f: 0};
      return {id: g.querySelector("title")?.textContent, lines: texts.map((t) => t.textContent), fill: cs(rect).fill, stroke: cs(rect).stroke,
        textFill: texts.map((t) => cs(t).fill), x: m.e + rect.x.baseVal.value, y: m.f + rect.y.baseVal.value,
        w: rect.width.baseVal.value, h: rect.height.baseVal.value,
        fits: texts.every((t) => t.x.baseVal[0].value + t.getComputedTextLength() <= rect.width.baseVal.value - 2),
        labelEnd: texts[0] ? texts[0].x.baseVal[0].value + texts[0].getComputedTextLength() : 0};
    });
    const xs = [...new Set(nodes.map((n) => n.x))].sort((a, b) => a - b);
    const at = (p, side) => nodes.find((n) => Math.abs((side === "out" ? n.x + n.w : n.x) - p.x) < 0.5 && p.y > n.y && p.y < n.y + n.h);
    const geometry = new Set();
    const edges = [...svg.querySelectorAll("path")].filter((p) => !p.closest("marker")).map((p) => {
      const len = p.getTotalLength();
      const start = p.getPointAtLength(0), end = p.getPointAtLength(len);
      const from = at(start, "out"), to = at(end, "in");
      const crosses = new Set();
      const pts = [];
      let outside = false;
      for (let i = 0; i <= 400; i++) {
        const pt = p.getPointAtLength((len * i) / 400);
        pts.push(pt);
        geometry.add(Math.round(pt.x) + "," + Math.round(pt.y));
        if (pt.x < -0.5 || pt.y < -0.5 || pt.x > W + 0.5 || pt.y > H + 0.5) outside = true;
        for (const n of nodes) {
          if (n === from || n === to) continue;
          if (pt.x > n.x + 1 && pt.x < n.x + n.w - 1 && pt.y > n.y + 1 && pt.y < n.y + n.h - 1) crosses.add(n.id);
        }
      }
      let run = null;
      for (let i = 0, j = 0; i < pts.length; i = j) {
        for (j = i + 1; j < pts.length && Math.abs(pts[j].y - pts[i].y) < 0.05; j++);
        const r = {y: pts[i].y, x1: pts[i].x, x2: pts[j - 1].x};
        if (!run || r.x2 - r.x1 > run.x2 - run.x1) run = r;
      }
      const dash = cs(p).strokeDasharray;
      const marker = (p.getAttribute("marker-end") || "").match(/^url\(#(.+)\)$/);
      return {from: from && from.id, to: to && to.id, dashed: dash !== "none" && dash !== "", crosses: [...crosses], outside, run,
        start: {x: start.x, y: start.y}, end: {x: end.x, y: end.y},
        arrow: !!marker && !!svg.querySelector(`marker[id="${CSS.escape(marker[1])}"] path`),
        skips: !!(from && to) && xs.indexOf(to.x) - xs.indexOf(from.x) > 1};
    });
    const box = svg.parentElement;
    return {W, H, viewBox: svg.getAttribute("viewBox"), nodes, edges, xs, geometry: [...geometry].sort().join(" "),
      overflowX: cs(box).overflowX, clientWidth: box.clientWidth, scrollWidth: box.scrollWidth,
      mainWidth: document.querySelector("main").clientWidth};
  }
  const cellText = (td) => (td.querySelector(":scope > .steps")
    ? [...td.children].filter((n) => !n.matches(".steps")).map(text).join(" | ") : text(td));
  function steppers(section) {
    const main = document.querySelector("main").getBoundingClientRect();
    return [...section.querySelectorAll("tbody tr")].filter((tr) => tr.querySelector(".steps")).map((tr) => {
      const box = tr.querySelector(".steps");
      const r = box.getBoundingClientRect(), cell = box.parentElement.getBoundingClientRect();
      const steps = [...box.children].map((n) => {
        const bar = cs(n, "::before");
        return {name: n.textContent, bar: bar.backgroundColor, opacity: bar.opacity, height: parseFloat(bar.height),
          weight: cs(n).fontWeight, color: cs(n).color, top: Math.round(n.getBoundingClientRect().top), right: n.getBoundingClientRect().right};
      });
      return {phase: text(tr.cells[0]), state: cellText(box.parentElement), hidden: box.getAttribute("aria-hidden"), shown: shown(box), steps,
        fits: r.left >= cell.left - 0.5 && r.right <= cell.right + 0.5 && r.right <= main.right + 0.5
          && steps.every((x) => x.right <= r.right + 0.5)};
    });
  }
  const chips = (root) => [...root.querySelectorAll(".chip")].filter(shown).map((c) =>
    ({text: c.textContent, bg: cs(c).backgroundColor, fg: cs(c).color, clipped: c.scrollWidth > c.clientWidth}));
  function depChips() {
    const box = document.querySelector("main").getBoundingClientRect();
    return [...document.querySelectorAll("main .deps .chip")].filter(shown).map((c) => {
      const r = c.getBoundingClientRect();
      const cell = c.closest("td").getBoundingClientRect();
      const wrap = c.closest(".table-wrap");
      const inPage = r.left >= box.left - 0.5 && r.right <= box.right + 0.5;
      return {text: c.textContent, clipped: c.scrollWidth > c.clientWidth,
        inside: r.left >= cell.left - 0.5 && r.right <= cell.right + 0.5 && (inPage || wrap.scrollWidth > wrap.clientWidth)};
    });
  }
  function brokenWords() {
    const broken = [];
    const walker = document.createTreeWalker(document.querySelector("main"), NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      if (!shown(node.parentElement) || node.parentElement.closest("svg")) continue;
      for (const m of node.data.matchAll(/\S+/g)) {
        if (m[0].length > 16) continue;
        const range = document.createRange();
        range.setStart(node, m.index);
        range.setEnd(node, m.index + m[0].length);
        if (new Set([...range.getClientRects()].filter((r) => r.width > 0).map((r) => Math.round(r.top))).size < 2) continue;
        const tops = [...m[0]].map((_, k) => {
          const one = document.createRange();
          one.setStart(node, m.index + k);
          one.setEnd(node, m.index + k + 1);
          return Math.round(one.getBoundingClientRect().top);
        });
        const inWord = (k) => /[\p{L}\p{N}]/u.test(m[0][k - 1]) && /[\p{L}\p{N}]/u.test(m[0][k]);
        if (tops.some((top, k) => k > 0 && top !== tops[k - 1] && inWord(k))) broken.push(m[0]);
      }
    }
    return broken;
  }
  const LONG_WORD = "0123456789".repeat(20);
  function longWordLines() {
    const walker = document.createTreeWalker(document.querySelector("main"), NodeFilter.SHOW_TEXT);
    for (let node = walker.nextNode(); node; node = walker.nextNode()) {
      const at = node.data.indexOf(LONG_WORD);
      if (at === -1 || !shown(node.parentElement)) continue;
      const range = document.createRange();
      range.setStart(node, at);
      range.setEnd(node, at + LONG_WORD.length);
      return new Set([...range.getClientRects()].filter((r) => r.width > 0).map((r) => Math.round(r.top))).size;
    }
    return 0;
  }
  const outside = (s) => {
    const box = document.querySelector("main").getBoundingClientRect();
    return [...s.querySelectorAll("*")].filter((n) => shown(n) && !n.closest(".table-wrap, .map")).filter((n) => {
      const r = n.getBoundingClientRect();
      return r.left < box.left - 0.5 || r.right > box.right + 0.5;
    }).length;
  };
  const scroller = (n, keep) => n && {left: n.scrollLeft, overflow: n.scrollWidth - n.clientWidth, replaced: n !== keep};
  function snapshot() {
    const root = document.documentElement;
    const noHorizontalScroll = root.scrollWidth <= root.clientWidth;
    const kept = window.__kept || {};
    const sections = [...document.querySelectorAll("main section")].map((s) => ({
      title: s.querySelector("h2") && s.querySelector("h2").textContent,
      count: text(s.querySelector("h2 + *")),
      shown: shown(s),
      text: text(s),
      items: [...s.querySelectorAll("ul > li, ol > li")].map(text),
      links: [...s.querySelectorAll("a")].map((a) => [a.textContent, a.getAttribute("href")]),
      outside: outside(s),
      rows: [...s.querySelectorAll("tbody tr")].map((tr) => [...tr.cells].map(cellText)),
      steppers: steppers(s),
      times: [...s.querySelectorAll("time")].map((t) => t.getAttribute("datetime")),
      chips: chips(s),
      tables: [...s.querySelectorAll("table")].map((t) => ({head: [...t.querySelectorAll("th")].map((th) => th.textContent),
        headShown: shown(t.tHead), labels: [...(t.tBodies[0]?.rows[0]?.cells || [])].map((td) => cs(td, "::before").content)})),
      mapHeading: [...s.querySelectorAll("h3")].map(text),
      levels: [...s.querySelectorAll("h1, h2, h3, h4, h5, h6")].map((h) => h.tagName),
      groups: [...s.querySelectorAll(":scope > ul")].map((ul) => ({
        heading: ul.previousElementSibling?.tagName === "H3" ? text(ul.previousElementSibling) : null,
        items: [...ul.children].map(text), prs: [...ul.children].map((li) => li.dataset.pr ?? null)})),
      map: mapOf(s),
    }));
    const focused = document.activeElement && document.activeElement !== document.body ? document.activeElement : null;
    return {
      T0: window.__T0,
      width: root.clientWidth,
      noHorizontalScroll,
      htmlTitles: [...document.body.getElementsByTagName("title")].filter((t) => t.namespaceURI === "http://www.w3.org/1999/xhtml").length,
      title: document.title,
      h1: text(document.querySelector("h1")),
      metaLine: text(document.querySelector("header h1 + *")),
      headerLinks: [...document.querySelectorAll("header a")].map((a) => a.href),
      banner: [...document.querySelectorAll("header *")].filter((n) => shown(n) && /ticked|tick yet/.test(n.textContent) && !n.children.length).map(text),
      notices: [...document.querySelectorAll("body *")].filter((n) => shown(n) && !n.closest("main") && !n.closest("header") && n.children.length === 0 && n.textContent.trim()).map(text),
      sections,
      headerChips: chips(document.querySelector("header")),
      afk: [...document.querySelectorAll("header *")].filter((n) => shown(n) && /^AFK mode/.test(n.textContent))
        .map((n) => ({text: text(n), bg: cs(n).backgroundColor, fg: cs(n).color})),
      longWordLines: longWordLines(),
      injected: document.querySelectorAll("b, img, main script, header script, a:not([href^='https://'])").length,
      links: [...document.querySelectorAll("a")].map((a) => a.getAttribute("href")),
      tokens: tokens(),
      depChips: depChips(),
      fg: cs(document.body).color,
      bg: cs(document.body).backgroundColor,
      dark: matchMedia("(prefers-color-scheme: dark)").matches,
      broken: q.get("words") ? brokenWords() : [],
      writes: window.__writes.slice(),
      subs: window.__subs.slice(),
      scrollY: window.scrollY,
      focus: focused && {section: focused.closest("section")?.querySelector("h2")?.textContent, text: text(focused), replaced: focused !== kept.focused},
      scrollers: {
        map: scroller(bySection("Phases")?.querySelector("svg")?.parentElement, kept.map),
        prs: scroller(bySection("Pull requests")?.querySelector("table")?.parentElement, kept.prs),
        phases: scroller(bySection("Phases")?.querySelector("table")?.parentElement, kept.phases),
      },
    };
  }
  const times = (q.get("at") || "1500").split(",").map(Number);
  const out = {};
  times.forEach((t) => setTimeout(() => { out[t] = snapshot(); }, t));
  const last = times[times.length - 1];
  const mode = q.get("interact");
  const send = (t) => setTimeout(() => parent.postMessage(JSON.stringify(out), "*"), t);
  if (!mode) {
    send(last + 50);
    return;
  }
  setTimeout(() => {
    const map = bySection("Phases").querySelector("svg").parentElement;
    if (mode === "scroll") {
      document.head.append(Object.assign(document.createElement("style"), {textContent: "main table { min-width: 1200px; }"}));
      const [prs, phases] = ["Pull requests", "Phases"].map((t) => bySection(t).querySelector("table").parentElement);
      prs.scrollLeft = prs.scrollWidth;
      phases.scrollLeft = 37;
      map.scrollLeft = map.scrollWidth;
      window.__kept = {prs, phases, map};
    } else {
      [...bySection("Ready for your review").querySelectorAll("a")].find((a) => a.textContent === "octo-org/api#21").focus();
      map.scrollLeft = 80;
      window.scrollTo(0, document.documentElement.scrollHeight);
      window.__kept = {focused: document.activeElement, map};
    }
    out.before = snapshot();
    window.__reemit();
  }, last + 100);
  setTimeout(() => { out.after = snapshot(); }, last + 600);
  setTimeout(() => { out.later = snapshot(); }, 31000);
  send(31100);
})();
JS

cat > "$dir/frame.html" <<'HTML'
<!doctype html><html><body style="margin:0"><script>
const q = new URLSearchParams(location.search);
const f = document.createElement("iframe");
f.style.cssText = "border:0;height:" + (q.get("h") || 1400) + "px;width:" + (q.get("w") || 400) + "px";
f.src = "harness.html" + location.search;
addEventListener("message", (e) => { document.body.dataset.result = e.data; });
document.body.append(f);
</script></body></html>
HTML

{
  printf '<!doctype html><html><head><meta charset=utf8><meta name=viewport content="width=device-width,initial-scale=1,viewport-fit=cover"><style>:root{padding-top:env(safe-area-inset-top);padding-bottom:env(safe-area-inset-bottom)}body{margin:0}img{max-width:100%%}[hidden]{display:none!important}</style>'
  printf '<script>'; cat "$dir/stub.js"; printf '</script></head><body>'
  cat "$template"
  printf '<script>'; cat "$dir/collect.js"; printf '</script></body></html>'
} > "$dir/harness.html"

n=0
stop=""
while read -r budget flags scenario; do
  n=$((n + 1))
  echo "== $scenario"
  if [ -n "$stop" ]; then echo "-- skipped: $stop"; continue; fi
  [ "$flags" = - ] && flags=""
  for attempt in 1 2; do
    profile="$dir/p$n-$attempt"
    code=0
    TZ=UTC bounded "$chrome" --headless --disable-gpu --hide-scrollbars --host-resolver-rules="MAP * ~NOTFOUND" \
      --user-data-dir="$profile" $flags --window-size=1100,1500 \
      --virtual-time-budget="$budget" --dump-dom "file://$dir/frame.html?$scenario" < /dev/null > "$dir/dom" 2>/dev/null || code=$?
    pkill -KILL -f "user-data-dir=$profile( |$)" 2>/dev/null || true
    [ "$code" -eq 124 ] || [ "$code" -eq 137 ] || break
  done
  cat "$dir/dom"
  echo
  echo "-- exit $code"
  if [ "$code" -eq 124 ] || [ "$code" -eq 137 ]; then stop="Chrome timed out twice after $limit s in $scenario"; fi
done > "$dir/out.txt" <<'LIST'
5000 - theme=light
5000 - theme=dark&w=320
5000 --blink-settings=preferredColorScheme=0 theme=os&w=601
5000 - theme=light&w=700
5000 - theme=light&w=1000&words=1
5000 - theme=dark&w=1000&words=1
5000 - theme=light&freeze=1&tickms=2400000
5000 - theme=light&freeze=1&tickms=2400001
5000 - theme=light&freeze=1&stale=60&tickms=3600000
5000 - theme=light&freeze=1&stale=60&tickms=3600001
35000 - theme=light&tickms=2380000&at=1500,29900,30100
65000 - theme=light&stale=10&tickms=555000&at=1500,59900,60100
5000 - theme=light&freeze=1&stale=10&tick=11
5000 - theme=dark&hostile=1
5000 - theme=light&afk=full
5000 - theme=dark&afk=notify&w=320
5000 - theme=light&afk=bad
5000 - theme=light&afk=null
5000 - theme=dark&tick=bad
5000 - theme=light&tick=41&tick2=5&at=100,1500
5000 - theme=light&tick=5&tick2=41&at=100,1500
20000 - theme=light&deliver=cached&tick=180&at=5000,12000
20000 - theme=dark&deliver=live-cached&tick=41&at=5000,12000
5000 - theme=light&deliver=live-cached&tick=41&ctick=5
5000 - theme=light&deliver=live-cached&tick=5&ctick=41
5000 - theme=light&deliver=live-cached-error&error=meta&tick=41
5000 - theme=light&deliver=error-after&error=meta&tick=41
5000 - theme=light&deliver=error-before&error=meta
5000 - theme=light&deliver=nodb
20000 - theme=light&deliver=silent&at=9900,10100
20000 - theme=light&deliver=late&at=9900,10500,12500
5000 - theme=light&deliver=error-before&error=prs
5000 - theme=light&deliver=error-before&error=needs,recent,phases
5000 - theme=light&deliver=error-after&error=needs,recent,phases,prs
5000 - theme=light&fixture=empty&swap=full&at=100,1500
5000 - theme=dark&fixture=full&swap=empty&at=100,1500
35000 - theme=light&h=700&fixture=stacks&interact=focus
35000 - theme=light&w=700&interact=scroll
5000 - theme=light&fixture=empty
5000 - theme=light&fixture=review
5000 - theme=light&fixture=stacks
5000 - theme=light&fixture=loose
5000 - theme=dark&fixture=stacks&w=320
5000 - theme=dark&fixture=missing
5000 - theme=light&fixture=cycle
5000 - theme=light&fixture=flat
5000 - theme=light&fixture=unreadable
5000 - theme=light&fixture=unreadable&w=601
5000 - theme=dark&fixture=unreadable&w=1000
5000 - theme=light&fixture=lanes-a
5000 - theme=light&fixture=lanes-b
5000 - theme=light&fixture=share
5000 --blink-settings=preferredColorScheme=0 theme=os&fixture=share&w=1000
5000 - theme=dark&fixture=long
5000 - theme=light&fixture=long&w=320
5000 - theme=light&fixture=long&w=1000
LIST

cat > "$dir/check.py" <<'PY'
import html, json, re, sys
from datetime import datetime, timezone

HEADINGS = ["Decisions", "Gates", "Permission prompts", "Ready for your review", "Phases", "Pull requests", "Recent changes", "Heartbeat"]
SOURCES = ["board/meta", "board/recent", "gates", "needs", "phases", "prs"]
REPO, API, WEB = "octo-org/api", "octo-org/api#", "octo-org/web#"
DECISIONS = [
    "AFK decision | board | waiting 40 min | AFK-1 | Name the board's section Decisions. | Chose Decisions. Reason: "
    + "0123456789" * 20 + " | In " + API + "12",
    "AFK decision | two-way | launcher | waiting 30 min | AFK-2 | Keep the launcher's retry at three attempts. | "
    "Chose three attempts <b>not bold</b><img src=x> because the reviews passed with three. | In " + API + "11, " + API + "100, " + API + "77",
    'decision | one-way | default-stack | waiting 23 min | Approve the tag <a href="javascript:alert(2)">now</a>',
    "decision | two-way | phase-handbooks | waiting 10 min | alpha-r1 | Choose the handbook layout. | "
    "Options: one page per phase, or one page for all. | Recommendation: one page per phase.",
    "handover | board | waiting 1 h 0 min | Hand the board session over.",
    "restack | launcher | waiting 50 min | Restack launcher onto the merged foundation."]
DECISION_LINKS = [[API + "12", "https://example.com/pull/12"], [API + "11", "https://example.com/pull/11"]]
PROMPTS = [
    "prompt | launcher | waiting 15 min | Allow the launcher to run tmux. | pane %12",
    "prompt | board | waiting 4 min | A permission prompt waits in the session. | pane %" + "1234567890" * 6]
AFK = {
    "full": "AFK mode since 31 Jan 2026, 06:05 · back about 31 Jan 2026, 12:05"
            " · up to 2 sessions · 3 failed rounds per gate · no push notifications",
    "notify": "AFK mode since 31 Jan 2026, 06:05 · up to 1 session · 1 failed round per gate · push notifications on",
    "bad": "AFK mode"}
REVIEW = [API + "12 | Pull request B | launcher | pending | Up to date"]


def group(heading, *prs):
    return {"heading": heading, "items": [text for _, text in prs], "prs": [pr for pr, _ in prs]}


def ready(number, checks, update, *notes, repo=API, phase="alpha"):
    item = f"{repo}{number} | Review fixture {number} | {phase} | {checks} | {update}" + "".join(" | " + n for n in notes)
    return f"{repo}{number}", item


REVIEW_GROUPS = [group("Stack of 4, 1 ready", (API + "12", REVIEW[0]))]
PRS = [
    [API + "9", "Merged groundwork", "foundation", "merged", "passing", "main", "none", ""],
    [API + "11", "Pull request A", "launcher", "draft", "passing", "placeholder-feature-orchestrator", API + "12", "Needs update"],
    [API + "12", "Pull request B", "launcher", "draft", "pending", "main", "none", "Up to date"],
    [API + "13", "Pull request C <b>not bold</b><img src=x>", "board", "draft", "failing", "main",
     f"{API}11, {API}12, {API}100, {API}9", "Up to date"],
    [API + "100", "Ready for a human", "foundation", "open", "none", "main", API + "9", "Needs update"]]
REVIEW_FIXTURE_GROUPS = [
    group("Stack of 2", ready(31, "passing", "Up to date", "after " + API + "32"), ready(32, "pending", "Up to date", "after " + API + "31")),
    group("Not stacked", ready(34, "passing", "Up to date"), ready(36, "passing", "Up to date"), ready(39, "none", "Up to date"),
          ready(30, "none", "Up to date"))]
PRS_FIXTURE = [[f"{API}{n}", f"Review fixture {n}", "alpha", state, checks, "main", deps, update] for n, state, checks, deps, update in [
    (30, "draft", "none", "none", "Up to date"), (31, "draft", "passing", API + "32", "Up to date"), (32, "draft", "pending", API + "31", "Up to date"),
    (33, "draft", "failing", API + "35", "Up to date"), (34, "draft", "passing", "none", "Up to date"), (35, "closed", "none", "none", "Up to date"),
    (36, "draft", "passing", "none", "Up to date"), (37, "draft", "passing", "none", ""), (38, "open", "pending", "none", "Needs update"),
    (39, "open", "none", "none", "Up to date"), (40, "draft", "passing", "none", "")]]
STACKS_GROUPS = [
    group("Stack of 3, 2 ready", ready(31, "passing", "Up to date"), ready(33, "passing", "Up to date", "after " + API + "32")),
    group("Stack of 3", ready(21, "passing", "Up to date"), ready(22, "passing", "Up to date", "after " + API + "21"),
          ready(7, "pending", "Up to date", "after " + API + "22", repo=WEB)),
    group("Not stacked", ready(41, "none", "Up to date"), ready(45, "passing", "Up to date", "merge after " + WEB + "7"),
          ready(46, "passing", "Up to date"), ready(42, "passing", "Up to date"))]
MIDDLE = ["launcher", "board", "orchestrator-handbook", "phase-handbooks", "pr-handbook", "spec-planner-handbooks"]
PHASES = [
    ["board", REPO, "Verify", "session live", "nothing", "foundation (merged)", "live", "20 min ago"],
    ["default-stack", REPO, "Spec", "blocked", "nothing", " | ".join(p + " (done)" for p in ["foundation"] + MIDDLE), "not live", "1 h 30 min ago"],
    ["foundation", REPO, "PR", "session closed", "nothing", "none", "not live", "2 h 0 min ago"],
    ["launcher", REPO, "Implement", "session live", "nothing", "foundation (merged)", "live in pane %12", "3 min ago"],
    ["orchestrator-handbook", REPO, "Review", "queued to start", "nothing", "foundation (merged)", "not live", "30 min ago"],
    ["phase-handbooks", REPO, "Spec", "blocked", "a decision on the handbook layout", "foundation (merged)", "not live", "45 min ago"],
    ["pr-handbook", REPO, "Plan", "queued to start", "nothing", "foundation (merged)", "not live", "50 min ago"],
    ["spec-planner-handbooks", REPO, "Done", "session closed", "nothing", "foundation (merged)", "not live", "4 h 0 min ago"]]
PHASE_AGES = [20, 90, 120, 3, 30, 45, 50, 240]
RECENT = ["p01 | → Implement"] + [f"p{i:02d} | Plan → Implement" for i in range(2, 21)]
RECENT_AGES = [0, 10, 5] + [i * 5 for i in range(3, 20)]
PR_COLS = ["Pull request", "Title", "Phase", "State", "Checks", "Base", "Depends on", "Update"]
PHASE_COLS = ["Phase", "Repository", "State", "Scheduling", "Waits for", "Depends on", "Session", "Last change"]
EMPTIES = ["No decisions wait for you.", "No gate is open.", "No session waits on a permission prompt.", "No pull requests are ready for your review.",
           "No phases yet. The orchestrator adds them once the feature plan exists.", "No pull requests yet.", "No state changes yet.", "No tick recorded yet."]
STOPPED = "This section stopped updating (permission-denied). Reload the page to try again."
NODB = "This board reads its data from the page's database, which this view cannot open. Open the board in Claude."
SLOW = "The board's data can't be reached yet. What is shown may be out of date."
NO_TICK = "The orchestrator has not recorded a readable tick yet."
LEGEND = ("Solid line: needed merged into the orchestrator branch. "
          "Dashed line: needed with every pull request merged into the default branch.")
CYCLE = "The phases depend on each other in a cycle: alpha, beta. Fix depends_on in the feature plan."
LONG = "orchestrator-handbook-and-phase-handboo"
def STALE(n): return f"The orchestrator has not ticked for {n} minutes."

TONES = {
    "plain": ["decision", "prompt", "restack", "handover", "two-way", "draft", "open", "closed", "none", "Spec", "Plan",
              "session live", "session closed", "queued to start"],
    "accent": ["Implement", "AFK decision"], "warn": ["Verify", "Review", "pending", "Needs update", "blocked"],
    "good": ["PR", "Done", "merged", "passing", "Up to date", "Fresh"], "crit": ["one-way", "failing", "Stale"]}
TONE_OF = {text: tone for tone, texts in TONES.items() for text in texts}
CHIP_TOKENS = {"plain": ("chip-bg", "chip-fg"), "accent": ("accent-bg", "accent"), "warn": ("warn-bg", "warn"),
               "good": ("good-bg", "good"), "crit": ("crit-bg", "crit")}
NODE_TOKENS = {"plain": ("chip-bg", "line"), "accent": ("accent-bg", "accent"), "warn": ("warn-bg", "warn"),
               "good": ("good-bg", "good"), "crit": ("crit-bg", "crit")}

STATES = ["Spec", "Plan", "Implement", "Verify", "Review", "PR", "Done"]


def stepper_ok(c, s):
    t = s["tokens"]
    rows = sec(s, "Phases")["rows"]
    c("Phases: every row has a stepper", len(sec(s, "Phases")["steppers"]) == len(rows))
    for st in sec(s, "Phases")["steppers"]:
        at = STATES.index(st["state"]) if st["state"] in STATES else -1
        p = st["phase"][:20]
        c(f"stepper {p}: the seven states in order, shown, hidden from screen readers, one line inside its cell",
          [x["name"] for x in st["steps"]] == STATES and st["shown"] and st["hidden"] == "true" and st["fits"]
          and len({x["top"] for x in st["steps"]}) == 1 and all(x["height"] > 0 for x in st["steps"]))
        for i, x in enumerate(st["steps"]):
            kind = "current" if i == at else "passed" if i < at else "later"
            bar = (t["accent"], "0.55") if kind == "passed" else (t["accent"], "1") if kind == "current" else (t["line"], "1")
            label = x["weight"] == "600" and x["color"] == t["fg"] if kind == "current" else x["weight"] != "600" and x["color"] != t["fg"]
            c(f"stepper {p}: {x['name']} is {kind}", (x["bar"], x["opacity"]) == bar and label)


def tone(label):
    return "crit" if label.startswith("unknown") else TONE_OF.get(label)

def edges(pairs, dashed=()):
    return {(a, b, (a, b) in dashed) for a, b in pairs}

PLAN = "Plan"
MAPS = {
    "full": {"columns": [["foundation"], sorted(MIDDLE), ["default-stack"]], "lanes": 1,
             "edges": edges([("foundation", p) for p in MIDDLE] + [(p, "default-stack") for p in ["foundation"] + MIDDLE],
                            [(p, "default-stack") for p in ["foundation"] + MIDDLE]),
             "states": {r[0]: r[2] for r in PHASES}},
    "lanes-a": {"columns": [["a1", "a2"], ["b1", "b2"], ["c1", "c2"]], "lanes": 2,
                "edges": edges([("a1", "b1"), ("a2", "b2"), ("b1", "c1"), ("b2", "c2"), ("a1", "c1"), ("a2", "c2")])},
    "lanes-b": {"columns": [["a1", "a2"], ["b1", "b2"], ["c1", "c2"]], "lanes": 2,
                "edges": edges([("a1", "b1"), ("a2", "b2"), ("b1", "c1"), ("b2", "c2"), ("a2", "c1"), ("a1", "c2")])},
    "share": {"columns": [["a"], ["b"], ["c"], ["d"]], "lanes": 3,
              "edges": edges([("a", "b"), ("b", "c"), ("c", "d"), ("a", "c"), ("a", "d"), ("b", "d")], [("a", "c"), ("b", "d")]),
              "states": {"a": "Done", "b": "PR", "c": "Implement", "d": "Verify"}},
    "long": {"columns": [[LONG + "a"], [LONG + "b", "spec-planner-handbooks"], [LONG + "cd"]], "lanes": 0,
             "edges": edges([(LONG + "a", LONG + "b"), (LONG + "a", "spec-planner-handbooks"), (LONG + "b", LONG + "cd")],
                            [(LONG + "a", "spec-planner-handbooks")]),
             "states": {LONG + "a": PLAN, LONG + "b": "Review", "spec-planner-handbooks": "Done", LONG + "cd": "Implement"}},
    "missing": {"columns": [["<b>ghost</b>", "ghost"], ["alpha"]], "lanes": 0,
                "edges": edges([("ghost", "alpha"), ("<b>ghost</b>", "alpha")], [("<b>ghost</b>", "alpha")]),
                "states": {"alpha": "unknown: Shipping", "ghost": "unknown", "<b>ghost</b>": "unknown"}},
    "unreadable": {"columns": [["alpha", "beta"], ["gamma"]], "lanes": 0, "edges": edges([("alpha", "gamma")])},
}
MAPS["stacks"] = MAPS["full"]
NODE_W, NODE_H, COL_GAP, ROW_GAP, PAD, LANE = 168, 44, 56, 12, 12, 24


def local(t0, ms):
    d = datetime.fromtimestamp((t0 - ms) // 1000, timezone.utc)
    return f"{d.day} {d:%b %Y, %H:%M}"


def iso(t0, ms):
    d = datetime.fromtimestamp((t0 - ms) // 1000, timezone.utc)
    return d.strftime("%Y-%m-%dT%H:%M:%S.") + f"{(t0 - ms) % 1000:03d}Z"


def contrast(a, b):
    def lum(rgb):
        c = [int(v) / 255 for v in re.findall(r"[\d.]+", rgb)[:3]]
        c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    hi, lo = sorted((lum(a), lum(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def sec(snap, title):
    missing = {"title": title, "count": None, "shown": False, "text": "", "items": [], "links": [], "outside": 0, "rows": [], "times": [], "chips": [],
               "tables": [], "mapHeading": [], "levels": [], "groups": [], "map": None, "steppers": []}
    return next((s for s in snap["sections"] if s["title"] == title), missing)


def near(a, b):
    return abs(a - b) < 0.01


def map_layout(c, m, spec):
    columns = spec["columns"]
    ids = {i for col in columns for i in col}
    nodes = {n["id"]: n for n in m["nodes"]}
    c("map: one node per phase and per missing id", set(nodes) == ids and len(m["nodes"]) == len(ids))
    if set(nodes) != ids:
        return
    W = m["nodes"][0]["w"]
    longest = max(len(i) for i in ids)
    c("map: nodes 44 high, one width, at least 168", all(n["w"] == W and n["h"] == NODE_H for n in m["nodes"]) and W >= NODE_W
      and (W == NODE_W or longest > 20))
    c("map: a grown node ends at most 20 units past its longest label", W == NODE_W or W - max(n["labelEnd"] for n in m["nodes"]) <= 20)
    lanes = spec["lanes"]
    top = PAD + LANE * lanes
    heights = [len(col) * NODE_H + (len(col) - 1) * ROW_GAP for col in columns]
    tallest = max(heights)
    for ci, col in enumerate(columns):
        for i, nid in enumerate(col):
            n = nodes[nid]
            c(f"map: {nid} in column {ci}, row {i}, column centred", near(n["x"], PAD + ci * (W + COL_GAP))
              and near(n["y"], top + (tallest - heights[ci]) / 2 + i * (NODE_H + ROW_GAP)))
    width, height = 2 * PAD + len(columns) * W + (len(columns) - 1) * COL_GAP, top + tallest + PAD
    c("map: SVG sized to its layout", near(m["W"], width) and near(m["H"], height)
      and m["viewBox"] == f"0 0 {m['W']:g} {m['H']:g}")
    found = {(e["from"], e["to"], e["dashed"]) for e in m["edges"]}
    c("map: every edge between its ends, dashed exactly when until is done", found == spec["edges"] and len(m["edges"]) == len(spec["edges"]))
    c("map: every edge has an arrowhead and stays inside the SVG", all(e["arrow"] and not e["outside"] for e in m["edges"]))
    c("map: no edge crosses another node", all(not e["crosses"] for e in m["edges"]))
    c("map: edges leave from the source's right middle", all(e["from"] and near(e["start"]["x"], nodes[e["from"]]["x"] + W)
      and near(e["start"]["y"], nodes[e["from"]]["y"] + NODE_H / 2) for e in m["edges"]))
    ends = {}
    for e in m["edges"]:
        ends.setdefault(e["to"], []).append(e["end"]["y"])
    c("map: edges into one node arrive at distinct points on its left side", all(
        e["to"] and near(e["end"]["x"], nodes[e["to"]]["x"]) for e in m["edges"])
      and all(len({round(y, 1) for y in ys}) == len(ys) for ys in ends.values()))
    skips = [e for e in m["edges"] if e["skips"]]
    lane_ys = sorted(e["run"]["y"] for e in skips)
    c(f"map: {lanes} skipping edges, each on its own 24-unit lane above every node",
      len(skips) == lanes and all(abs(y - (PAD + LANE * (k + 0.5))) < 0.25 for k, y in enumerate(lane_ys))
      and all(e["run"]["x2"] - e["run"]["x1"] > 20 for e in skips))
    expected_states = spec.get("states", {})
    tokens = m["tokens"]
    for nid, n in nodes.items():
        state = expected_states.get(nid, PLAN)
        label = nid if len(nid) <= 40 else nid[:39] + "…"
        c(f"map: {nid[:20]} labelled, cut above 40 characters, with its state", n["lines"] == [label, state[:23] + "…" if len(state) > 24 else state])
        fill, stroke = NODE_TOKENS[tone(state)]
        c(f"map: {nid[:20]} coloured for {state}", n["fill"] == tokens[fill] and n["stroke"] == tokens[stroke])
        c(f"map: {nid[:20]} label fits and reads on its fill", n["fits"] and contrast(n["textFill"][0], n["fill"]) >= 4.5
          and contrast(n["textFill"][1], n["fill"]) >= 3)


def map_box(c, s, m):
    c("map: scrolls inside its own box", m["overflowX"] in ("auto", "scroll") and m["clientWidth"] <= m["mainWidth"]
      and m["scrollWidth"] == max(round(m["W"]), m["clientWidth"]))
    phases = sec(s, "Phases")
    c("map: heading and legend", phases["mapHeading"] == ["Dependency map"] and LEGEND in phases["text"])


def chips_ok(c, s, chips):
    t = s["tokens"]
    for chip in chips:
        kind = tone(chip["text"])
        c(f"chip {chip['text'][:30]!r} has a known tone", kind is not None)
        if kind:
            bg, fg = CHIP_TOKENS[kind]
            c(f"chip {chip['text'][:30]!r} is {kind}", chip["bg"] == t[bg] and chip["fg"] == t[fg])


def common(c, snap, q):
    c("the page never writes", snap["writes"] == [])
    c("one subscription per source, never renewed", sorted(snap["subs"]) == ([] if q.get("deliver") == "nodb" else SOURCES))
    c("eight headings in order", [x["title"] for x in snap["sections"]] == HEADINGS)
    c("no <title> element", snap["htmlTitles"] == 0)
    c("frame at the asked width with no horizontal page scroll", snap["width"] == int(q.get("w", 400)) and snap["noHorizontalScroll"])
    c("unknown dependency chips wrap inside their cells, and inside the page unless their table scrolls in its own box", all(not d["clipped"] and d["inside"] for d in snap["depChips"]))
    c("no data becomes markup or an unsafe link", snap["injected"] == 0 and all(h.startswith("https://") for h in snap["links"]))
    chips_ok(c, snap, [ch for x in snap["sections"] for ch in x["chips"]] + snap["headerChips"])
    stepper_ok(c, snap)
    for x in snap["sections"]:
        for t in x["tables"]:
            cols = PR_COLS if x["title"] == "Pull requests" else PHASE_COLS
            if snap["width"] <= 600:
                c(f"{x['title']}: phone rows name their columns", not t["headShown"] and t["labels"] == [json.dumps(col) for col in cols])
            else:
                c(f"{x['title']}: table header", t["headShown"] and t["head"] == cols)
    m = sec(snap, "Phases")["map"]
    if m:
        m["tokens"] = snap["tokens"]
        spec = MAPS.get(q.get("fixture", "full"))
        if spec:
            map_layout(c, m, spec)
        map_box(c, snap, m)
    if q.get("theme") in ("dark", "os"):
        c("dark theme: dark ground, light text", snap["dark"] and snap["bg"] == "rgb(16, 20, 27)" and contrast(snap["fg"], snap["bg"]) >= 7)
    if q.get("theme") == "light":
        c("light theme: light ground, dark text", snap["bg"] == "rgb(245, 247, 250)" and contrast(snap["fg"], snap["bg"]) >= 7)


def full_content(c, s):
    t0 = s["T0"]
    c("header names the feature, both branches and the architecture page", s["h1"] == "placeholder-feature"
      and s["title"] == "placeholder-feature status board" and s["headerLinks"] == ["https://example.com/architecture"]
      and s["metaLine"] == "orchestrator placeholder_feature_orchestrator_with_a_long_unbroken_branch_name | octo-org/api default main | Architecture")
    c("Decisions: AFK decisions, then decisions, then unknown kinds, oldest first", sec(s, "Decisions")["items"] == DECISIONS)
    c("Decisions: count, and pull requests linked only to an https document", sec(s, "Decisions")["count"] == "6"
      and sec(s, "Decisions")["links"] == DECISION_LINKS)
    c("Permission prompts: only prompts, oldest first, with count", sec(s, "Permission prompts")["items"] == PROMPTS
      and sec(s, "Permission prompts")["count"] == "2")
    c("Decisions: the long detail wraps inside the page", s["longWordLines"] >= 2
      and sec(s, "Decisions")["outside"] == 0 and sec(s, "Permission prompts")["outside"] == 0)
    c("Ready for your review: only the up-to-date pull request with no failing checks, under its stack's heading",
      sec(s, "Ready for your review")["groups"] == REVIEW_GROUPS and sec(s, "Ready for your review")["count"] == "1")
    c("Pull requests: every row, ordered by number", sec(s, "Pull requests")["rows"] == PRS and sec(s, "Pull requests")["count"] == "5")
    c("Pull requests: a null needs_update shows no update chip", sec(s, "Pull requests")["rows"][0][:1] == [API + "9"]
      and sec(s, "Pull requests")["rows"][0][7] == "")
    phases = sec(s, "Phases")
    c("Phases: every row with scheduling labels and Depends on", phases["rows"] == PHASES and phases["count"] == "8")
    c("Phases: each last change dated", phases["times"] == [iso(t0, a * 60000) for a in PHASE_AGES])
    board = next((x for x in phases["steppers"] if x["phase"] == "board"), None)
    c("Phases: board's stepper has Spec, Plan and Implement passed, Verify current, Review, PR and Done later",
      board is not None and board["state"] == "Verify" and [x["opacity"] for x in board["steps"]] == ["0.55"] * 3 + ["1"] * 4
      and [x["weight"] == "600" for x in board["steps"]] == [False, False, False, True, False, False, False])
    recent = sec(s, "Recent changes")
    c("Recent changes: first 20 in stored order, each at its UTC time", recent["items"] == [local(t0, a * 60000) + " | " + r
      for a, r in zip(RECENT_AGES, RECENT)] and recent["count"] == "20")
    c("Recent changes: each time dated", recent["times"] == [iso(t0, a * 60000) for a in RECENT_AGES])


def age_text(minutes):
    return f"{minutes} min ago" if minutes < 60 else f"{minutes // 60} h {minutes % 60} min ago"


def heartbeat(c, s, label, tick_ms, verdict, age_ms=None):
    hb = sec(s, "Heartbeat")
    chips = {"stale": ["Stale"], "fresh": ["Fresh"], None: []}[verdict]
    ok = [x["text"] for x in hb["chips"]] == chips and hb["times"] == [iso(s["T0"], tick_ms)] and f"last tick {local(s['T0'], tick_ms)} | " in hb["text"]
    if age_ms is None:
        ok = ok and (s["banner"] == [] if verdict != "stale" else len(s["banner"]) == 1)
    else:
        minutes = age_ms // 60000
        ok = ok and s["banner"] == ([STALE(minutes)] if verdict == "stale" else []) and hb["text"].endswith(age_text(minutes))
    c(f"{label}: {verdict or 'no verdict'}", ok)


def check(name, r):
    failures = []
    def c(label, ok):
        if not ok:
            failures.append(label)
    q = dict(p.split("=", 1) for p in name.split("&"))
    snaps = [r[k] for k in sorted((k for k in r if k.isdigit()), key=int)]
    s = snaps[-1]
    for snap in snaps + [r[k] for k in ("before", "after", "later") if k in r]:
        common(c, snap, q)
        want = AFK.get(q.get("afk"))
        c("AFK notice exactly when afk is an object", [x["text"] for x in snap["afk"]] == ([want] if want else []))
        c("AFK notice in the notice style, not the banner's", all(x["bg"] == snap["tokens"]["warn-bg"] and x["fg"] == snap["tokens"]["warn"]
          for x in snap["afk"]))
    deliver = q.get("deliver", "live")
    fixture = q.get("fixture", "full")
    tick_ms = int(q["tickms"]) if "tickms" in q else round(float(q.get("tick", 5)) * 60000) if q.get("tick") != "bad" else None
    limit = float(q.get("stale", 40)) * 60000
    plain_live = deliver == "live" and fixture == "full" and "swap" not in q and "tick2" not in q and "hostile" not in q
    if plain_live and tick_ms is not None:
        full_content(c, snaps[0])
        c("no notice once every source is live", s["notices"] == [])
        if "at" not in q:
            heartbeat(c, s, "heartbeat", tick_ms, "stale" if tick_ms > limit else "fresh", tick_ms)
    if deliver in ("cached", "live-cached"):
        full_content(c, snaps[0])
    if "hostile" in q:
        c("markup in feature stays text and a javascript: architecture URL is no link", s["h1"] == "placeholder-feature <b>bold</b><img src=x>"
          and s["title"] == "placeholder-feature <b>bold</b><img src=x> status board" and s["headerLinks"] == []
          and s["metaLine"].endswith(" | octo-org/api default main | Architecture"))
    if q.get("at") == "1500,29900,30100":
        heartbeat(c, snaps[0], "before the 30-second re-render", tick_ms, "fresh", tick_ms)
        heartbeat(c, snaps[1], "just before 30 s", tick_ms, "fresh")
        heartbeat(c, snaps[2], "after the 30-second re-render", tick_ms, "stale", tick_ms + 30000)
    if q.get("at") == "1500,59900,60100":
        heartbeat(c, snaps[1], "after the first 30-second re-render", tick_ms, "fresh", tick_ms + 30000)
        heartbeat(c, snaps[2], "after the second 30-second re-render, 10-minute limit", tick_ms, "stale", tick_ms + 60000)
    if q.get("tick") == "bad":
        c("an unreadable tick is stale and shown raw", s["banner"] == [NO_TICK] and [x["text"] for x in sec(s, "Heartbeat")["chips"]] == ["Stale"]
          and sec(s, "Heartbeat")["text"].endswith("No tick recorded yet. | unreadable-" + "0123456789" * 6))
    if "tick2" in q:
        first, second = round(float(q["tick"]) * 60000), round(float(q["tick2"]) * 60000)
        heartbeat(c, snaps[0], "first live tick", first, "stale" if first > limit else "fresh", first)
        heartbeat(c, snaps[1], "second live tick", second, "stale" if second > limit else "fresh", second)
    if q.get("interact") == "scroll":
        b = r["before"]["scrollers"]
        c("both tables and the map can scroll inside their boxes at 700 px", b["prs"]["overflow"] > 0
          and b["prs"]["left"] == b["prs"]["overflow"] and b["phases"]["left"] == 37 and b["map"]["left"] == b["map"]["overflow"] > 0)
        for k in ("after", "later"):
            a = r[k]["scrollers"]
            for key in ("prs", "phases", "map"):
                c(f"{key} scroll kept after the {k} render", a[key]["replaced"] and a[key]["left"] == b[key]["left"])
    elif q.get("interact"):
        b = r["before"]
        c("focus, map scroll and page scroll set before the second snapshot", b["focus"] and b["focus"]["text"] == API + "21"
          and b["scrollers"]["map"]["left"] == 80 and b["scrollY"] > 0)
        for k in ("after", "later"):
            a = r[k]
            c(f"focus kept after the {k} render", a["focus"] == {"section": "Ready for your review", "text": API + "21", "replaced": True})
            c(f"review groups kept after the {k} render", sec(a, "Ready for your review")["groups"] == STACKS_GROUPS)
            c(f"map scroll kept after the {k} render", a["scrollers"]["map"]["replaced"] and a["scrollers"]["map"]["left"] == 80)
            c(f"page scroll kept after the {k} render", a["scrollY"] == b["scrollY"])
    if q.get("words"):
        c("no short word broken between letters and no chip clipped at 1000 px", s["broken"] == []
          and not any(ch["clipped"] for x in s["sections"] for ch in x["chips"]))
    if fixture == "empty" and "swap" not in q:
        c("every section shows its empty state", [x["text"].split(" | ")[-1] for x in s["sections"]] == EMPTIES and s["banner"] == [NO_TICK])
    if "swap" in q:
        if fixture == "empty":
            c("empty first", [x["text"].split(" | ")[-1] for x in snaps[0]["sections"]] == EMPTIES)
            full_content(c, snaps[1])
            heartbeat(c, snaps[1], "after the swap", tick_ms, "fresh", tick_ms)
        else:
            full_content(c, snaps[0])
            c("every section empties when its documents go", [x["text"].split(" | ")[-1] for x in snaps[1]["sections"]] == EMPTIES
              and snaps[1]["banner"] == [NO_TICK])
    if fixture == "review":
        review = sec(s, "Ready for your review")
        c("review filter: draft and open pull requests with needs_update false and no failing checks, and no others",
          review["count"] == "6" and sorted(pr for g in review["groups"] for pr in g["prs"]) == sorted(
              API + str(n) for n in (30, 31, 32, 34, 36, 39)))
        c("review order: rank, null last, ties by number, dependencies first, a cycle in rank order, within each group",
          review["groups"] == REVIEW_FIXTURE_GROUPS)
        c("review fixture: every pull request row", sec(s, "Pull requests")["rows"] == PRS_FIXTURE)
    if fixture == "loose":
        review = sec(s, "Ready for your review")
        c("loose: no stack group, so one list with no heading", review["groups"] == [group(None, ready(51, "passing", "Up to date"),
          ready(52, "none", "Up to date"))] and review["levels"] == ["H2"] and review["count"] == "2")
    if fixture == "stacks":
        review = sec(s, "Ready for your review")
        c("stacks: stack groups in the order of their first ready pull request, then Not stacked, each in review order",
          review["groups"] == STACKS_GROUPS)
        c("stacks: count is every ready pull request, whatever its group", review["count"] == "9")
        c("stacks: one h2 and an h3 for each group, so headings stay in order", review["levels"] == ["H2"] + ["H3"] * 3)
        c("stacks: group headings and rows stay inside the page", review["outside"] == 0)
    phases = sec(s, "Phases")
    deps = {row[0]: row[5] for row in phases["rows"]}
    if fixture == "long":
        c("an unreadable recent time shown raw", sec(s, "Recent changes")["items"] == [
            "unreadable-" + "0123456789" * 6 + " | " + LONG + "cd | Review → Implement"])
    if fixture == "missing":
        c("an unknown state and scheduling read as unknown", phases["rows"][0][2:4] == ["unknown: Shipping", "unknown: weird"])
        c("an unknown state marks no step", [(x["bar"], x["opacity"], x["weight"] == "600") for x in phases["steppers"][0]["steps"]]
          == [(s["tokens"]["line"], "1", False)] * 7)
    if fixture == "cycle":
        c("a cycle shows the error line and no map", phases["map"] is None and phases["mapHeading"] == [] and CYCLE in phases["text"])
        c("a cycle still lists every dependency", deps == {"alpha": "beta (merged)", "beta": "alpha (done)", "gamma": "alpha (merged)"})
    if fixture == "flat":
        c("no map without dependencies", phases["map"] is None and phases["mapHeading"] == [] and LEGEND not in phases["text"]
          and deps == {"alpha": "none", "beta": "none", "gamma": "none"})
    if fixture == "unreadable":
        long_entry = 'unknown: {"phase":"' + "x" * 80 + '","until":"soon"}'
        c("unreadable depends_on entries show as unknown", deps == {
            "alpha": 'unknown: {"phase":5,"until":"merged"} | unknown: {"phase":"beta","until":"later"} | unknown: "beta" | ' + long_entry,
            "beta": 'unknown: "alpha"', "gamma": "alpha (merged)"})
        c("every unknown entry is a chip", len(s["depChips"]) == 5)
    if deliver == "nodb":
        c("no database: one notice and no sections", s["notices"] == [NODB] and not any(x["shown"] for x in s["sections"]))
    loading = [t.upper() + " | Loading." for t in HEADINGS]
    if deliver == "silent":
        c("every section says Loading before data and while the store stays silent", all([x["text"] for x in y["sections"]] == loading for y in snaps))
        c("no notice before 10 s", snaps[0]["notices"] == [])
        c("unreachable notice after 10 s", s["notices"] == [SLOW])
    if deliver == "late":
        c("every section says Loading until data arrives", all([x["text"] for x in y["sections"]] == loading for y in snaps[:2]))
        c("no notice before 10 s", snaps[0]["notices"] == [])
        c("unreachable notice after 10 s", snaps[1]["notices"] == [SLOW])
        c("the first live data clears the notice", s["notices"] == [] and sec(s, "Ready for your review")["items"] == REVIEW)
    failed = [x for x in q.get("error", "").split(",") if x]
    titles = {"needs": ["Decisions", "Permission prompts"], "prs": ["Ready for your review", "Pull requests"], "phases": ["Phases"],
              "recent": ["Recent changes"], "meta": ["Heartbeat"]}
    if deliver == "error-before":
        for source in failed:
            for title in titles[source]:
                c(f"{title}: error before data", sec(s, title)["text"] == title.upper() + " | " + STOPPED)
        if "prs" not in failed:
            c("Ready for your review and Pull requests keep working", sec(s, "Ready for your review")["items"] == REVIEW
              and sec(s, "Pull requests")["rows"] == PRS)
        if "needs" not in failed:
            c("Decisions, Permission prompts and Phases keep working", sec(s, "Decisions")["items"] == DECISIONS
              and sec(s, "Permission prompts")["items"] == PROMPTS and sec(s, "Phases")["rows"] == PHASES)
        if "meta" in failed:
            c("no verdict without a live tick", s["banner"] == [] and sec(s, "Heartbeat")["chips"] == [])
    if deliver == "error-after":
        for source in failed:
            for title in titles[source]:
                c(f"{title}: error after data keeps what it showed", STOPPED in sec(s, title)["text"])
        if "needs" in failed:
            c("rows kept under the error lines", sec(s, "Decisions")["items"] == DECISIONS
              and sec(s, "Permission prompts")["items"] == PROMPTS and sec(s, "Phases")["rows"] == PHASES
              and sec(s, "Pull requests")["rows"] == PRS and sec(s, "Ready for your review")["items"] == REVIEW
              and [i.split(" | ", 1)[1] for i in sec(s, "Recent changes")["items"]] == RECENT and sec(s, "Phases")["map"] is not None)
        if "meta" in failed:
            heartbeat(c, s, "heartbeat after its listener died", tick_ms, "stale", tick_ms)
    if deliver == "cached":
        c("a cached tick never calls the board stale or fresh", all(x["banner"] == [] and sec(x, "Heartbeat")["chips"] == [] for x in snaps)
          and sec(s, "Heartbeat")["text"].endswith(age_text(180)))
        c("cached data: no notice before 10 s, the unreachable notice after", snaps[0]["notices"] == [] and s["notices"] == [SLOW])
    if "ctick" in q:
        want = "stale" if tick_ms > limit else "fresh"
        c(f"a cached tick after a live one keeps the live {want} verdict", [x["text"] for x in sec(s, "Heartbeat")["chips"]]
          == [want.title()] and s["banner"] == ([STALE(tick_ms // 60000)] if want == "stale" else []))
    elif deliver in ("live-cached", "live-cached-error"):
        for x in snaps:
            heartbeat(c, x, "live verdict kept after cached data", tick_ms, "stale", tick_ms + (10000 if x is s and len(snaps) > 1 else 0))
    if deliver == "live-cached" and "ctick" not in q:
        c("cached data after live: no notice before 10 s, the unreachable notice after", snaps[0]["notices"] == [] and s["notices"] == [SLOW])
    if deliver == "live-cached-error":
        c("the heartbeat shows the error after cached data", STOPPED in sec(s, "Heartbeat")["text"])
    return failures


chunks = re.split(r"^== (\S+)$", open(sys.argv[1]).read(), flags=re.M)[1:]
failures = []
results = {}
for name, dom in zip(chunks[::2], chunks[1::2]):
    m = re.search(r'data-result="([^"]*)"', dom)
    status = re.search(r"^-- (.*)$", dom, flags=re.M).group(1)
    try:
        if status.startswith("skipped"):
            bad = [status]
        elif status in ("exit 124", "exit 137"):
            bad = ["Chrome timed out twice"]
        else:
            results[name] = json.loads(html.unescape(m.group(1))) if m else None
            bad = check(name, results[name]) if m else [f"the page produced no result ({status})"]
    except Exception as exc:
        bad = [f"the page result could not be read ({exc!r})"]
    print(f"{'FAIL' if bad else 'ok  '} {name}" + (": " + "; ".join(bad) if bad else ""))
    failures += bad
try:
    a, b = (sec(results[f"theme=light&fixture=lanes-{x}"]["1500"], "Phases")["map"]["geometry"] for x in "ab")
    lanes = ["two graphs that differ only in their skipping edges draw the same map"] if a == b else []
except Exception as exc:
    lanes = [f"the two lane graphs could not be compared ({exc!r})"]
print(f"{'FAIL' if lanes else 'ok  '} lanes-a against lanes-b" + (": " + "; ".join(lanes) if lanes else ""))
failures += lanes
print(f"{len(failures)} failed checks" if failures else "board renders as specified")
sys.exit(1 if failures else 0)
PY
python3 "$dir/check.py" "$dir/out.txt"
EOF
```

Expected: exit `0`, one `ok` line for each of the 56 scenarios and one for `lanes-a against lanes-b`, then `board renders as specified`. A failing assertion prints `FAIL`, the scenario and the name of each failed check, then `<n> failed checks`, and exits `1`. A page that crashes, produces no result or times out twice fails its scenario the same way.

## Evidence

The phase's verifier runs these when they are in its blast radius and puts every result in its report, never in this file. Every page, row and name is placeholder data.

### Mutation proof

This shows that the `## Rerun` check fails a broken template. Extract the one bash block between `## Rerun` and `## Evidence` from this file into a script outside the repository. Run it once on the real template, which must exit `0`, and once with `CHROME=/nonexistent`, which must print the PENDING line and exit `0`. Then, in a scratch directory outside the repository, write each mutant as a copy of the current template with one text replacement, refusing any replacement whose target text does not occur exactly once, and run the extracted script on each copy through `TEMPLATE`. Every mutant must make it exit `1`, or be shown equivalent: its collected results and rendered page body equal the real template's in every scenario.

The mutants include at least one for each row of the promise table above, every broken template that a review gate has reported, and a systematic pass: for each comparison operator, numeric constant and arithmetic term in the map's lane positions, its width, height, top and column layout, the stale verdict, `staleness` and the view-state keeper, one mutant flips `<` and `<=` or `+` and `-`, moves the constant by one unit, or drops the term. A mutant whose target text the template no longer holds is rewritten by hand as the same fault against the current code. A template that hangs must fail within the wall-clock bound and leave no Chrome process behind.

### Published test page

This shows that the template works as a published page fed only through its database. Copy the template unchanged to a scratch file and publish it once, private, with the two calls and the capabilities and icon its schema comment names and `title: "placeholder-feature status board"`. The page stays private. A later verifier may reuse a test page published from a byte-identical template, after reading the served page to confirm it.

Batch 1 is one `ArtifactData` batch of `set` writes in this run's shape:

- `board/meta`, with an `https://example.com/` architecture URL and a fresh `tick_at`;
- `board/recent` with a few items, newest first;
- eight `phases` with mixed states and scheduling values: `foundation` with `depends_on: []`, `launcher`, `board`, `orchestrator-handbook`, `phase-handbooks`, `pr-handbook` and `spec-planner-handbooks` each on `foundation` until `merged`, and `default-stack` on the other seven until `done`;
- three `prs`, one of which depends on the other two;
- two `needs`, a one-way decision and a prompt with a pane.

Batch 2 is one `update` of `board/meta` that sets `tick_at` 41 minutes back. The page must then show the stale banner and the Stale chip, and the artifact's version must not change, which shows nothing was published again. On a reused page, batch 1 may be a single `update` of `board/meta` that sets a fresh `tick_at`, and the page must then show Fresh.

### How the page is read

Read the page after each batch in every way available, and report which ran:

1. The Artifact tool's `read` with `page: true`, to show that the served page holds the template byte for byte, with the stored `db` declaration.
2. `ArtifactData` reads of every collection at `as_level: "view"`, to show a viewer reads every row, and one write at `as_level: "interact"`, which the access rules must refuse.
3. The rows from step 2, served unchanged and live to the template inside the served skeleton, rendered in headless Chrome at 400 px in light and dark and read back with the Rerun check's collector. This shows how the template renders exactly those rows, not the claude.ai viewer or its database transport.
4. When a browser tool can open claude.ai, one look at the live page itself, which is the only read that exercises the viewer.

### Cold read of the schema comment

This shows the comment is enough to write the board's data. Give a fresh subagent only the schema comment, the HTML comment at the top of the template, and tell it to read nothing else. Ask it for the first `ArtifactData` batch of a two-phase feature in which `beta` cannot start until every pull request of `alpha` is merged into the default branch, with one permission prompt waiting in `alpha`'s session. The expected answer, in substance: `set` writes only, at most 50; `board/meta` with every field and a UTC `Z` time; `board/recent` as one document with `items` newest first, `from` null for a first state; `phases/alpha` with `depends_on: []` and `phases/beta` with `depends_on: [{"phase": "alpha", "until": "done"}]`, each with a state name and a scheduling value from the lists; a `needs` document of kind `prompt` with its pane and a null door; no `prs` documents invented; every document id as the comment gives it.

### Static checks

- `grep -n innerHTML` on the template must print nothing.
- `head -n 1` on the template must print `<!DOCTYPE html>`, and `head -c 8000` on it piped to `grep -c '^<head>$'` must print `1`. The claude.ai viewer injects its runtime only within about the first 8 KB, so a template whose head sits after the schema comment renders blank.
- `apm audit --ci` in `packages/s-stack`, run outside the sandbox with apm-cli 0.32.0, must pass, and the committed lockfile must hold no absolute path.
