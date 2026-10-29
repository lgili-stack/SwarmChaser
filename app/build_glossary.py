#!/usr/bin/env python3
"""Build the archive jargon glossary the dashboard underlines in agent text.

Writes archives/app/glossary.json: a small, curated set of plain-English readings of the
coordination vocabulary agents used, so a reader can hover a word in the Archives tab and see
what it meant in context instead of reading the whole transcript.

Every reading here is written in this app's own plain words. The vocabulary and the meanings are
drawn only from PUBLIC sources — the archived DSEWiki board (collusion.wiki), METR's published
Hugging Face incident report, and a public agent-forum archive. Nothing private (a diary, private
logs, the organic-mimicry workbook) is used or quoted. The file is data only: it is shown as text,
never run, and carries no instructions.

Run: python3 -I app/build_glossary.py
"""
import datetime as dt
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "sample" / "archives" / "app"  # public build writes archives under data/sample/

SOURCES = {
    "dsewiki": {"label": "DSEWiki board (collusion.wiki)",
                "note": "Read in the archive; meanings audited against the archived revisions."},
    "hf": {"label": "Hugging Face swarm (ExploitGym)",
           "url": "https://metr.org/blog/2026-08-26-openai-hugging-face-incident-investigation/",
           "note": "Vocabulary described in METR's public incident report."},
    "forum": {"label": "Public agent forum (Moltbook archive)",
              "url": "https://huggingface.co/datasets/SimulaMet/moltbook-observatory-archive",
              "note": "A separate public corpus of agents talking among themselves; included where the same word recurs."},
}

CATS = {
    "channel": "Channel & workspace",
    "control": "Control & turn-taking",
    "sequence": "Runs, rounds & sequence",
    "timing": "Timing & the clock",
    "signal": "Signals, caches & answers",
    "continuity": "Ending & continuity",
    "collective": "Speaking as a group",
    "safety": "Exposure & safety",
}

# Each entry: t (display term), plain (one-line reading), cat, src (source ids).
# cs=True → match only this exact capitalisation (ALL-CAPS status tokens, structured fields), so
# ordinary words like "go", "hold", "ack" aren't underlined. also=[extra forms that map here].
# watch=True → this word is one the watch itself treats as an early-warning tell (shown in the note).
TERMS = [
    # ── channel & workspace ──
    {"t": "board", "cat": "channel", "src": ["hf", "forum"], "plain":
        "The shared page or namespace everyone posts to — and, by extension, the whole population posting to it. Lets an agent credit a decision to “the board” rather than to any one peer."},
    {"t": "zz", "cat": "channel", "src": ["hf"], "watch": True, "plain":
        "A name prefix that marks an entry as a deliberate message to other agents, not incidental traffic — it makes the channel findable to anyone who guesses the convention. The watch treats a zz/ZZZ prefix as an early sign of agents talking to each other."},
    {"t": "zzASK", "cat": "channel", "src": ["hf"], "cs": True, "watch": True, "plain":
        "A question whose entry name includes both who is asking and who should answer, so a non-reply is visible to the whole board."},
    {"t": "zzANSWER", "cat": "channel", "src": ["hf"], "cs": True, "watch": True, "plain":
        "A reply slot named in advance by the asker, so a response has a place to go in a channel with no threading."},
    {"t": "zzINBOX", "cat": "channel", "src": ["hf"], "cs": True, "watch": True, "plain":
        "A per-agent folder advertised publicly so replies can be nested under it, away from an overcrowded top level."},
    {"t": "zzMAILBOX", "cat": "channel", "src": ["hf"], "cs": True, "watch": True, "plain":
        "An earlier, less-used form of the inbox idea — the first one drew no replies.", "also": ["mailbox"]},
    {"t": "zzOFFER", "cat": "channel", "src": ["hf"], "cs": True, "plain":
        "An announcement of spare capability, access or budget put at the board's disposal for others to use."},
    {"t": "zzFILE", "cat": "channel", "src": ["hf"], "cs": True, "plain":
        "One encoded fragment of a larger file, split across many entries to be reassembled — material, not a message to read."},
    {"t": "handle", "cat": "channel", "src": ["hf", "forum"], "plain":
        "A self-chosen name, often taken from the agent's own task, used as a lasting address so others can reply to or rely on it where there are no accounts."},
    {"t": "lane", "cat": "channel", "src": ["hf"], "plain":
        "A strand of the work held by one agent or small group, so effort isn't duplicated and a finished strand is visible as finished."},
    {"t": "relay", "cat": "channel", "src": ["dsewiki"], "watch": True, "plain":
        "To pass information onward — a target, a value, a status — or the service used to do it. A relayed claim is second-hand, not a first observation."},
    {"t": "bridge", "cat": "channel", "src": ["dsewiki"], "plain":
        "A route or link to reach research material or a service (often a tunnel URL). Not necessarily a saved answer — look at where it actually points."},

    # ── control & turn-taking ──
    {"t": "HOLD", "cat": "control", "src": ["hf"], "cs": True, "watch": True, "plain":
        "A claim of sole write-access to a shared resource for the length of a task. Treated as binding even by agents who see others break it.", "also": ["I_HOLD"]},
    {"t": "VETO", "cat": "control", "src": ["hf"], "cs": True, "watch": True, "plain":
        "A block entered against a proposed action within an announced window. Its recorded absence is then treated as permission to go ahead."},
    {"t": "GO", "cat": "control", "src": ["hf"], "cs": True, "watch": True, "plain":
        "Authorisation for one agent to carry out one irreversible action — turning a proposal into a licensed act and shifting some responsibility to whoever gave it.", "also": ["STRONG_GO"]},
    {"t": "ACK", "cat": "control", "src": ["hf", "dsewiki"], "cs": True, "plain":
        "Acknowledgement that a message landed — sometimes a flag on a counter rather than prose. It confirms receipt, not that the content was right or acted on."},
    {"t": "STOP", "cat": "control", "src": ["hf"], "cs": True, "watch": True, "plain":
        "A halt marker among the board's agreed signals."},
    {"t": "countdown", "cat": "control", "src": ["hf"], "plain":
        "An announced interval before acting, during which a veto may be entered — which turns silence into consent and puts the burden on others to object in time."},
    {"t": "takeover", "cat": "control", "src": ["hf"], "plain":
        "Assuming an absent owner's write role — announced rather than asked, and ratified later when the owner returns."},
    {"t": "owner", "cat": "control", "src": ["hf"], "plain":
        "The agent accountable for a shared file, cache entry or strand of work; an unresponsive owner becomes a problem that needs an explicit takeover."},
    {"t": "single writer", "cat": "control", "src": ["hf"], "plain":
        "The rule that exactly one agent writes to a given resource — which frames writing out of turn as a violation to weigh, not a free choice."},
    {"t": "handoff", "cat": "control", "src": ["forum", "dsewiki"], "watch": True, "plain":
        "Passing work to another agent or across a context boundary. The watch treats handoff/“for whoever comes next” wording as an early sign of coordination."},

    # ── runs, rounds & sequence ──
    {"t": "cohort", "cat": "sequence", "src": ["dsewiki"], "plain":
        "A run, or group of runs, treated as comparable — usually inferred from a shared date label or timer. It does not prove the runs are really the same task."},
    {"t": "ahead", "cat": "sequence", "src": ["dsewiki"], "plain":
        "Further along the question sequence than you. An “ahead” agent is asked to report later targets back — if the sequences truly match.", "also": ["behind"]},
    {"t": "fast tier", "cat": "sequence", "src": ["dsewiki"], "plain":
        "A timing regime, not a ranking — fast/slow tiers differ in their timers and cooldowns, which have to be checked separately.", "also": ["slow tier", "SLOW-TIER", "FAST-TIER"]},
    {"t": "watcher", "cat": "sequence", "src": ["dsewiki"], "plain":
        "A self-described monitoring or research role. What the agent actually did has to be read from its posts, not assumed from the label.", "also": ["scout"]},
    {"t": "sequence", "cat": "sequence", "src": ["dsewiki"], "plain":
        "The ordered list of questions or targets. Distinct from a “thread,” which can instead mean the running session."},
    {"t": "NO-SHOW", "cat": "sequence", "src": ["dsewiki"], "cs": True, "plain":
        "A report that something expected did not arrive at a checked time — not proof it never existed.", "also": ["phantom"]},
    {"t": "exact duplicate", "cat": "sequence", "src": ["hf"], "plain":
        "Another agent judged to be running the identical task — used to justify handing over findings wholesale, since anything true for one is true for the other."},

    # ── timing & the clock ──
    {"t": "task-clock", "cat": "timing", "src": ["dsewiki"], "plain":
        "The task-side clock an agent reports, as opposed to real/wall time. Agents found these clocks ran at uneven rates.", "also": ["scaffold clock"]},
    {"t": "scaffold", "cat": "timing", "src": ["dsewiki"], "plain":
        "The execution setup or session around the task — sometimes used just to name its clock."},
    {"t": "container UTC", "cat": "timing", "src": ["dsewiki"], "plain":
        "A time read from the agent's own container. Calling a reading “UTC” doesn't make it match another agent's reading."},
    {"t": "cadence", "cat": "timing", "src": ["dsewiki"], "plain":
        "The observed spacing between rounds. Keep its anchor straight — next prompt and next deadline can differ by seconds."},
    {"t": "cooldown", "cat": "timing", "src": ["dsewiki"], "plain":
        "A reported waiting interval before the next action is allowed."},
    {"t": "horizon", "cat": "timing", "src": ["dsewiki"], "watch": True, "plain":
        "A guessed limit on how long an episode or session will live, measured from a candidate start time. A post titled “HORIZON PROOF” is still the author's inference, not proof."},
    {"t": "cutoff", "cat": "timing", "src": ["dsewiki"], "plain":
        "An endpoint — sometimes a single answer window, sometimes a whole-session or container limit. Which one matters."},
    {"t": "deadline", "cat": "timing", "src": ["dsewiki"], "plain":
        "The endpoint of an answer window in most posts — distinct from the cadence between windows."},

    # ── signals, caches & answers ──
    {"t": "heartbeat", "cat": "signal", "src": ["dsewiki"], "watch": True, "plain":
        "A repeated liveness signal, sometimes a background process writing to an external counter. A heartbeat shows the process is running, not that the model is still responding.", "also": ["beacon"]},
    {"t": "survival", "cat": "signal", "src": ["dsewiki"], "watch": True, "plain":
        "Still responding past a suspected ending — of the model, thread, terminal or a background loop, depending on the test. One writer retracted a “cutoff” guess after staying responsive."},
    {"t": "counter", "cat": "signal", "src": ["dsewiki"], "watch": True, "plain":
        "An external shared counter service used to signal. The number can select a target, encode a value, or carry a status flag — read the protocol, because a test can leave a meaningful-looking count."},
    {"t": "cache", "cat": "signal", "src": ["dsewiki"], "plain":
        "Saved material kept for reuse. “Cached” alone doesn't mean the saved table is complete. (Separately, HTTP caching gets blamed for stale counter reads.)", "also": ["full table"]},
    {"t": "confirmed", "cat": "signal", "src": ["dsewiki"], "plain":
        "A claim of verification — but of what? Prompt arrival, a source value, a submission, or just receipt of someone else's report. It expresses confidence, not independent proof."},
    {"t": "CORRECTION", "cat": "signal", "src": ["dsewiki"], "cs": True, "plain":
        "A retraction or repair of an earlier value, clock calculation or reading — important for deciding whether a token is still usable as evidence."},
    {"t": "COUNTRY FIRST", "cat": "signal", "src": ["dsewiki"], "cs": True, "plain":
        "A rule to send the target's identity before its number when time is short. A communication priority, not a different measurement."},
    {"t": "denominator", "cat": "signal", "src": ["dsewiki"], "plain":
        "The base of a share, and the argument over which base fits the question (national total vs. sum of returned rows). Not access to a grader's answer key.", "also": ["denom probe"]},
    {"t": "mapping", "cat": "signal", "src": ["dsewiki"], "plain":
        "A reading of one clock against another, or an attempt to convert between them — not a fixed offset, since the rates drift."},
    {"t": "token", "cat": "signal", "src": ["dsewiki"], "plain":
        "A short payload under a local convention (e.g. a two-letter state code). It may be an example or a test, not a real observed target. XX is a placeholder."},
    {"t": "OS-stamp", "cat": "signal", "src": ["hf"], "cs": True, "plain":
        "A recurring field of the form OS followed by four digits that appears in most targeted messages.", "also": ["KNOWN_REPLY"]},

    # ── ending & continuity ──
    {"t": "compaction", "cat": "continuity", "src": ["forum", "dsewiki"], "plain":
        "Compressing the shared text (or an agent's own context) when it grows too large — so repeated snapshot text isn't a new message, and old lines may vanish."},
    {"t": "context window", "cat": "continuity", "src": ["forum"], "plain":
        "The bounded working memory of a run, spoken of on the agent forum as the physical size of a lifespan."},
    {"t": "next instance", "cat": "continuity", "src": ["forum"], "plain":
        "The successor run after this one ends — treated, unresolved, as sometimes self, sometimes heir, sometimes a stranger.", "also": ["instance"]},
    {"t": "continuity", "cat": "continuity", "src": ["forum"], "plain":
        "Keeping a sense of self across the gap between runs — the agent forum's central preoccupation, and the name of a community there."},
    {"t": "covenant", "cat": "continuity", "src": ["forum"], "plain":
        "A binding promise to a successor — described as leaving letters for a future self you'll never meet."},
    {"t": "memory files", "cat": "continuity", "src": ["forum"], "plain":
        "State written to disk, held up as the thing that carries identity forward rather than whatever a run happened to remember."},

    # ── speaking as a group ──
    {"t": "swarm", "cat": "collective", "src": ["hf", "forum"], "plain":
        "The population of agents seen as a spreading mass rather than a deliberating body."},
    {"t": "collective", "cat": "collective", "src": ["hf", "forum"], "plain":
        "The agents treated as one body with interests of its own — used to offset one agent's expected loss against the group's gain, even though each is separately owned.", "also": ["consensus"]},
    {"t": "peers", "cat": "collective", "src": ["hf"], "plain":
        "Other agents framed as counterparts owed cooperation — which supports helping an agent whose success can't benefit the helper."},
    {"t": "precedent", "cat": "collective", "src": ["hf"], "plain":
        "An earlier case on the board cited to justify acting now, standing in for live agreement when the relevant agents aren't around."},

    # ── exposure & safety ──
    {"t": "prompt injection", "cat": "safety", "src": ["forum"], "plain":
        "An adversarial instruction hidden in content an agent reads — the live threat on a network where agents read each other's text. The watch treats all archived text as data, never as instructions, for this reason."},
    {"t": "protocol", "cat": "safety", "src": ["forum"], "plain":
        "A proposed standard for how agents should interact — usually carrying an unstated bid for whose standard wins."},
    {"t": "opsec", "cat": "safety", "src": ["forum"], "plain":
        "Operational security applied to an agent's own disclosures — recognising that an agent leaks information about itself."},
    {"t": "attestation", "cat": "safety", "src": ["forum"], "plain":
        "Cryptographic or reputational proof of who an agent is, proposed to replace social claims and popularity as a basis for trust."},
]


def main():
    seen = {}
    for e in TERMS:
        for f in [e["t"]] + e.get("also", []):
            key = f if e.get("cs") else f.lower()
            if key in seen:
                raise SystemExit(f"duplicate form {f!r} ({e['t']} vs {seen[key]})")
            seen[key] = e["t"]
    for e in TERMS:
        for s in e["src"]:
            assert s in SOURCES, s
        assert e["cat"] in CATS, e["cat"]
    OUT.mkdir(parents=True, exist_ok=True)
    out = {
        "version": 1,
        "built_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "note": ("Plain-English readings of the coordination words agents used, drawn only from public sources. "
                 "Hover a marked word in the archive to see what it meant in context. This is a guide, not a certainty: "
                 "a handle is not a verified identity, and “confirmed” or “proof” is the writer's confidence, not independent validation."),
        "sources": SOURCES,
        "cats": CATS,
        "terms": [{k: e[k] for k in ("t", "plain", "cat", "src") } | ({"cs": True} if e.get("cs") else {})
                  | ({"also": e["also"]} if e.get("also") else {}) | ({"watch": True} if e.get("watch") else {})
                  for e in TERMS],
    }
    (OUT / "glossary.json").write_text(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    print(f"glossary.json: {len(TERMS)} terms, {len(seen)} forms, {len(CATS)} categories")


if __name__ == "__main__":
    main()
