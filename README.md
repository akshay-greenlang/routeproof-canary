# RouteProof Canary

**Which routes would change classification after an RPKI validator upgrade?**

RouteProof Canary compares two sets of route origin authorisations against one fixed routing snapshot. It shows which routes change state and the records behind each change.

**Status · v0.1 · Offline research prototype.** This version runs on synthetic IPv4 and IPv6 examples. It uses only the Python standard library, makes no network requests and never connects to a router.

## Same totals, six changed routes

In the [12-route example](results/transitions.csv), both views report four Valid, four Invalid and four NotFound routes. A comparison of totals would miss **six changed classifications**.

Each row shows where a route started. Each column shows where it ended. The bold diagonal counts routes that stayed in the same state.

| Baseline ↓ / Candidate → | Valid | Invalid | NotFound | Total |
|---|---:|---:|---:|---:|
| Valid | **2** | 1 | 1 | 4 |
| Invalid | 1 | **2** | 1 | 4 |
| NotFound | 1 | 1 | **2** | 4 |
| **Total** | **4** | **4** | **4** | **12** |

Take `192.0.2.32/27`, announced by `AS64497`. The baseline authorises that origin. The candidate's only covering record authorises `AS64511` instead. The route moves from **Valid to Invalid**. Meanwhile, `198.51.100.32/27` from `AS64499` moves from **Invalid to Valid**, cancelling the difference in the totals.

[Inspect the covering records](results/evidence.json) or [see the generated inputs](results/scenarios.json).

## Try it in two minutes

**Without Python.** Download and extract the repository, then open [Review.html](Review.html) locally in a browser. Expand a route to compare the records behind its two classifications. Clear **Show only changed pairs** to see all twelve routes.

**With Python.** Run these commands from the repository root. The recorded run used CPython 3.12.16. Substitute `python3` for `python` if needed.

```sh
python canary.py
python -m unittest -v
python crosscheck.py
python review.py
```

| Scenario | What changes | Expected decision |
|---|---|---|
| `equivalent` | Rows are reordered and one is duplicated | No change · 0 of 12 |
| `off_snapshot` | A new record covers none of the sampled routes | No change · 0 of 12 |
| `balanced` | Six routes change state while totals stay equal | Review · 6 of 12 |
| `unmatched_context` | The two views are declared incomparable | Indeterminate · comparison withheld |

[canary.py](canary.py) regenerates the JSON and CSV files in [results](results/). The source examples live in `fixture()` and `cases()`. Editing the generated JSON does not change the next run. [review.py](review.py) rebuilds the offline viewer only for the bundled dataset and stops if its digest differs.

## How to read a result

Resource Public Key Infrastructure (RPKI) validators produce records called Validated ROA Payloads (VRPs). Each record identifies an address prefix, a maximum permitted prefix length and an origin autonomous system number (ASN). This prototype models those records directly.

For each prefix and origin pair, the comparator checks all covering records in each view.

- **Valid** means at least one record permits both the origin and the prefix length.
- **Invalid** means records cover the route, but none permits both.
- **NotFound** means the supplied view has no covering record.

**Indeterminate** applies to the comparison as a whole. In the fourth example, a supplied flag tells the program that the views cannot be compared. The prototype cannot yet verify collection conditions itself.

A change in classification alone cannot tell you why a record changed, whether traffic was affected or how a router would apply local policy. Use the demo for research and review only.

See [RFC 6811, section 2](https://www.rfc-editor.org/rfc/rfc6811.html#section-2) for origin validation and [RFC 8481](https://www.rfc-editor.org/rfc/rfc8481.html) for the operator's role in setting policy.

## Reproduce the recorded checks

The [unit tests](test_canary.py) cover all four scenarios, overlapping records, address families, maximum lengths, AS0 and missing data. The [cross-check](crosscheck.py) compares subnet containment with a second calculation using integer address ranges.

| Check | Recorded result |
|---|---|
| [Unit tests](results/tests.txt) | 12 passed |
| [Generated IPv4 cases](results/crosscheck.txt) | 512 of 512 agreed |
| [Generated IPv6 cases](results/crosscheck.txt) | 512 of 512 agreed |

Both calculations were developed together. The agreement measures internal consistency on synthetic inputs. Independent evaluation remains open.

<details>
<summary>Expected output digests and seed</summary>

Compare the digests printed by the scripts. They use SHA-256 over compact, sorted-key JSON in memory. The saved files use different formatting.

| Script | Expected digest |
|---|---|
| `canary.py` | `dbb5f39c965f9e046d75f19bdac9b02142794ca5c2b2e61e8bc11533d47b310a` |
| `crosscheck.py` | `7e53d39d42fbf216201dbbe115431f0c3d9130491585e3d6ebbc67dfa4f31b14` |

The generated cases use seed `20261230`.

</details>

## Research roadmap

The next question is whether a second engineer can reproduce an upgrade review and distinguish a software change from a difference in source data.

- **Import real exports** from Routinator, rpki-client and FORT. The current model has no export adapters and does not validate signed RPKI objects.
- **Verify comparable conditions** by recording source snapshots, evaluation times, trust anchors, local exceptions and cache history. Withhold conclusions about an upgrade when the evidence is incomplete.
- **Test independently** with five public development cases and 25 blinded cases prepared by a separate reviewer.
- **Measure operator effort** by comparing review time and decision accuracy against existing workflows. The research target is a 20% reduction in median review time without a drop in accuracy.

## Contributing

A useful first contribution is a small synthetic example where the expected result is hard to explain. Include the prefix, origin ASN, both sets of covering records, expected states and reasoning. For a reproduction issue, include the Python version, command and observed output. Keep private routing tables, credentials and identifiable operator data out of public reports.

## Project and licence

Project lead · **Akshay Makar, India**.

No licence file is included in v0.1. Apache-2.0 for original code and CC BY 4.0 for original documentation are proposed for a future release, subject to review.
