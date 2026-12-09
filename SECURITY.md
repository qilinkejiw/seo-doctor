# Security

## Reporting

Report suspected vulnerabilities to **w3pingquanvip@163.com** with the subject
`[SEO Doctor Security]`. Please do not open a public issue for an
unfixed vulnerability.

## Scope

The helper scripts fetch user-supplied URLs, decompress responses, parse
HTML/JSON-LD/XML sitemaps, and write local reports. Relevant risks include
server-side request forgery, local-file reads, decompression bombs, XML entity
expansion, spreadsheet formula injection, terminal escape injection, and
unintended output overwrites.

## Safe operation

- Run untrusted-URL audits in a container or with network egress allowlists.
- Private, loopback, link-local, and reserved hosts are blocked by default.
- Use `--allow-private` only for staging systems you are authorized to test.
- Use `--insecure` only in a controlled environment; it disables TLS verification.
- Keep `--max-bytes`, `--max-sitemaps`, `--max-urls`, and `--timeout` bounded.
- `--html-file` intentionally reads a local file; do not point it at secrets.
- Review generated reports before sharing; they may contain page titles,
  descriptions, URLs, and audit evidence.

No telemetry is collected. No credentials, cookies, API keys, or private keys
are bundled with this skill.
