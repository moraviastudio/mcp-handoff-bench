# Security policy

The current main branch and latest 1.x release receive fixes. Older snapshots are for reproducibility.

Use the Security tab to report privately. If private reporting is unavailable, open an issue requesting a private channel without disclosing the vulnerability. Include the affected commit, expected boundary, observed impact and minimal synthetic reproduction. Do not post sensitive details in Issues or send credentials, personal data, production traces or active payloads. Allow time for private investigation and a coordinated fix before disclosure.

The local MCP adapter communicates over stdio and returns synthetic records only. It is designed for a trusted local checkout, without authorization or production storage. Never attach private data. The static demo ships public labels and scores in browser memory. GitHub Pages hosts the site. It does not require an API key.

Maintainers should reproduce in isolation, identify affected versions, add a regression test, release a patch and document remediation. CI uses a read-only token without persisted checkout credentials. Review workflow changes before running untrusted contributions.
