# FiDA Tracker — File 2023/0205 (COD)

A personal, open tracker for **FiDA**, the proposal for a regulation on a framework for **Financial Data Access**. Strand: access to
customer data in finance — data holders and data users, permission dashboards, data sharing schemes, financial information service
providers, supervision.

> **Built from the [EU legislative-tracker template](https://github.com/frankdevlabs/eu-legislative-tracker-template).**
> The file this repo follows is set once in [`tracker.yaml`](tracker.yaml).

> **Scope.** This repo tracks **one file only: `2023/0205 (COD)`** — Commission proposal
> **COM(2023) 360 final** of 2023-06-28.
> It is **not** the third payment services directive (`2023/0209 (COD)`) and **not** the payment services regulation
> (`2023/0210 (COD)`), which the Commission proposed on the same day. See [`tracker.yaml`](tracker.yaml) (`file_id` vs
> `keep_apart`) and [related instruments](docs/instruments/related-instruments.md) for why they are kept apart.

**Current status:** the Commission announced on 4 November 2026 that it intends to withdraw the proposal. The withdrawal is not formal
yet. Until then the Council (mandate of 4 December 2024) and Parliament (report of 30 April 2024) have positions, but no agreement. Full
snapshot in **[`STATUS.md`](STATUS.md)**.

---

## How this repo is organised

The repo deliberately separates three layers so that links stay stable over time:

| Layer | Folder | What it is | Mutable? |
|---|---|---|---|
| **Primary sources** | [`sources/`](sources/) | Register of every official document, with links to authoritative copies | append-only |
| **Operative-text extracts** | [`extracts/`](extracts/) | Diffable plain-text of the operative articles, for `git diff` across versions — [`commission/`](extracts/commission/) is the Commission base text, [`council/`](extracts/council/) the Council mandate, [`parliament/`](extracts/parliament/) the report of Parliament | versioned |
| **Analysis** | [`docs/`](docs/) | The human-readable analysis that links *to* the layers above | living |

### Navigation

- **`STATUS.md`** — where the file stands right now (one screen).
- **[`TIMELINE.md`](TIMELINE.md)** — full chronology, every entry linked to a source.
- **[`docs/summary.md`](docs/summary.md)** — the plain-language summary.
- **[`docs/what-changed.md`](docs/what-changed.md)** — current law, the proposal and both mandates, per provision.
- **[`docs/commission-proposal.md`](docs/commission-proposal.md)** — digest of the Commission proposal's explanatory memorandum.
- **[`docs/advisory/`](docs/advisory/)** — the opinions of the EDPS, EDPB, ECB and EESC.
- **[`docs/institutional-positions.md`](docs/institutional-positions.md)** — Commission vs Council vs Parliament comparison table.
- **[`docs/member-state-positions.md`](docs/member-state-positions.md)** — the Netherlands and the discussion in the Council.
- **[`docs/fault-lines.md`](docs/fault-lines.md)** — the contested issues.
- **[`docs/stakeholders.md`](docs/stakeholders.md)** — industry and consumer positions.
- **[`docs/provisions/`](docs/provisions/)** — one file per tracked provision.
- **[`docs/instruments/`](docs/instruments/)** — what changes per amended instrument, and what remains without FiDA.
- **Dutch memo** (private; needs access) — [Memo FiDA: stand van zaken 31 december 2026](https://claude.ai/artifact/RzU1R5gw4heiPxFqaQjfot).
- **[`sources/README.md`](sources/README.md)** — the document register.
- **[`extracts/commission/`](extracts/commission/)** — base-text extracts of the Commission proposal (the diff baseline).
- **[`extracts/council/`](extracts/council/)** — operative-text extracts of the Council mandate (ST 16312/24).
- **[`extracts/parliament/`](extracts/parliament/)** — operative-text extracts of the report of Parliament (A9-0183/2024).

---

## Linking conventions

1. **Relative links only.** Never link to `github.com/...` absolute URLs inside the repo — relative
   paths survive renames, forks and a move to a private mirror.
2. **Deep-link into extracts, not PDFs.** GitHub's PDF viewer does not support reliable
   `#page=` anchors, so to point at a specific article use the markdown extract's heading anchor,
   e.g. `extracts/commission/COM-2023-360_title2-data-access.md#article-5`.
3. **Source PDFs are committed in `sources/`.** The Council documents (incl. LIMITE ones)
   are hosted in this repo for transparency and offline diffing; the register also records the
   document number, the Council register reference, and any national-parliament record or public
   mirror so provenance stays traceable. See [`NOTICE`](NOTICE) §2. The markdown extracts in
   [`extracts/`](extracts/) remain the *linkable* working copies — link `extracts/...md#anchor`,
   not `sources/...pdf#page`.

## Naming convention for documents

`<INSTITUTIONAL-ID>_<short-description>_<ISO-date>.<ext>` — the stable document number first,
ISO date last, so chronological sort always works
(e.g. `ST-16312-2024_council-mandate_2024-12-02`).

## Contributing / adding a document

Open an issue using [`.github/ISSUE_TEMPLATE/new-document.md`](.github/ISSUE_TEMPLATE/new-document.md),
or run the `register-document` skill: it adds the entry to [`data/documents.yaml`](data/documents.yaml),
regenerates the register row in [`sources/README.md`](sources/README.md), and (if it is a new compromise
text) hands transcription to the `transcribe-council-extract` skill for a matching set under
[`extracts/`](extracts/).

---

## Reusing this template for another EU file

This repo was built from the [EU legislative-tracker template](https://github.com/frankdevlabs/eu-legislative-tracker-template).
To track a different file: *Use this template* → fill `tracker.yaml` → run `python3 bootstrap.py` →
follow the template's `SETUP.md`.

## Disclaimer & licence

This is a **personal project** published in a personal capacity. It is **not legal advice** and does
**not** represent the views of any employer. See **[`DISCLAIMER.md`](DISCLAIMER.md)**.

- Original analysis and commentary in this repo: licensed under **CC BY 4.0** — see [`LICENSE`](LICENSE).
- EU documents and third-party works are **not** covered by that licence — see [`NOTICE`](NOTICE).
