# elbanan.github.io

Personal site of Mohamed Elbanan, MD. `src/build.py` turns `src/` into the plain
HTML at the root of this repo, and GitHub Actions deploys every push to `master`.

- **Posts:** write and publish them from the Blog tab in Artemis. They land in `src/content/posts/`.
- **Pictures:** the first image in a post becomes its thumbnail.
- **Papers:** edit `src/papers.yaml`. Papers marked `selected: true` also appear on the home page.
- **Software:** edit `projects` in `src/site.yaml`.
- **About:** edit `src/content/about.md` for the text and `src/about.yaml` for the lists.

Rebuild with `python3 src/build.py`. Don't edit the generated HTML by hand.
