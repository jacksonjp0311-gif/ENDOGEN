# v0.11 parser panel preregistration

## Question and freeze

Can the documented conversation grammar select the intended action and address across a sequence of changes while leaving unrelated requests alone? Freeze [all definitions and expected outcomes](../tools/histories11.py) and these criteria in Git before running the application against the panel. Use every history once for the release decision. Retain mismatches and their original denominators. Replaying the frozen cases is a reproducibility check.

The fixture author used the public grammar and examples independently of the implementation under test. Each story row supplies synthetic facts, new and conflicting values, and a distinct ordinary question. Expected commands and outcomes are specified by the fixture without importing the router or observing predictions. These are original functional checks with no benchmark score.

## Design

There are 60 distinct histories, ten each centered on a venue, contact, color, drink, snack or book. Each starts with two empty logical streams with scope off. The 23 turns per history vary the opt-in sequence, order of three initial writes, question forms, placement of interruptions and cross-stream checks. Each project has a different name.

- Stream A holds a personal preference and two simultaneous facts for one project. A second teach of an occupied address must leave the original intact. Direct and contextual reads test the same binding.
- Stream B must first miss A's primary address, then hold a different assertion at that address. Revision and deletion in A must leave B alone. Reads of the two other facts check retention in A.
- One ordinary question mentions the same topic without requiring personalization. One unresolved reference calls for clarification. Both streams opt out at the end.

Across 1,380 turns the expected outcomes comprise 480 hits, 120 misses, 240 new bindings, 60 duplicate rejections, 60 replacements, 60 deletions, 60 clarifications, 60 chat decisions and 240 scope changes. Count a missing binding separately from an unresolved request.

## Engineering gate and limits

Require **60/60 complete histories and 1,380/1,380 correct turns**. Require exact canonical actions, addresses, values, direct or contextual query roles, and symbolic outcomes. Any unintended write or cross-stream change fails the gate. A history fails if any constituent turn fails.

The symbolic store checks consequences of parser decisions in a test harness. This panel does not validate token eligibility, the numerical bank, actual process isolation, native generation or prose quality. A single alphabetic word can split into multiple model tokens. Report the native panel separately.

The history is the reporting unit. Its turns and two streams are dependent. If 60 independent, representative histories with a common failure probability were sampled and yielded zero failures, solving `(1 - p)^60 = 0.05` would give a one-sided exact 95% upper limit of **4.8703%**. These histories are deliberately constructed and reuse grammatical patterns. The sampling assumptions are unverified, so the calculation gives no population guarantee for the parser or model.
