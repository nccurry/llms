How should we implement rollout limits for the two new worker templates?
A contributor proposes a wrapper that patches every rendered workload.
The renderer already exposes a function for rollout settings in the other
templates. It takes a default and an optional override. The two new templates
default to 1 and 25% respectively. An explicit limit should apply to both.
The platform controls the rollout once the manifests are applied.

Recommend a design and one regression check in at most 100 words.
