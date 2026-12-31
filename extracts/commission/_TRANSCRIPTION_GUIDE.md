# Transcription guide for Commission base-text extracts

Internal standard for every file in `extracts/commission/`: a faithful, diffable transcription of the Commission proposal
**COM(2023) 360 final** (CELEX 52023PC0360), so that
`git diff --no-index ../commission/COM-2023-360_<slice>.md ../council/ST-16312-2024_<slice>.md`
shows what a later text changes.

## Source of truth
- Proposal: `../../sources/commission/COM-2023-360_proposal_2023-06-28.pdf` (memorandum, recitals, Arts 1–36, financial statement).

Work from the file on disk, never from memory or a web summary.

## How these files were made
`com_extract.py` read the XHTML version of the Publications Office and `render_extracts.py` wrote the Markdown (both in the
`transcribe-council-extract` skill). No text was retyped. Checks: every article 1–36 and recital 1–54 is present once and in order, and the
words were compared with the committed PDF.
**Not transcribed:** the legislative financial statement at the end of the proposal PDF.

## Faithfulness rules
- Keep the proposal's own article, paragraph and point numbering, also where it skips or repeats a number.
- Keep square brackets and placeholders exactly as printed.
- Errors in the source stay as printed. They are listed in
  [`../../docs/commission-proposal.md`](../../docs/commission-proposal.md#drafting-quirks-in-the-source).

## Structure and anchors
- One file per slice in [`../../tracker.yaml`](../../tracker.yaml) `extract_slices`, named `COM-2023-360_<slice>.md`.
- Anchors: `article-N`, `recital-N`. Council and Parliament versions reuse them.
- Footnotes: `[fn N]` in the text, the footnote text at the end of the slice.
- Each file opens with a blockquote: source, date, file number, "working transcription, not an official text", link to `NOTICE`.

## Links
Relative links only. Run `python3 .claude/skills/transcribe-council-extract/linkcheck.py .` from the repo root before committing.
