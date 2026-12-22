# elbanan.github.io

Personal site of Mohamed Elbanan, MD. `src/build.py` turns `src/` into the plain
HTML at the root of this repo, and GitHub Actions deploys every push to `master`.

- **Posts:** write and publish them from the Blog tab in Artemis. They land in `src/content/posts/`.
- **Papers:** edit `src/papers.yaml`.
- **Software:** edit `projects` in `src/site.yaml`.
- **About:** edit `src/content/about.md` for the text and `src/about.yaml` for the lists.

Rebuild with `python3 src/build.py`. Don't edit the generated HTML by hand.

## Formatting in posts

Plain Markdown, plus a few patterns that get their own look:

| Write | You get |
|---|---|
| `**A whole sentence in bold.**` on its own line | A large key statement |
| `**Result: It worked.**` on its own line | A label and value row |
| `✅` and `❌` in a table | Filled and open circles |
| `### 1. Heading` | The number hangs in the margin |
| `![alt](image.png "Caption")` on its own line | A figure with a caption, click to enlarge |
| `---` | The grey step divider |
| A title with ` - ` in it | The second part becomes a subtitle |
| Three or more `##` sections | A contents list beside the post |
