# Handoff of 2026-12-07

[日本語](claude-code-handoff-2026-12-07.ja.md)

Written on 2026-12-07 at the maintainer's request, at commit `17d4e53`, by a Claude Opus 5.5 session in a cloud workspace. It follows a review of the public repositories of the kirimasim series, for which the maintainer chose the recommended direction ("おすすめで") and asked for the changes to be pushed. [CLAUDE.md](../../CLAUDE.md) holds over this note.

## What the review changed here

- The README has a table of the kirimasim series, which links every repository of the series and kirimasim's [Revisions run together](https://github.com/kurochan001/kirimasim/blob/main/docs/COMPATIBILITY.md).
- New files: `SECURITY.md` with its Japanese version, and this note.
- Not done: private vulnerability reporting, which `SECURITY.md` asks for, is still off. The session could not change the repository's settings; the maintainer turns it on there, under Code security.
- kirimasim-regress now calls this repository by its new name; it called it lsi-verification-method before.
- `python3 tools/check_docs.py` was run. The other checks of CLAUDE.md were not, as no example or tool changed.

## What is left

- H1: there is no code of conduct. The other repositories of the series use the Contributor Covenant 2.1, whose enforcement section names a contact, there an e-mail address. CLAUDE.md keeps e-mail addresses out of tracked files, so the maintainer decides first: allow that contact here, as kirimasim's rules do for `CODE_OF_CONDUCT.md`, or name another contact. Then fetch the text from the official source, as the other repositories did, or copy kirimasim's.
- H2: there is no `CONTRIBUTING.md` and no issue form. Propose what the repository accepts (for example, reports of errors in an example or a document), a `CONTRIBUTING.md` with its Japanese version, and a bilingual form in `.github/ISSUE_TEMPLATE/` with the posting policy of the series (no output of commercial simulators, no text of standards). Wait for the maintainer to approve the text.
- H3: when the "Kirimasim latest" workflow runs a release of kirimasim instead of `main`, change the row of this repository in kirimasim's compatibility table.
