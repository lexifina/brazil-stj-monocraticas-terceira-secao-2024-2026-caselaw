# Brazilian case law: Superior Tribunal de Justiça, monocratic decisions, the Terceira Seção, 2024-2026

Part of [lexifina/global-law](https://github.com/lexifina/global-law), one git history for every country's law: this is the case law of the Superior Tribunal de Justiça (monocratic decisions, the Terceira Seção, 2024-2026), Brazil, which global-law reads at `brazil/stj-monocraticas-terceira-secao-2024-2026/caselaw/`.

Every monocratic decision (decisão monocrática terminativa) of the STJ's criminal law: the ministers of the 5th and 6th Turmas, published in the Diário da Justiça in
2024-2026, that the STJ's open-data portal publishes with its full text, as a git history: one file per decision, one commit
per decision. 305,627 decisions from 2024-01-16 to 2026-07-31, as the portal held them on 2026-11-07; -13 dated the
day decided (the closing "Brasília, 1º de outubro de 2026"), 305,640 the day published, where the text gives no date.
The acórdãos (the chambers' judgments) are in lexifina/brazil-stj-<section>-caselaw.

## Questions as git commands

| Question | Command |
|---|---|
| A decision | `cat decisions/<year>/<month>/<day>/<Class>-<number>-<document>.md` (decisions published January to March 2021: `decisions/2021/<class>/...`) |
| By process | `grep -hP '^AREsp 2.123.456\t' decision-index-*.tsv` · `git log --grep='^Docket: AREsp 2.123.456$' --stat` |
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
day decided. 1,219,347 are linked.

## Source and licence
From the STJ's open-data portal, dataset "Íntegras de Decisões Terminativas e Acórdãos do Diário da Justiça", under the
Creative Commons Attribution licence (CC BY). Credit: Superior Tribunal de Justiça (STJ), Portal de Dados Abertos, licensed under Creative Commons Attribution (CC BY). Court decisions are also excluded from copyright in
Brazil (Lei 9.610/1998, art. 8, IV). Use is also under the STJ's Termo de Uso - Dados Abertos (https://bdjur.stj.jus.br/jspui/bitstream/2011/179190/Termo%20de%20Uso%20-%20Dados%20Abertos.pdf), accepted
for Lexifina. Cases under judicial secrecy are not published. The arrangement of this repository is dedicated to the
public domain under CC0 1.0.

## What it does not show
Decisions published before January 2021 (the portal's separate 2008-2020 dataset is not fetched: about 12 hours at its
10 s crawl delay), February to April 2022 (the portal has their metadata but no texts), decisions whose text the
portal's daily file lacks, and links to acts brazil-law does not yet hold (counted in unresolved.csv).
