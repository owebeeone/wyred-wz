# What the wyred parts database needs from Gyldan

*Findings, 2026-12-26. Nothing in Gyldan was changed. Each gap is a proposal for
the Gyldan workspace, not approved work.*

**Method.** The four sample part records were loaded into a Shared database and read
back; record hashes matched the files. Synthetic parts were then used for lookups,
invalid data and load time.

**Versions.** First tried on `gyldan 0.0.0a6`, then every probe was repeated on
**`0.0.0a15`, the latest release**. The results below are for a15 unless stated.
"Current source" means `gyldan-wz` as checked out on this date, which already
prepares 0.1.0rc1; it was read but not run.

## What already works well

- Inheritance: a query for `Part` returns both manufacturer and generic parts.
- Typed references and allowed-value rules reject bad data.
- Parametric search over a map of limits, in one query.
- Speed is ample: with about 2,000 parts, exact lookup took 1.7 ms and a search by
  need about 4.5 ms.
- Newer releases already fixed three things that a6 lacked: `list[str]`
  declarations, searching for text inside a value, and much of the slow loading.

## Gaps, most useful first

| # | Gap | Evidence | Effect on parts | Suggested addition |
|---|---|---|---|---|
| 1 | **Graph queries ignore lists of references, silently** | Following `suppliers` or its reverse returned nothing; the same query over a single reference worked. Current source reads only single references | A search can wrongly report "no such part" | Follow list and map references, or refuse with an error |
| 2 | **No unique keys** | Two parts with the same key were both saved | The same part can exist twice | A unique property, or unique set of properties, per concept |
| 3 | **`required` is not enforced on save** | Records missing a required text value and a required reference were committed. Documented as deliberate | A part can be saved with no footprint | An optional check before commit that refuses incomplete records |
| 4 | **Records cannot be deleted** | No call in a15 or in current source. Gyldan's core requirements list it as open decision 6 | Mistaken imports stay visible forever | See "Delete" below |
| 5 | **No reviewable text form** | No export or import found in the CLI or Python layer; bulk import is listed as not exposed | Changes cannot be reviewed in git, so files must stay the master | Stable text export and import, one file per record |
| 6 | **Large transactions still slow down, though far less** | 2,000 parts (about 8,000 records) in one transaction: 13.9 s on a15, 51.5 s on a6. In batches of 50: 6.9 s | Minor now. Doubling the parts still nearly triples the time in one transaction | Low priority; load in batches |
| 7 | **Ordinary queries cannot cross a link** | `part.suppliers.code == ...` is refused; it takes two queries | Extra code for the commonest lookup | Conditions on linked records |
| 8 | **Cannot sort by a map entry** | Sorting by `limits["iout_max"]` is refused | Results cannot be ranked by a rating | Sorting by one map entry |
| 9 | **No count, limit or grouping in the Python query** | Methods absent | Convenience only | `count()` and `limit()` first |
| 10 | **Numbers have no units** | Not part of the property types | Volts and millivolts can be confused | Probably an application convention, not a Gyldan feature |

## Delete

Gianni's intended meaning (2026-12-26): deleting a record does not remove it from
the database. The record stops being visible after that transaction, and earlier
versions still show it. This fits Gyldan's existing history model.

To settle in Gyldan's own design:

- What a reference to a deleted record does. Parts would want deletion **refused**
  while anything still refers to the record, as with a footprint in use.
- Whether a deleted record can be restored, and whether its key can be used again.
- What an overlay sees when its parent deletes a record it has edited.

## How wyred works around them now

Agreed 2026-12-26: work around the gaps behind a replaceable interface, and expect
to throw that code away once Gyldan improves.

- Gap 1 and 7: supplier codes are stored as text on the part, and the concept graph
  is expanded in wyred before the query.
- Gaps 2, 3 and 4: the files are checked first, and the index is rebuilt each time.
- Gap 5: the files are the master copy.
- Gap 6: records are loaded 50 at a time.

## Suggested order

Start with 1, because it gives wrong answers without an error. Then 2 and 3, which
make Gyldan safe to hold parts. Then 4 and 5, which decide whether Gyldan could
ever be the master copy. The rest are convenience and speed.

## Limits of this trial

One machine and one user. Load times are single runs with small synthetic records.
The a15 load times were taken while other probes ran,
so they may be slightly high. Working branches, merging, concurrent use and
recovery were not tested.
