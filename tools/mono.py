"""The STJ's monocratic decisions: eight repos, lexifina/brazil-stj-monocraticas-<section>-<2021-2023|2024-2026>-caselaw,
filled by appending batches (a month of decisions at a time) of parse.py's mono-stj-<section> groups, rendered exactly as
build.py renders acórdãos (one file and one commit per decision, Kind: court, the overlay and decision-index.tsv), then
one Lexifina documentation commit per batch, pushed in steps of at most 40,000 commits. A repo that does not exist yet is
started by its first batch. Used by mono_loop.py (the build) and nightly.py (the appends after it)."""
from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import time
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
YEAR_FILE = re.compile(r'\.\d{4}\.jsonl$')
_s = importlib.util.spec_from_file_location('br_build_m', HERE / 'build.py')
B = importlib.util.module_from_spec(_s)
_s.loader.exec_module(B)
SECTIONS = {'primeira-secao': ('the Primeira Seção', 'public law: the ministers of the 1st and 2nd Turmas'),
            'segunda-secao': ('the Segunda Seção', 'private law: the ministers of the 3rd and 4th Turmas'),
            'terceira-secao': ('the Terceira Seção', 'criminal law: the ministers of the 5th and 6th Turmas'),
            'corte-especial': ('the Corte Especial and the Presidency', 'the Presidency and Vice-Presidency (such as their rulings on '
                               'inadmissible appeals) and ministers whose chamber is not known')}


def period(day: str) -> str:
    return '2021-2023' if day[:4] <= '2023' else '2024-2026'


def repo_of(group: str, day: str) -> str:
    """mono-stj-segunda-secao + 2024-05-06 -> stj-monocraticas-segunda-secao-2024-2026"""
    return f"stj-monocraticas-{group.removeprefix('mono-stj-')}-{period(day)}"


def git(repo, *args, inp=None, check=True):
    r = subprocess.run(['git', '-C', str(repo), *args], input=inp, capture_output=True)
    if check and r.returncode:
        raise RuntimeError(f'git {args[0]} in {Path(repo).name}: {r.stderr.decode(errors="replace")[-400:]}')
    return r.stdout.decode('utf-8', errors='replace')


def cat_files(repo, rev, paths) -> dict:
    """The text of many files at one revision, by one git cat-file --batch ('' for a file not there)."""
    if not paths:
        return {}
    r = subprocess.run(['git', '-C', str(repo), 'cat-file', '--batch'], input=''.join(f'{rev}:{p}\n' for p in paths).encode('utf-8'),
                       capture_output=True)
    out, buf, i = {}, r.stdout, 0
    for p in paths:
        nl = buf.index(b'\n', i)
        head = buf[i:nl].split()
        if len(head) == 2 and head[1] == b'missing':
            out[p], i = '', nl + 1
            continue
        size = int(head[2])
        out[p] = buf[nl + 1:nl + 1 + size].decode('utf-8')
        i = nl + 2 + size
    return out


def doc_files(name, mark, by_pub, first, last, n_refs, miss, today, fetched) -> dict:
    sec, per = re.match(r'stj-monocraticas-(.+)-(\d{4}-\d{4})$', name).groups()
    where, what = SECTIONS[sec]
    gl = f'brazil/{name}/caselaw'
    docs = {}
    docs['corpus.json'] = json.dumps({
        'corpus': f'br/{name}/caselaw', 'path': gl,
        'name': f'Case law: Brazil, Superior Tribunal de Justiça, monocratic decisions, {where}, published {per}',
        'label': f'Brazil case law (STJ monocratic decisions, {where}, {per})', 'language': 'pt', 'kind': 'judgments', 'history': 'in-force',
        'coverage': f'{mark} monocratic decisions of the STJ ({what}) published in the Diário da Justiça from {first} to {last}, with their full '
                    f'text, one file and one commit each, dated the day decided ({by_pub} by the day published, where the text gives no date); '
                    f'{n_refs} citations of law linked to brazil-law.',
        'history_from': first, 'record_to': fetched, 'checked_on': today,
        'record_note': 'Court decisions, not laws: every commit is Kind: court. In-force is the day decided (the closing "Brasília, <date>" of '
                       'the decision), or the day published where the text gives none (Date-basis: published). Monocratic decisions only '
                       '(decisões terminativas, as the ministers\' offices mark them); the acórdãos are in the four brazil-stj-<section>-caselaw '
                       'repos. The portal\'s íntegras of the Diário da Justiça start in January 2021; its separate 2008-2020 dataset is not '
                       'fetched (about 12 hours at the portal\'s 10 s crawl delay); for February to April 2022 it publishes the metadata but '
                       'no texts, so those months are missing.',
        'in_force_trailer': 'In-force', 'correction_trailer': 'Corrected', 'dates': {'commit': 'decided', 'time': '12:00 America/Sao_Paulo'},
        'licence': 'CC BY', 'credit': B.CREDIT, 'terms': B.TERMS,
        'source': {'publisher': 'Superior Tribunal de Justiça, Portal de Dados Abertos (dadosabertos.web.stj.jus.br)',
                   'url': B.DATASET_URL.format('integras-de-decisoes-terminativas-e-acordaos-do-diario-da-justica'), 'fetched': fetched,
                   'licence': 'Creative Commons Attribution (CC BY), as the portal states for the dataset; court decisions are also outside '
                              'copyright under Art. 8, IV of Lei 9.610/1998', 'credit': B.CREDIT, 'terms': B.TERMS},
        'overlay': {'path': f'judgments/{B.LAW_CORPUS}/<act>/<art>.jsonl', 'law_corpus': B.LAW_CORPUS}}, ensure_ascii=False, indent=2) + '\n'
    docs['README.md'] = f"""# Brazilian case law: Superior Tribunal de Justiça, monocratic decisions, {where}, {per}

Part of [lexifina/global-law](https://github.com/lexifina/global-law), one git history for every country's law: this is the case law of the Superior Tribunal de Justiça (monocratic decisions, {where}, {per}), Brazil, which global-law reads at `{gl}/`.

Every monocratic decision (decisão monocrática terminativa) of the STJ's {what}, published in the Diário da Justiça in
{per}, that the STJ's open-data portal publishes with its full text, as a git history: one file per decision, one commit
per decision. {mark:,} decisions from {first} to {last}, as the portal held them on {fetched}; {mark - by_pub:,} dated the
day decided (the closing "Brasília, 1º de outubro de 2026"), {by_pub:,} the day published, where the text gives no date.
The acórdãos (the chambers' judgments) are in lexifina/brazil-stj-<section>-caselaw.

## Questions as git commands

| Question | Command |
|---|---|
| A decision | `cat decisions/<year>/<month>/<day>/<Class>-<number>-<document>.md` (decisions published January to March 2021: `decisions/2021/<class>/...`) |
| By process | `grep -hP '^AREsp 2.123.456\\t' decision-index-*.tsv` · `git log --grep='^Docket: AREsp 2.123.456$' --stat` |
| Decisions in a window | `git log --since=2024-03-01 --until=2024-03-31 --format='%ad %an' --date=short` |
| Decisions applying art. 1.022 of the CPC | `cat judgments/brazil/national/acts/codigo-de-processo-civil/art-1022.jsonl` |
| Who wrote a line? | `git blame decisions/...` |

## Dates, authors, sections
The commit date is noon Brasília on the day decided (`In-force:`, `Decided:`) or, where the text gives no date, the day
published (`Date-basis: published`); `Published:` is always the publication day. The author is the STJ and the process.
A decision is filed under the section its minister sat in that month (read from the minister's acórdãos); the
Presidency's and ministers' whose chamber is not known are filed with the Corte Especial. These are court rulings, not
laws: every commit is `Kind: court`.

## The judgment overlay
Filed by year, as is the decision index (`judgments/<law>/<article>.<year>.jsonl`, `decision-index-<year>.tsv`), so
that no file outgrows GitHub's 100 MB. As in the acórdão repos: citations in the text ("art. 1.022 do CPC", "art. 5º, LV, da CF", "art. 33 da Lei n.
11.343/2006"), kept where they land on an article file brazil-law holds, each row pinned to the article's version on the
day decided. {n_refs:,} are linked.

## Source and licence
From the STJ's open-data portal, dataset "Íntegras de Decisões Terminativas e Acórdãos do Diário da Justiça", under the
Creative Commons Attribution licence (CC BY). Credit: {B.CREDIT}. Court decisions are also excluded from copyright in
Brazil (Lei 9.610/1998, art. 8, IV). Use is also under the STJ's Termo de Uso - Dados Abertos ({B.TERMS_URL}), accepted
for Lexifina. Cases under judicial secrecy are not published. The arrangement of this repository is dedicated to the
public domain under CC0 1.0.

## What it does not show
Decisions published before January 2021 (the portal's separate 2008-2020 dataset is not fetched: about 12 hours at its
10 s crawl delay), February to April 2022 (the portal has their metadata but no texts), decisions whose text the
portal's daily file lacks, and links to acts brazil-law does not yet hold (counted in unresolved.csv).
"""
    docs['unresolved.csv'] = 'citations of law with no article linked (act or article not in brazil-law, or later than the decision)\n' + str(miss) + '\n'
    docs['REPRODUCE.md'] = f"""# Reproducing this repository

Input: the STJ open-data íntegras (metadadosAAAAMMDD.json and the day's text zip), fetched by `tools/fetch.py` (dataset pages
read as HTML, one request start per 10 seconds as robots.txt asks; the CKAN API is not used, robots.txt disallows it),
under the dataset's CC BY licence and the STJ's Termo de Uso - Dados Abertos ({B.TERMS_URL}, accepted); parsed by
`tools/parse.py --with-monocratic` (group mono-stj-{sec}); brazil-law `main` for the overlay (`tools/br_index.py`). The
decisions were appended a month at a time by `tools/mono.py` (from `mono_loop.py`), and later ones by `tools/nightly.py`, each
batch with a documentation commit. Gives {mark:,} decision commits.
"""
    for f in ('fetch.py', 'parse.py', 'build.py', 'br_index.py', 'mono.py', 'nightly.py'):
        docs[f'tools/{f}'] = (HERE / f).read_text(encoding='utf-8')
    return docs


def append(repo: Path, recs: list, res, ver, today: str, fetched: str, log=print) -> tuple[int, int]:
    """Append decisions (parse.py rows, any order) to one monocratic repo, then its documentation commit; push."""
    name = repo.name
    if not (repo / '.git').exists():
        repo.mkdir(parents=True, exist_ok=True)
        git(repo, 'init', '-q', '-b', 'main')
        git(repo, 'remote', 'add', 'origin', f'https://github.com/lexifina/brazil-{name}-caselaw.git')
    head = git(repo, 'rev-parse', '--verify', '-q', 'refs/heads/main', check=False).strip()
    index, old_docs = {}, {}
    if head:
        idx_files = ['decision-index.tsv'] + [f'decision-index-{y}.tsv' for y in range(2000, 2051)]
        for l in (l for t in cat_files(repo, head, idx_files).values() for l in t.splitlines()[1:]):
            ref, _, p = l.partition('\t')
            index.setdefault(ref, p)
    w, overlay, new_refs, n_new, n_cor, miss = [], {}, [], 0, 0, 0
    have_paths = {}
    seqs = [f"STJ {r['seq']}" for r in recs]
    if head:
        have_paths = {s: index[s] for s in seqs if s in index}
        olds = cat_files(repo, head, sorted(set(have_paths.values())))
    for r in sorted(recs, key=lambda r: (B.day_of(r), r['processo'] or '', r['seq'])):
        have = have_paths.get(f"STJ {r['seq']}")
        extra = (f'Corrected: {today}',) if have else ()
        day, path, body, author, email, msg, rows, refs, m = B.render(r, res, ver, extra, layout='day')
        if day > today:
            continue
        if have:
            if olds.get(have, '').encode('utf-8') == body:
                continue
            path, n_cor = have, n_cor + 1
        else:
            n_new += 1
            miss += m
            new_refs += [x + '\t' + path for x in refs]
            for p, row in rows:
                overlay.setdefault(p, []).append(row)
        ts = B.stamp(day, 0)
        w.append(b'commit refs/heads/main\nauthor %s <%s> %d -0300\ncommitter %s %d -0300\n' % (author.encode('utf-8'), email.encode(), ts, B.COMMITTER, ts))
        w.append(b'data %d\n%s\n' % (len(msg), msg))
        if len(w) == 2 and head:
            w.append(b'from %s\n' % head.encode())
        w.append(b'M 100644 inline %s\ndata %d\n%s\n' % (path.encode('utf-8'), len(body), body))
        have_paths[f"STJ {r['seq']}"] = path
    if not w:
        return 0, 0
    # The overlay and the decision index are filed by year (judgments/<law>/<art>.<year>.jsonl, decision-index-<year>.tsv):
    # one file for all years outgrows GitHub's 100 MB (art. 105 of the Constitution). A repo still holding the single
    # files has them moved into the yearly ones by this commit.
    files, deleted = {}, []
    tree = git(repo, 'ls-tree', '-r', '--name-only', head).splitlines() if head else []
    single_over = [p for p in tree if p.startswith('judgments/') and p.endswith('.jsonl') and not YEAR_FILE.search(p)]
    single_index = 'decision-index.tsv' in tree
    over_new = defaultdict(list)  # yearly file -> new rows
    for p, rows_ in overlay.items():
        for x in rows_:
            over_new[f"judgments/{B.LAW_CORPUS}/{p[:-3]}.{x['decided'][:4]}.jsonl"].append(x)
    index_new = defaultdict(list)
    for x in new_refs:
        index_new[f"decision-index-{x.rsplit(chr(9), 1)[1].split('/')[1]}.tsv"].append(x)  # decisions/<year>/...
    olds = cat_files(repo, head, sorted(set(single_over) | set(over_new)) + ['decision-index.tsv', 'unresolved.csv']
                     + sorted(index_new) + [f'decision-index-{y}.tsv' for y in range(2000, 2051)]) if head else {}
    for p in single_over:  # move the single files' rows into the yearly ones
        for l in olds.get(p, '').splitlines():
            if l.strip():
                x = json.loads(l)
                over_new[f"{p[:-len('.jsonl')]}.{x['decided'][:4]}.jsonl"].append(x)
        deleted.append(p)
    if single_index:
        for l in olds.get('decision-index.tsv', '').splitlines()[1:]:
            index_new[f"decision-index-{l.rsplit(chr(9), 1)[1].split('/')[1]}.tsv"].append(l)
        deleted.append('decision-index.tsv')
    for rel, add in over_new.items():
        allr = [json.loads(l) for l in olds.get(rel, '').splitlines() if l.strip()] + add
        allr.sort(key=lambda x: (x['decided'], x['citation'], x['decision']))
        files[rel] = ''.join(json.dumps(x, ensure_ascii=False, sort_keys=True) + '\n' for x in allr)
    for rel, add in index_new.items():
        old = olds.get(rel, 'reference\tpath\n').splitlines()
        files[rel] = 'reference\tpath\n' + ''.join(x + '\n' for x in sorted(set(old[1:] + add)))
    miss += int((re.findall(r'\d+', olds.get('unresolved.csv', '')) or ['0'])[-1])
    now = int(time.time())
    # counts for the documentation, over what the repo will hold (its old history plus this batch)
    days = [d for d in (git(repo, 'log', head, '--grep=^Kind: court$', '--format=%(trailers:key=In-force,valueonly)').split() if head else []) if d]
    days += [B.day_of(r) for r in recs if f"STJ {r['seq']}" not in index]
    by_pub = (int(git(repo, 'rev-list', '--count', head, '--grep=^Date-basis: published').strip() or 0) if head else 0) + \
        sum(1 for r in recs if f"STJ {r['seq']}" not in index and not r.get('decided'))
    n_refs = sum(l.count('\n') for l in files.values() if False)  # replaced below
    n_refs = (sum(int(l.rsplit(':', 1)[1]) for l in git(repo, 'grep', '-c', '', head, '--', 'judgments').splitlines() if ':' in l) if head else 0) \
        + sum(len(v) for v in overlay.values())
    files.update(doc_files(name, len(days), by_pub, min(days), max(days), n_refs, miss, today, fetched))
    msg = f'Documentation: overlay, decision index, README and corpus.json for {n_new} new and {n_cor} corrected decisions\n'.encode()
    w.append(b'commit refs/heads/main\nauthor Lexifina <corpus@lexifina.com> %d +0000\ncommitter %s %d +0000\n' % (now, B.COMMITTER, now))
    w.append(b'data %d\n%s\n' % (len(msg), msg))
    for rel in deleted:
        w.append(b'D %s\n' % rel.encode('utf-8'))
    for rel in sorted(files):
        b = files[rel].encode('utf-8')
        w.append(b'M 100644 inline %s\ndata %d\n%s\n' % (rel.encode('utf-8'), len(b), b))
    w.append(b'done\n')
    git(repo, 'fast-import', '--quiet', '--done', inp=b''.join(w))
    shas = git(repo, 'rev-list', '--reverse', f'{head}..refs/heads/main' if head else 'refs/heads/main').split()
    for ref in shas[39999::40000] + ['main']:  # pushes of at most 40,000 commits
        for i in range(5):
            pr = subprocess.run(['git', '-C', str(repo), '-c', 'http.postBuffer=1048576000', 'push', '-q', 'origin', f'{ref}:refs/heads/main'],
                                capture_output=True)
            if not pr.returncode:
                break
            time.sleep(30 * (i + 1))
        else:
            raise RuntimeError(f'push {name}: {pr.stderr.decode(errors="replace")[-300:]}')
    log(name, f'{n_new} new, {n_cor} corrected, pushed')
    return n_new, n_cor
