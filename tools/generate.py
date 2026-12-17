#!/usr/bin/env python3
"""Regenerate the patches, the category pages, and the generated blocks of this repository.

    python3 tools/generate.py --fork PATH [--base REF] [--head REF] [--triage DIR] [--check]
                              [--left NAME=STATE ...]

PATH is a clone of the fork. The commits in BASE..HEAD (default upstream/trunk..main) are the patch
series. Commit subjects start with "[TRACKER #NUM]", which assigns each commit to the entry
tickets/TRACKER/NUM.md. An entry with a patch_of field takes the commits of the ticket that the
field names. Commits whose subjects start with "[fork]" are about the fork itself, such as its
readme, and are not part of the patch series. With --check nothing is written and the exit status is 1 when a file is out
of date or when entries and commits do not match.

DIR has the working notes that the entries are written from, one file TRACKER/NUM.md per ticket,
with the fields upstream_status and verdict in its front matter. With --triage, the open tickets
in scope that do not have an entry are counted, and the count is stored in config.json as
"uninvestigated". The readme states the stored count.

The paths of entries and patches do not change, because commit messages and tickets of SDCC cite
them. patches/names.tsv has one line per patch name: the name, the latest hash of its commit, a
state, and the subject of the commit. A commit keeps its name while its subject or its diff is the
one of that line, and a new commit gets a name that names.tsv does not have. The state is "series"
while the commit is in the series. When a commit of names.tsv is missing from the series, nothing
is written until --left NAME=STATE gives the reason. STATE is the trunk revision that has the fix,
such as r17307, or "withdrawn" when the fork dropped the commit for another reason. From then on
the patch file stays as it is and patches/series leaves it out. When the subject and the diff of a
commit changed in one step, edit the subject in its line of names.tsv before the run.

An entry of the category "resolved" has two more fields: was, the category that it had before, and
outcome, one or two sentences on how upstream resolved the ticket. It has resolved_in, a trunk
revision such as r17307, when a revision resolved the ticket.
"""
import argparse
import collections
import json
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# key: (page title, text under the title)
CATEGORIES = {
    "fixed-upstream": (
        "Already fixed in trunk",
        "The behavior reported in the ticket does not occur in trunk. The revision in which it was "
        "fixed is given in the entry when that revision was identified.",
    ),
    "not-reproducible": (
        "Not reproducible",
        "The behavior reported in the ticket could not be reproduced, and a revision with a fix "
        "for it was not identified. What was tried is listed in the entry.",
    ),
    "duplicate": (
        "Duplicates",
        "The same problem is already reported in another ticket.",
    ),
    "no-action": (
        "No action recommended",
        "The behavior reported in the ticket is correct, or the request conflicts with the C "
        "standard or with the behavior described in SDCC's documentation. The reason is given in "
        "the entry.",
    ),
    "needs-info": (
        "Information needed from the reporter",
        "The ticket cannot be judged without something that only the reporter has. What is missing "
        "is stated in the entry.",
    ),
    "fix-trivial": (
        "Trivial fixes",
        "The source change is a few lines in one place, and its diff is in the entry. Where the "
        "patch changes a test alone, the entry does not show a diff.",
    ),
    "fix": (
        "Fixes",
        "The cause is identified and the change is confined to it. The patch includes a regression "
        "test that fails without the change. Exceptions are stated in their entries.",
    ),
    "fix-decision": (
        "Fixes that need a decision",
        "The fork has a patch, and the patch contains a choice that a maintainer should confirm or "
        "change. The choice and the alternatives are stated in the entry.",
    ),
    "unresolved": (
        "Analyzed, not fixed",
        "The problem is reproduced or located, and the fork does not have a patch for it. What is "
        "known, and what a fix would involve, is stated in the entry.",
    ),
    "unreported": (
        "Problems without a ticket and without a patch",
        "Problems found during this work that do not have SourceForge tickets and that the fork "
        "does not fix. The entries have reproducers. The problems without a ticket that the fork "
        "fixes are the `local` entries of the three fix categories.",
    ),
    "resolved": (
        "Resolved",
        "The ticket is closed, or trunk has a fix for a problem that does not have a ticket. Each "
        "entry gives the trunk revision of the resolution when there is one, and its text below "
        "the header describes the revision that was examined before the resolution. The patches "
        "of these entries stay in `patches/`.",
    ),
}
FIX_CATEGORIES = ("fix-trivial", "fix", "fix-decision")
TRACKER_NAMES = {
    "bugs": "bugs",
    "feature-requests": "feature request",
    "patches": "patches",
    "support-requests": "support request",
    "local": "local",
}
NAMES = "names.tsv"
NAMES_HEADER = "# name\tcommit\tstate\tsubject\n"
REVISION_URL = "https://sourceforge.net/p/sdcc/code/{rev}/"
BEGIN = "<!-- generated by tools/generate.py -->"
END = "<!-- end of generated block -->"


def git(fork, *args, env=None, check=True):
    r = subprocess.run(["git", "-C", fork, *args], capture_output=True, text=True, env=env)
    if check and r.returncode:
        sys.exit("git %s failed:\n%s" % (" ".join(args), r.stderr))
    return r


def read_entry(path):
    text = open(path, encoding="utf-8").read()
    m = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not m:
        sys.exit("%s: no front matter" % path)
    fields = {}
    for line in m.group(1).splitlines():
        key, sep, value = line.partition(":")
        if not sep:
            sys.exit("%s: bad front matter line: %s" % (path, line))
        value = value.strip()
        if len(value) > 1 and value[0] == value[-1] == '"':
            value = value[1:-1]
        fields[key.strip()] = value
    rest = text[m.end():]
    if BEGIN in rest and END in rest:
        rest = rest.split(END, 1)[1]
    return fields, m.group(0), rest.lstrip("\n")


def load_entries():
    entries = {}
    top = os.path.join(ROOT, "tickets")
    for tracker in sorted(os.listdir(top)):
        for name in sorted(os.listdir(os.path.join(top, tracker))):
            if not name.endswith(".md"):
                continue
            path = os.path.join(top, tracker, name)
            fields, front, body = read_entry(path)
            key = "%s/%s" % (tracker, name[:-3])
            for need in ("ticket", "title", "category", "evidence", "checked", "action"):
                if need not in fields:
                    sys.exit("%s: front matter lacks '%s'" % (path, need))
            if fields["ticket"] != key:
                sys.exit("%s: ticket field is %s" % (path, fields["ticket"]))
            if fields["category"] not in CATEGORIES:
                sys.exit("%s: unknown category %s" % (path, fields["category"]))
            if fields["evidence"] not in ("tested", "read"):
                sys.exit("%s: evidence must be tested or read" % path)
            if fields["category"] == "resolved":
                if fields.get("was") not in CATEGORIES or fields["was"] == "resolved":
                    sys.exit("%s: a resolved entry needs 'was', its category before" % path)
                if not fields.get("outcome"):
                    sys.exit("%s: a resolved entry needs 'outcome'" % path)
                if "resolved_in" in fields and not re.fullmatch(r"r\d+", fields["resolved_in"]):
                    sys.exit("%s: resolved_in must be a revision such as r17307" % path)
            else:
                for field in ("was", "outcome", "resolved_in"):
                    if field in fields:
                        sys.exit("%s: '%s' is a field of resolved entries" % (path, field))
            entries[key] = {"fields": fields, "front": front, "body": body, "path": path,
                            "commits": [], "left": []}
    return entries


def count_uninvestigated(triage, entries):
    n = 0
    for tracker in sorted(os.listdir(triage)):
        if tracker not in TRACKER_NAMES:
            continue
        for name in os.listdir(os.path.join(triage, tracker)):
            if not name.endswith(".md") or "%s/%s" % (tracker, name[:-3]) in entries:
                continue
            text = open(os.path.join(triage, tracker, name), encoding="utf-8").read()
            status = re.search(r"^upstream_status:\s*(\S+)", text, re.M)
            verdict = re.search(r"^verdict:\s*(\S+)", text, re.M)
            if (status and status.group(1).startswith("open")
                    and verdict and verdict.group(1) != "out-of-scope"):
                n += 1
    return n


def sort_key(key):
    tracker, num = key.split("/")
    return (list(TRACKER_NAMES).index(tracker), int(num))


def label(key):
    tracker, num = key.split("/")
    if tracker == "local":
        return "local %s" % num
    return "%s #%s" % (tracker, num.lstrip("0"))


def ticket_url(config, key):
    tracker, num = key.split("/")
    if tracker == "local":
        return None
    return config["ticket_url"].format(tracker=tracker, num=num)


def subject_key(subject):
    """The entry of a commit subject that starts with "[TRACKER #NUM]", as TRACKER/NUM."""
    m = re.match(r"\[([a-z-]+) #(\d+)\]", subject)
    if not m:
        return None
    width = 4 if m.group(1) == "local" else 0
    return "%s/%s" % (m.group(1), m.group(2).zfill(width))


def revision_link(config, rev):
    return "[%s](%s)" % (rev, config.get("revision_url", REVISION_URL).format(rev=rev[1:]))


def series(fork, base, head):
    out = git(fork, "log", "--reverse", "--format=%H%x09%s", "%s..%s" % (base, head)).stdout
    commits = []
    fork_only = 0
    for line in out.splitlines():
        sha, subject = line.split("\t", 1)
        if subject.startswith("[fork]"):
            fork_only += 1
            continue
        files = git(fork, "show", "--format=", "--name-only", sha).stdout.split()
        commits.append({"sha": sha, "subject": subject, "key": subject_key(subject),
                        "files": files})
    return commits, fork_only


def load_names(pdir):
    """patches/names.tsv as {name: {"sha", "state", "subject"}}."""
    names = {}
    path = os.path.join(pdir, NAMES)
    if not os.path.exists(path):
        return names
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t", 3)
        if (len(parts) != 4 or parts[0] in names or subject_key(parts[3]) is None
                or not re.fullmatch(r"series|withdrawn|r\d+", parts[2])):
            sys.exit("%s: bad or repeated line: %s" % (path, line))
        names[parts[0]] = {"sha": parts[1], "state": parts[2], "subject": parts[3]}
    return names


def name_number(name, key):
    """The number of a patch name among the names of its ticket. A name without a suffix is 1."""
    stem = key.replace("/", "-")
    if name == stem + ".patch":
        return 1
    m = re.fullmatch(re.escape(stem) + r"-(\d+)\.patch", name)
    return int(m.group(1)) if m else 0


def name_order(item):
    name, record = item
    key = subject_key(record["subject"])
    return (sort_key(key), name_number(name, key), name)


def assign_names(commits, names, same_diff):
    """Set the patch name of each commit of the series, and bring names up to date.

    A commit takes the name that names has for its subject. A commit with a subject that names
    does not have takes the name of a commit that is missing from the series when same_diff(name,
    commit) is true for that name alone. Each other commit gets a new name: the ticket's stem
    without a suffix when the ticket has one commit and did not have a name before, and otherwise
    the stem with the number after the highest one that the ticket has had.

    Returns the names in the state "series" that do not have a commit in the series.
    """
    by_subject = {record["subject"]: name for name, record in names.items()}
    unnamed = []
    for c in commits:
        c["patch"] = by_subject.get(c["subject"])
        if c["patch"] is None:
            unnamed.append(c)
    taken = {c["patch"] for c in commits}
    missing = [name for name, record in sorted(names.items(), key=name_order)
               if record["state"] == "series" and name not in taken]
    for c in list(unnamed):
        match = [name for name in missing if same_diff(name, c)]
        if len(match) == 1:
            c["patch"] = match[0]
            missing.remove(match[0])
            unnamed.remove(c)
    numbers = collections.defaultdict(set)
    for name, record in names.items():
        key = subject_key(record["subject"])
        numbers[key].add(name_number(name, key))
    new = collections.Counter(c["key"] for c in unnamed)
    for c in unnamed:
        stem = c["key"].replace("/", "-")
        used = numbers[c["key"]]
        if not used and new[c["key"]] == 1:
            number, c["patch"] = 1, stem + ".patch"
        else:
            number = max(used, default=0) + 1
            c["patch"] = "%s-%d.patch" % (stem, number)
        used.add(number)
    for c in commits:
        names[c["patch"]] = {"sha": c["sha"], "state": "series", "subject": c["subject"]}
    return missing


def patch_id(fork, text):
    r = subprocess.run(["git", "-C", fork, "patch-id", "--stable"], input=text,
                       capture_output=True, text=True)
    return r.stdout.split()[0] if r.stdout.split() else None


def applies(fork, base, texts):
    """True when the patches apply in order to the tree of base."""
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, GIT_INDEX_FILE=os.path.join(tmp, "index"))
        git(fork, "read-tree", base, env=env)
        for n, text in enumerate(texts):
            path = os.path.join(tmp, "%d.patch" % n)
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)
            if git(fork, "apply", "--cached", path, env=env, check=False).returncode:
                return False
    return True


def find_requirements(fork, base, commits):
    """For each commit, the earlier patches that it needs before it applies to base."""
    for i, c in enumerate(commits):
        c["needs"] = []
        if applies(fork, base, [c["text"]]):
            continue
        files = set(c["files"])
        need = []
        for j in range(i - 1, -1, -1):
            if files & set(commits[j]["files"]):
                need.insert(0, j)
                files |= set(commits[j]["files"])
        if not applies(fork, base, [commits[j]["text"] for j in need] + [c["text"]]):
            need = list(range(i))
        for j in list(need):
            trial = [k for k in need if k != j]
            if applies(fork, base, [commits[k]["text"] for k in trial] + [c["text"]]):
                need = trial
        c["needs"] = [commits[j]["patch"] for j in need]


def source_diff(fork, sha):
    files = git(fork, "show", "--format=", "--name-only", sha).stdout.split()
    keep = [f for f in files if not f.startswith(("support/regression/", "support/valdiag/"))]
    if not keep:
        return ""
    return git(fork, "show", "--format=", sha, "--", *keep).stdout.strip("\n")


def patch_lines(config, entry, rev, up):
    """The Patch lines of an entry: the commits of the series and the patches that left it."""
    rows = [(c["patch"], c, None) for c in entry["commits"]]
    rows += [(p["patch"], None, p) for p in entry["left"]]
    lines = []
    for name, c, p in sorted(rows, key=lambda r: (name_number(r[0], (r[1] or r[2])["key"]), r[0])):
        sha = (c or p)["sha"]
        text = "- Patch: [%s](%spatches/%s)" % (name, up, name)
        if config.get("fork_url"):
            text += ", commit [`%s`](%s/commit/%s)" % (sha[:9], config["fork_url"], sha)
        if p and p["state"] == "withdrawn":
            text += ". The fork withdrew this patch, and the series does not include it."
        elif p:
            text += (". Trunk has the fix since %s, so the series does not include this patch."
                     % revision_link(config, p["state"]))
        elif c["needs"]:
            text += ". Apply after %s." % ", ".join("`%s`" % n for n in c["needs"])
        else:
            text += ". Applies to %s without the other patches." % rev
        lines.append(text)
    return lines


def entry_block(config, key, entry, rev, up):
    f = entry["fields"]
    title, _ = CATEGORIES[f["category"]]
    lines = [BEGIN, "# %s: %s" % (label(key), f["title"]), ""]
    url = ticket_url(config, key)
    if url:
        lines.append("- Ticket: %s" % url)
    how = "tested on" if f["evidence"] == "tested" else "judged by reading, against"
    if f["category"] == "resolved":
        lines.append("- Category: [%s](%s%s.md). Before the resolution: [%s](%s%s.md)"
                     % (title, up, f["category"], CATEGORIES[f["was"]][0], up, f["was"]))
        if f.get("resolved_in"):
            lines.append("- Resolved in: %s" % revision_link(config, f["resolved_in"]))
        lines.append("- Outcome: %s" % f["outcome"])
        lines.append("- Evidence: %s %s. The text below this list describes that revision."
                     % (how, f["checked"]))
    else:
        lines.append("- Category: [%s](%s%s.md)" % (title, up, f["category"]))
        lines.append("- Evidence: %s %s" % (how, f["checked"]))
        lines.append("- Recommended action: %s" % f["action"])
    lines += patch_lines(config, entry, rev, up)
    if f["category"] == "fix-trivial":
        for c in entry["commits"]:
            diff = c["source_diff"]
            if diff:
                lines += ["", "```diff", diff, "```"]
    lines += [END, ""]
    return "\n".join(lines)


def category_page(config, cat, entries):
    title, intro = CATEGORIES[cat]
    keys = sorted((k for k in entries if entries[k]["fields"]["category"] == cat), key=sort_key)
    lines = ["# %s" % title, "", intro, ""]
    if not keys:
        lines.append("This category is empty.")
        return "\n".join(lines) + "\n"
    resolved = cat == "resolved"
    has_patch = cat in FIX_CATEGORIES or resolved
    if resolved:
        head = ["Ticket", "Entry", "Resolved in", "Outcome", "Patch"]
    else:
        head = ["Ticket", "Entry", "Recommended action", "Evidence"] + (["Patch"] if has_patch else [])
    lines.append("| " + " | ".join(head) + " |")
    lines.append("|" + "---|" * len(head))
    for k in keys:
        e = entries[k]
        f = e["fields"]
        url = ticket_url(config, k)
        cells = [
            "[%s](%s)" % (label(k), url) if url else label(k),
            "[%s](tickets/%s.md)" % (f["title"].replace("|", "\\|"), k),
        ]
        if resolved:
            cells.append(revision_link(config, f["resolved_in"]) if f.get("resolved_in") else "")
            cells.append(f["outcome"].replace("|", "\\|"))
        else:
            cells.append(f["action"].replace("|", "\\|"))
            cells.append("%s, %s" % (f["evidence"], f["checked"]))
        if has_patch:
            patches = [c["patch"] for c in e["commits"]]
            if resolved:
                patches = sorted(patches + [p["patch"] for p in e["left"]])
            cells.append(", ".join("[%s](patches/%s)" % (n, n) for n in patches))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines) + "\n"


def readme_block(config, entries, commits, fork_only, rev, head_sha, left):
    lines = [BEGIN, ""]
    if fork_only:
        lines.append("The fork is trunk %s plus %d commits, and %d of them are patches."
                     % (rev, len(commits) + fork_only, len(commits)))
    else:
        lines.append("The fork is trunk %s plus %d commits." % (rev, len(commits)))
    if config.get("fork_url"):
        lines.append("Its head is [`%s`](%s/commits/%s)." % (head_sha[:9], config["fork_url"],
                                                           head_sha))
    else:
        lines.append("Its head is `%s`." % head_sha[:9])
    if left:
        lines.append("`patches/` also has %d patches that the series does not include, because "
                     "trunk has their fixes or the fork withdrew them." % left)
    lines += ["", "| Category | Entries |", "|---|---|"]
    for cat, (title, _) in CATEGORIES.items():
        n = sum(1 for e in entries.values() if e["fields"]["category"] == cat)
        lines.append("| [%s](%s.md) | %d |" % (title, cat, n))
    if config.get("uninvestigated"):
        lines += ["", "%d more open tickets are still to be investigated, and those about the mcs51 "
                      "port are investigated first." % config["uninvestigated"]]
    lines += ["", END]
    return "\n".join(lines)


class Output:
    def __init__(self, check):
        self.check = check
        self.stale = []

    def write(self, path, text):
        old = None
        if os.path.exists(path):
            old = open(path, encoding="utf-8").read()
        if old == text:
            return
        self.stale.append(os.path.relpath(path, ROOT))
        if not self.check:
            with open(path, "w", encoding="utf-8") as f:
                f.write(text)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--fork", required=True, help="path of a clone of the fork")
    ap.add_argument("--base", default="upstream/trunk")
    ap.add_argument("--head", default="main")
    ap.add_argument("--triage", help="directory of the working notes, to count open tickets")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--left", action="append", default=[], metavar="NAME=STATE",
                    help="the commit of patches/NAME left the series; STATE is the trunk revision "
                         "that has the fix, such as r17307, or 'withdrawn'")
    args = ap.parse_args()

    config = json.load(open(os.path.join(ROOT, "config.json"), encoding="utf-8"))
    entries = load_entries()
    commits, fork_only = series(args.fork, args.base, args.head)
    base_msg = git(args.fork, "log", "-n", "1", "--format=%B", args.base).stdout
    m = re.search(r"git-svn-id: \S+@(\d+)", base_msg)
    rev = "r" + m.group(1) if m else git(args.fork, "rev-parse", "--short", args.base).stdout.strip()
    head_sha = git(args.fork, "rev-parse", args.head).stdout.strip()

    # Names are permanent, so a run that would assign a wrong name writes nothing.
    pdir = os.path.join(ROOT, "patches")
    names = load_names(pdir)
    stop = []
    for spec in args.left:
        name, _, state = spec.partition("=")
        if name not in names:
            stop.append("--left %s: patches/%s does not have this name" % (spec, NAMES))
        elif not re.fullmatch(r"withdrawn|r\d+", state):
            stop.append("--left %s: the state is a revision such as r17307, or withdrawn" % spec)
        else:
            names[name]["state"] = state
    out_of_series = {r["subject"]: n for n, r in names.items() if r["state"] != "series"}
    subjects = collections.Counter(c["subject"] for c in commits)
    for c in commits:
        if c["key"] is None:
            stop.append("commit %s does not have a [tracker #num] prefix: %s"
                        % (c["sha"][:9], c["subject"]))
        if subjects[c["subject"]] > 1:
            stop.append("commit %s has the subject of another commit: %s"
                        % (c["sha"][:9], c["subject"]))
        if c["subject"] in out_of_series:
            stop.append("commit %s has the subject of patches/%s, which has the state %s. Give the "
                        "commit another subject, or set the state to series in patches/%s."
                        % (c["sha"][:9], out_of_series[c["subject"]],
                           names[out_of_series[c["subject"]]]["state"], NAMES))
    if not stop:
        for c in commits:
            c["text"] = git(args.fork, "format-patch", "--stdout", "--zero-commit",
                            "--no-signature", "-1", c["sha"]).stdout
            c["source_diff"] = source_diff(args.fork, c["sha"])

        def same_diff(name, c):
            path = os.path.join(pdir, name)
            if not os.path.exists(path):
                return False
            old = patch_id(args.fork, open(path, encoding="utf-8").read())
            return old is not None and old == patch_id(args.fork, c["text"])

        for name in assign_names(commits, names, same_diff):
            r = names[name]
            stop.append("patches/%s: its commit %s is not in %s..%s: %s"
                        % (name, r["sha"][:9], args.base, args.head, r["subject"]))
        if stop:
            stop.append("For each of these patches, give --left NAME=rNNNNN when trunk has the "
                        "fix since that revision, or --left NAME=withdrawn when the fork dropped "
                        "the commit. When the commit has a new subject and a new diff, edit the "
                        "subject in patches/%s." % NAMES)
    if stop:
        for line in stop:
            print("STOP: " + line)
        sys.exit("nothing was written")

    problems = []
    for c in commits:
        if c["key"] in entries:
            entries[c["key"]]["commits"].append(c)
        else:
            problems.append("commit %s: no entry tickets/%s.md" % (c["sha"][:9], c["key"]))
    find_requirements(args.fork, args.base, commits)
    left = []
    for name, r in sorted(names.items(), key=name_order):
        if r["state"] == "series":
            continue
        key = subject_key(r["subject"])
        left.append({"patch": name, "sha": r["sha"], "state": r["state"], "key": key})
        if not os.path.exists(os.path.join(pdir, name)):
            problems.append("patches/%s is in %s, and the file is missing" % (name, NAMES))
        if key in entries:
            entries[key]["left"].append(left[-1])
        else:
            problems.append("patches/%s: no entry tickets/%s.md" % (name, key))
    for k, e in entries.items():
        other = e["fields"].get("patch_of")
        if other:
            e["commits"] = [c for c in commits if c["key"] == other]
            e["left"] = [p for p in left if p["key"] == other]
        need = e["fields"].get("requires")
        for c in e["commits"]:
            for d in commits:
                if need and d["key"] == need and d["patch"] not in c["needs"] and d is not c:
                    c["needs"] = c["needs"] + [d["patch"]]
    for k, e in entries.items():
        cat = e["fields"]["category"]
        if cat in FIX_CATEGORIES and not e["commits"]:
            problems.append("tickets/%s.md is in a fix category and does not have a commit in "
                            "the series" % k)
        # An entry that trunk made "resolved" or "fixed-upstream" can keep a commit of the
        # series, which then has the tests that upstream did not take.
        if e["commits"] and cat not in FIX_CATEGORIES + ("resolved", "fixed-upstream"):
            problems.append("tickets/%s.md has commits and category %s" % (k, cat))

    out = Output(args.check)
    for c in commits:
        out.write(os.path.join(pdir, c["patch"]), c["text"])
    out.write(os.path.join(pdir, "series"), "".join(c["patch"] + "\n" for c in commits))
    out.write(os.path.join(pdir, NAMES), NAMES_HEADER + "".join(
        "%s\t%s\t%s\t%s\n" % (name, r["sha"], r["state"], r["subject"])
        for name, r in sorted(names.items(), key=name_order)))
    known = set(names) | {"series", NAMES}
    for name in sorted(os.listdir(pdir)):
        if name not in known:
            problems.append("patches/%s is not a name of %s" % (name, NAMES))
    if args.triage:
        config["uninvestigated"] = count_uninvestigated(args.triage, entries)
        out.write(os.path.join(ROOT, "config.json"), json.dumps(config, indent=2) + "\n")
    for k, e in entries.items():
        block = entry_block(config, k, e, rev, "../../")
        out.write(e["path"], e["front"] + block + "\n" + e["body"])
    for cat in CATEGORIES:
        out.write(os.path.join(ROOT, cat + ".md"), category_page(config, cat, entries))
    readme = os.path.join(ROOT, "README.md")
    text = open(readme, encoding="utf-8").read()
    if BEGIN not in text or END not in text:
        sys.exit("README.md lacks the generated block markers")
    before, rest = text.split(BEGIN, 1)
    after = rest.split(END, 1)[1]
    out.write(readme, before + readme_block(config, entries, commits, fork_only, rev, head_sha,
                                            len(left)) + after)

    for p in problems:
        print("PROBLEM: " + p)
    for s in out.stale:
        print(("out of date: " if args.check else "wrote ") + s)
    print("%d entries, %d commits on %s, %d patches that left the series"
          % (len(entries), len(commits), rev, len(left)))
    sys.exit(1 if problems or (args.check and out.stale) else 0)


if __name__ == "__main__":
    main()
