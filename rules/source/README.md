# Canonical rule sources

These files are the single source of truth for every generated client format.

Rules describe classification only. They deliberately contain no client policy names, because each client template maps a category such as `ai` or `direct` to its own policy group.

Supported rule kinds:

- `DOMAIN`
- `DOMAIN-SUFFIX`
- `DOMAIN-KEYWORD`
- `IP-CIDR`
- `IP-CIDR6`

Keep each rule in exactly one category. The build fails when the same canonical rule appears in multiple files.
