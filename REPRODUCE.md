# Reproducing this repository

Input: the STJ open-data íntegras (metadadosAAAAMMDD.json and the day's text zip), fetched by `tools/fetch.py` (dataset pages
read as HTML, one request start per 10 seconds as robots.txt asks; the CKAN API is not used, robots.txt disallows it),
under the dataset's CC BY licence and the STJ's Termo de Uso - Dados Abertos (https://bdjur.stj.jus.br/jspui/bitstream/2011/179190/Termo%20de%20Uso%20-%20Dados%20Abertos.pdf, accepted); parsed by
`tools/parse.py --with-monocratic` (group mono-stj-terceira-secao); brazil-law `main` for the overlay (`tools/br_index.py`). The
decisions were appended a month at a time by `tools/mono.py` (from `mono_loop.py`), and later ones by `tools/nightly.py`, each
batch with a documentation commit. Gives 127,645 decision commits.
