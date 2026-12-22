# ArriveBCN

Source for [arrivebcn.com](https://arrivebcn.com): clear, checked guides to newcomer paperwork in Barcelona.

- Built with MkDocs Material, deployed to GitHub Pages by GitHub Actions on every push to `main`.
- `docs/guides/`: rules that apply across Spain.
- `docs/barcelona/`: Barcelona-specific steps.
- `docs/tool/`: the "What do I need?" planner.

Run locally: `pip install mkdocs-material && mkdocs serve`

## Link checking

A GitHub Action checks every link daily. If any link returns an error, it opens one **Broken links** issue, or updates the one already open. Timeouts alone (slow sites such as the DGT) don't open an issue.

These sites block automated checkers, so they are excluded from the daily check. Open them by hand once a month. All www.inclusion.gob.es links (Ministry of Inclusion information sheets, used on the Visas and Renewals guides) are excluded too: spot-check those pages monthly as well. The six Ministry of Inclusion pages in `sources.yml` are marked `manual: true`, so the daily page monitor skips them too.

- https://bcnroc.ajuntament.barcelona.cat/items/7cd43263-9d0c-4c16-8400-e36201cbb86d (regularisation guide, applicants)
- https://bcnroc.ajuntament.barcelona.cat/items/10db147c-e0aa-4f78-a28f-77baffe90751 (regularisation guide, employers)
- https://www.inclusion.gob.es/en/brexit (British nationals)
- https://revista.seg-social.es/-/guia-para-darte-de-alta-en-la-seguridad-social-como-trabajador-autonomo (autónomo guide)
- https://www.interior.gob.es/opencms/gl/detalle/articulo/La-Policia-Nacional-desarticula-un-grupo-criminal-dedicado-a-estafar-con-la-venta-de-citas-falsas-para-tramites-de-extranjeria/ (appointment guide)
- https://www.linkedin.com/company/arrivebcn/ (footer and About page; LinkedIn blocks automated checkers)
- https://www.amb.cat/en/web/mobilitat/mitjans-transport/moto-compartida (Getting around guide, motorbike sharing; AMB returns 403 to automated checkers)
- https://www.uber.com/ (Getting around guide, Useful apps table; Uber returns 406 to automated checkers)
- https://www.exteriores.gob.es/en/EmbajadasConsulados/Paginas/index.aspx and the /es/ version (Renewals guide, consulate list; returns 403 to automated checkers since 14 Dec 2026)
- https://www.barcelonactiva.cat/ (Starting a business guide, OAE bullet; returns 503 to automated checkers since 15 Dec 2026; replaced the dead empreses.barcelonactiva.cat links)

## Official-page change check

A GitHub Action (`.github/workflows/watch-sources.yml`) runs every morning. For each page in `sources.yml` it downloads the page, keeps the main text, and compares it with the saved copy in `snapshots/`.

- **Page changed:** the new copy is saved (so `snapshots/` keeps a dated history) and an issue titled "Official page changed: …" shows the removed and added lines and which guide is affected.
- **Page unreachable 3 days in a row:** an issue titled "Official page unreachable: …".
- **Noise:** to ignore a line that changes for no reason, add an `ignore:` list of patterns to that source in `sources.yml`.

To cut false alarms, the check ignores "today's date" lines that some sites print on every page, and skips a page if the site serves it in a different language from the saved copy.

**AI impact notes.** When a page has changed, `scripts/impact_notes.py` sends the change, the linked guide and the planner steps that use that guide to Claude (Haiku). Claude adds a draft note to the issue: whether the change is *substantive* or *cosmetic*, what changed, which guide sections and planner steps it affects, and a suggested edit. The issue gets a matching label. Nothing is published automatically: every change is reviewed by a person. It needs an `ANTHROPIC_API_KEY` repository secret; without one, issues are opened as before. To try it on a past change without opening an issue, run the *Test the AI impact note on a past change* workflow.

To watch a new official page, add it to `sources.yml`.
