# Chimera security policy

## Supported versions

No released version is currently supported. Chimera `0.1.0.dev0` and the
`magnum-opus/development` branch are pre-alpha evaluation software, not a production-supported
release.

| Version or branch | Security support |
|---|---|
| `magnum-opus/development` / `0.1.0.dev0` | Best-effort evaluation and triage; not a supported release |
| `main` | No current product implementation or supported release |

## Reporting a vulnerability

Do not disclose a suspected vulnerability, exploit details, secrets, personal data or destructive
proof-of-concept material in a public issue, discussion, pull request or commit.

First check whether GitHub presents a private report form at the repository's
[private security advisory page](https://github.com/lvlunario/project-chimera/security/advisories/new).
Use that private channel when it is available. This policy does not assert that GitHub private
vulnerability reporting is enabled.

If no private form is available, open a minimal
[public issue](https://github.com/lvlunario/project-chimera/issues/new) that requests a private
contact channel. State only that you have a potential security report. Do not post private contact
details; reference an already-public profile contact or ask the maintainer to provide private
instructions. Do not include technical details until a private channel has been agreed.

## What to include privately

Provide only the information needed for safe triage:

- affected commit, branch or package version;
- operating system, Python version and relevant environment details;
- affected component and trust boundary;
- concise reproduction steps using non-sensitive synthetic data;
- expected and observed behavior;
- plausible impact and preconditions;
- safe remediation or regression-test ideas, if known.

Do not send credentials, tokens, private keys, personal data, production data, live-system access,
malware or destructive demonstrations. Redact unrelated paths and identities.

## Response and coordinated disclosure

The project will make a best-effort acknowledgement, reproduce the report when safe, assess impact
inside the documented boundary, and coordinate a correction and disclosure with the reporter.
There is no guaranteed response or remediation SLA, bug bounty, legal safe-harbor promise,
production-support commitment or embargo duration.

Please allow a reasonable private correction window before public disclosure. The project may ask
for a reduced reproducer or decline unsafe testing. A correction is complete only after scoped
tests, independent review and applicable hosted checks pass; a green check alone does not establish
vulnerability absence.

## Security boundaries and known limitations

The approved product is a single-operator prototype on one trusted local host:

- The read-only dashboard binds to IPv4 loopback and has no authentication, TLS, remote-access
  control or multi-user isolation.
- Inputs must contain no secrets or personal data. Chimera has no redaction, encryption,
  confidentiality or hostile-host guarantee.
- Trusted Python callbacks execute in-process without sandboxing, timeout or cancellation.
- Synthetic fixtures do not establish physical-radio, hardware or measured-data validity.
- SHA-256 manifests establish byte identity and internal agreement, not authorship, provenance,
  acquisition authenticity, producer authentication or trusted time.
- Build inputs include mutable hosted runner images, Python downloads and package-index tooling.
  Artifacts are unsigned; no SBOM, attestation or supply-chain certification is claimed.
- CodeQL, automated tests and the [versioned threat model](docs/threat-model-v1.json) are bounded
  engineering evidence, not penetration testing, proof of vulnerability absence or security
  certification.

The [CodeQL triage record](docs/reviews/2026-12-02-codeql-alert-triage.md) documents one historical
test-harness finding and its correction. Repository-wide authenticated alert-state confirmation
remains separately tracked; a successful workflow does not replace that inventory.

## Authority and non-claims

This policy creates a safe intake path; it does not enable a private-reporting feature, accept
residual risk, authenticate a reporter, guarantee confidentiality, certify security or change a
candidate or gate. P3/P4/P5, M4/M5, sponsor acceptance, merge, tag, release and deployment authority
remain separate and pending.
