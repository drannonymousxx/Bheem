# Public repository security audit

Audit date: 21 December 2026

## Scope and publication decision

The audit covered the working tree, all four original commits (184 distinct file blobs and one binary favicon), tracked configuration and documentation, backend and browser-facing code, dependency manifests and lockfile, and GitHub repository surfaces. The Git history scan used provider credential patterns, credential-containing URLs, private key and JWT markers, email and personal path patterns, and high-entropy string checks. Candidate matches were reviewed in context.

No live API keys, database credentials, private keys, customer datasets, document uploads, trained models, or database dumps were identified in the reachable source history. The two historical key-like strings were nonfunctional UI placeholders. The backend environment example contains an empty LLM key and local service URLs.

All four original commits on the main branch have been rewritten to use the author's GitHub noreply identity. The owner reviewed the historical commit metadata and approved publication of the existing repository.

## Remediations

| Severity | Finding | Resolution |
| --- | --- | --- |
| High | Original frontend lockfile had five vulnerable packages, including critical Next.js advisories. | Updated Next.js and React, regenerated the lockfile, and constrained affected transitive packages. |
| High | Older permitted Python dependencies and installed transitive packages had known advisories. | Raised the vulnerable direct and transitive dependency floors and re-audited the resolved dependency set. |
| High | The local backend and database topology could be deployed with open network access. | Bound frontend start commands to loopback, documented equivalent API binding and private database ports, and added host and browser origin checks. |
| Medium | API and provider failures could disclose upstream error bodies, local file paths, or infrastructure details. | Replaced raw error details and provider logs with bounded status and operation messages. Required HTTPS for remote OpenAI-compatible endpoints using API credentials. |
| Medium | Upload handlers read the entire spooled file before enforcing application-level size limits. | Bounded dataset and document reads to their configured size limit plus one byte and reject oversized files. |
| Medium | Repository-wide ignore rules were missing. | Added guards for environment files, credentials, private workspace data, storage, model artifacts, databases, logs, and build outputs. |
| Medium | MongoDB fixtures could drop a configured application database. | Require a separate test database ending in _test and close unusable connections. |

## Validation

- The initial npm advisory scan reported one critical, three high, and one moderate vulnerable package. The clean install of the updated lockfile reported zero known vulnerabilities. Next.js 15.5.31, TypeScript checking, and the production build passed.
- PyPA pip-audit flagged seven packages in the original minimum direct versions and seven in the 79-package installed dependency closure. The patched 79-package closure reported zero known vulnerabilities. The review is an advisory snapshot for the resolved Windows/Python 3.14 package set. Python dependencies use minimum version constraints and may resolve differently on another platform.
- Five security regression tests passed with synthetic requests, covering host/origin rejection, bounded document and dataset uploads, upstream error redaction, and credentialed HTTPS enforcement.
- A subsequent offline backend run with the patched Python dependency overlay passed 18 tests, including all five security regressions. The 42 tests requiring MongoDB or Qdrant were skipped and the real embedding model test was deselected. No personal or production data or live LLM credentials were used.
- Source history review identified one favicon binary and no tracked private workspace artifacts. A post-rewrite metadata scan verified GitHub noreply identity in each original commit on the main branch.

## Repository safeguards

The dependency graph, Dependabot vulnerability alerts, and dependency malware alerts were enabled on GitHub. A default-branch ruleset named Protect main was saved with Active enforcement status, no bypass entries, and restrictions on deletion and force pushing. After publication, GitHub Secret Protection, push protection, and private vulnerability reporting were enabled and verified. The initial public-repository security dashboard showed zero open secret scanning alerts and zero open Dependabot vulnerability alerts.

## Operating boundary

Bheem is intended for a trusted, single-user local environment. Public source distribution is distinct from an Internet-facing deployment. Remote deployment requires authentication, authorization, authenticated private MongoDB/Qdrant services, TLS, and resource limits. Store provider keys only in backend environment configuration. External LLM providers receive selected document excerpts and prompts. Joblib models must be generated by Bheem and kept in storage protected against tampering.

See [security architecture](security.md) and [deployment guidance](deployment.md). Security advisory definitions and package data can change, so re-run dependency and secret scanning periodically.

## References

- [Next.js security release 15.5.31](https://github.com/vercel/next.js/releases/tag/v15.5.31)
- [PyPA pip-audit](https://github.com/pypa/pip-audit)
- [GitHub history cleanup guidance](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository)
