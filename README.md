# ArriveBCN

Source for [arrivebcn.com](https://arrivebcn.com): clear, checked guides to newcomer paperwork in Barcelona.

- Built with MkDocs Material, deployed to GitHub Pages by GitHub Actions on every push to `main`.
- `docs/guides/`: rules that apply across Spain.
- `docs/barcelona/`: Barcelona-specific steps.
- `docs/tool/`: the "What do I need?" planner.

Run locally: `pip install mkdocs-material && mkdocs serve`

## Link checking

A GitHub Action checks every link daily and opens an issue if one breaks.

Four official sites block automated checkers, so they are excluded from the daily check. Open them by hand once a month:

- https://bcnroc.ajuntament.barcelona.cat/items/7cd43263-9d0c-4c16-8400-e36201cbb86d (regularisation guide, applicants)
- https://bcnroc.ajuntament.barcelona.cat/items/10db147c-e0aa-4f78-a28f-77baffe90751 (regularisation guide, employers)
- https://www.inclusion.gob.es/en/brexit (British nationals)
- https://revista.seg-social.es/-/guia-para-darte-de-alta-en-la-seguridad-social-como-trabajador-autonomo (autónomo guide)
