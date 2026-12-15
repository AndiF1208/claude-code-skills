---
name: cloudflare
description: Inspect and change Cloudflare zones through the Cloudflare API with curl - check security settings (SSL/TLS mode, Always Use HTTPS, minimum TLS, HSTS, 0-RTT) against a target, list DNS records with proxy status, read the audit log to see who changed what and when, and make safe writes (DNS, settings, redirects, Origin CA). Use for any question about Cloudflare configuration, DNS, SSL/TLS mode, proxy status or recent Cloudflare changes.
---

# cloudflare

Inside view of Cloudflare: **what is configured** and **who changed it when**. Pairs with
`web-security-audit`, which measures from the outside.

## Token

Use a read-only API token for inspection and a separate token for writes. Store them in
the macOS Keychain (or a secret manager), never in files, repos or shell history, and
never print them.

```bash
security add-generic-password -U -a "$USER" -s cloudflare_api_token -w   # prompts for the value
CF_TOKEN=$(security find-generic-password -s cloudflare_api_token -w)
```

On other systems read it from an environment variable set by your secret manager.
Read token permissions: Account → Audit Logs Read; Zone → Zone Read, Zone Settings Read,
DNS Read; resources: all zones.

Never use `curl -v` or `--trace`: the `Authorization` header would end up in the output.

```bash
API=https://api.cloudflare.com/client/v4
cf() { curl -s -H "Authorization: Bearer $CF_TOKEN" "$API$1"; }
```

## Read

```bash
cf /user/tokens/verify | jq '.result.status'                       # "active"?
cf '/zones?per_page=50' | jq -r '.result[] | [.name,.id,.status,.plan.name] | @tsv'
ZONE=$(cf '/zones?name=example.com' | jq -r '.result[0].id')
cf "/zones/$ZONE/settings" | jq -r '.result[] | [.id, (.value|tostring)] | @tsv'
cf "/zones/$ZONE/dns_records?per_page=100" | jq -r '.result[] | [.type,.name,.content,.proxied] | @tsv'
ACCOUNT=$(cf "/zones/$ZONE" | jq -r '.result.account.id')
cf "/accounts/$ACCOUNT/audit_logs?since=$(date -u -v-48H +%FT%TZ)&per_page=100" \
  | jq -r '.result[] | [.when,.actor.email,.action.type,.resource.type] | @tsv'
```

(`date -v-48H` is BSD/macOS; on Linux use `date -u -d '48 hours ago' +%FT%TZ`.)

### Settings target

| Setting | Target | Why |
|---|---|---|
| `ssl` | `strict` | `flexible` leaves Cloudflare → origin **unencrypted**, the most common silent mistake |
| `always_use_https` | `on` | otherwise HTTP stays open |
| `min_tls_version` | `1.2` | anything lower counts as broken |
| `automatic_https_rewrites` | `on` | prevents mixed content |
| `development_mode` | `off` | often left on by accident; bypasses the cache |
| `0rtt` | `off` | replay risk for GET requests |
| `tls_1_3` | `on` | transport security |
| `security_header` | HSTS enabled | transport security |

Report every difference with the measured and the target value.

## Write

Writes use the write token and the same `curl` pattern with `-X POST|PUT|PATCH|DELETE`,
`-H 'Content-Type: application/json'` and a JSON body. Read the object back after each
write.

```bash
CF_WRITE=$(security find-generic-password -s cloudflare_write_token -w)
curl -s -X PATCH -H "Authorization: Bearer $CF_WRITE" -H 'Content-Type: application/json' \
  "$API/zones/$ZONE/settings/always_use_https" -d '{"value":"on"}'
```

Rules that save time:

- **Redirect rules need ruleset permission.** Single Redirects, Transform Rules and Bulk
  Redirects need the token permission *Zone → Single Redirect → Edit*; without it the API
  answers `request is not authorized`. Token permissions can only be changed in the
  dashboard. Fallback: a Page Rule with `forwarding_url`
  (`POST /zones/$ZONE/pagerules`); the Free plan allows only 3 Page Rules per zone.
- **Origin CA certificates only for active zones.** `POST /certificates` for a zone in
  status `pending` fails with code `1010` ("not part of your account"). It looks like a
  permission problem but is not. Order: switch nameservers → wait for `active` → issue
  the certificate.
- **`active` does not mean your resolver sees it.** Registry delegation TTLs are often
  172800 s. After a nameserver change, measure against the edge directly:
  `dig +short A example.com @<zone nameserver>` for the edge IP, then
  `curl -sI --resolve example.com:443:<edge ip> https://example.com/`.
- **Never take the edge IP from a public resolver** (1.1.1.1, 8.8.8.8) right after a
  change: a stale cache can return the origin IP, and you end up measuring the origin.
  Cross-checks: delegation at the registry (`dig +norec NS example.com @<TLD server>`)
  and proof the answer came from the edge (`cf-ray` header and `server: cloudflare`).
  `server: nginx` without `cf-ray` means you reached the origin: a measurement error,
  not a defect.
- Registrar actions (nameserver change, domain purchase, transfer) happen at the
  registrar, not in the Cloudflare API. Hand them to the user with the exact target values.
