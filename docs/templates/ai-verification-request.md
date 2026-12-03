# Requesting a verification proposal from an AI

[日本語](ai-verification-request.ja.md)

Complete the fields before sending the request. Retain the original proposal and record the decision on each item. Specify the information available to the AI and the assumptions it may make.

| Field | Entry |
| --- | --- |
| Objective, target IP and feature |  |
| Specification revision, source and requirement IDs |  |
| Target top module, configuration, clocks and resets |  |
| Exclusions, open decisions and specification issues |  |
| Available tools, versions and time limits |  |
| Information that may be shared |  |
| Locations of existing tests, checkers and coverage |  |
| Requested deliverables and where to save them |  |
| Model, date of use and identifiers for the input and proposal |  |
| Author, reviewer and review method |  |

Example request

> For each requirement in the specification above, identify the conditions, expected result, observation point, and when to accept the input and evaluate the result. Propose tests for boundaries, simultaneous operations and reset during an operation. For each test, give the specification source, stimulus, an independently derived expected value, checker, cover and applicable configuration. Derive expectations from the specification and flag ambiguity as a specification issue. State what should pass and fail with the correct RTL, with a deliberately faulty implementation, and with checking or measurement disabled. Identify any proposal that has yet to be run.

| Proposal ID | Accept, revise or reject | Supporting specification | Review outcome | Run IDs for correct and negative cases | Open items and residual risk |
| --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |

Record automated consistency checks, AI review and human approval separately. See the [review procedure](../method/ai-verification-review.md) and the [exercise using a saved proposal](../../examples/local-ai-review/README.md).
