# Parliament extracts — working rules

> One Parliament text is transcribed on file 2023/0205 (COD): the report of the ECON committee, **A9-0183/2024** (30 April 2024), the
> negotiating position of Parliament. It prints **one consolidated text**, so it is split per slice like the Council text: eight files
> `A9-0183-2024_<slice>.md` with anchors `article-N` and `recital-N`. The rules for discrete amendments below apply to other committee
> texts, such as the draft report (PE757.355) and the amendments (PE758.857 and PE758.858). Those are on file in
> [`../../sources/parliament/`](../../sources/parliament/) but not transcribed.

Before adding or editing any file in this directory, read
[`_TRANSCRIPTION_GUIDE.md`](./_TRANSCRIPTION_GUIDE.md) and follow it. It is the canonical standard
for transcribing **European Parliament committee texts** (draft opinions, draft reports, tabled
amendments, adopted texts).

Unlike [`../council/`](../council/) consolidated compromise texts, most EP committee texts are **discrete
numbered amendments** in two-column tables — transcribe them as tabled, do **not** consolidate, and do
**not** use `pdf_changes.py` (there are no tracked-change redlines to recover). One file per committee
document, named `<DOC-ID>_<short-desc>.md`. Use `ep_amendments.py`
(in the `transcribe-parliament-extract` skill) to extract the amendments; never retype amendment text. Read the cover
page and spot-check a sample against the PDF. Source of truth is the committed file under
[`../../sources/parliament/`](../../sources/parliament/); `doceo` bot-blocks automated fetches (HTTP
202 / AWS-WAF), so obtain the file via a browser download or non-WAF mirror first. Use explicit
`<a id="...">` HTML anchors, **not** `{#...}` heading suffixes.
