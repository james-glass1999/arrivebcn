# ArriveBCN

Source for [arrivebcn.com](https://arrivebcn.com): clear, checked guides to newcomer paperwork in Barcelona.

- Built with MkDocs Material, deployed to GitHub Pages by GitHub Actions on every push to `main`.
- `docs/guides/`: rules that apply across Spain.
- `docs/barcelona/`: Barcelona-specific steps.
- `docs/tool/`: the "What do I need?" planner.

Run locally: `pip install mkdocs-material && mkdocs serve`

## Link checking

A GitHub Action checks every link daily and opens an issue if one breaks.

These sites block automated checkers, so they are excluded from the daily check. Open them by hand once a month. All www.inclusion.gob.es links (Ministry of Inclusion information sheets, used on the Visas and Renewals guides) are excluded too: spot-check those pages monthly as well.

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

To watch a new official page, add it to `sources.yml`.
