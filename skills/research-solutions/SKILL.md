---
name: research-solutions
description: Research technical solutions using multiple independent sources. Use when outside evidence is needed to recommend an approach or check a PLC plan, design, diagnosis, or code against established practice.
---

# Research Solutions

## Frame the decision

Use the conversation and relevant plans, code, configuration, or logs to pin down the problem and the current approach, if there is one. Read the relevant material before judging it. Identify the requirements, constraints, and tradeoffs that could change the answer. State any assumptions that affect the recommendation. A question or a discussion is enough to start.

## Seek competing evidence

- When exploring options, start with neutral searches for the problem, then look up the named approaches. For a narrow claim, start with the source that can verify it. Use different terminology and seek credible alternatives, criticisms, and failure reports where they could change the answer.
- Use public terminology in public searches. Keep private project details in local or authorized internal sources.
- Read multiple relevant, independent sources. Look across standards and industry guidance, vendor or maintainer documentation, research papers and white papers, and firsthand accounts from practitioners or domain experts. Choose sources for the claims they can support. Use the governing standard or versioned documentation for requirements and supported behavior. Use benchmarks, incident reports, and real implementations for observed outcomes, checking their methods and conditions. Use expert opinions and practitioner blogs to find tradeoffs and leads, and trace important factual claims to primary evidence.
- Open the sources behind search results. Cross-check claims that could change the decision and trace apparent agreement back to its evidence. Reposts, shared benchmarks, and articles citing the same study count as one line of evidence. When sources disagree, check for differences in versions, workloads, assumptions, or incentives. If lookup is unavailable or independent evidence is scarce, use the sources you can inspect and say which claims you could not verify.
- Scale the search to the decision. Look for distinct credible views that could change the outcome. Stop when another search is unlikely to change the decision or resolve a material uncertainty. Report any such uncertainty that remains.

## Compare and conclude

Assess the current approach and credible alternatives against the same requirements. Explain which requirements rule out an option, including the current approach if it fails one. Include a simpler option when viable. Check which practices are required by a standard or platform, which are common or idiomatic in the relevant ecosystem, and where a deliberate exception makes sense. Explain why any outside evidence applies to this project, especially when versions, workloads, or operating conditions differ.

- **Choosing a solution.** Recommend the best fit and explain the decisive tradeoffs. If a missing fact would change the choice, give a conditional recommendation and the smallest check that would settle it.
- **Checking a proposal, plan, or implementation.** Give a verdict on the current approach. Say what to keep, what to change, and why. Point to the relevant local evidence and the outside sources that support each material finding.
- **Troubleshooting.** Compare plausible causes and remedies against the observed symptoms, versions, and logs. Identify the next check that best distinguishes the leading explanations. Label a cause as confirmed only when the available evidence establishes it.

Lead with the answer. Cite sources next to the claims they support and identify where your conclusion relies on an inference. Report any remaining uncertainty that could change the decision. Return the research in the conversation unless the user requests an artifact. Edit the underlying work only when requested.
