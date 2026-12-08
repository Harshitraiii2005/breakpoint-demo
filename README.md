# breakpoint demo: Acme Shop

A small full-stack shop with **real-world bugs planted on purpose**. It exists to show what
[breakpoint](https://github.com/Harshitraiii2005/breakpoint) catches before a release.

| Service | Stack |
|---|---|
| `backend/` | FastAPI catalog and orders API |
| `frontend/` | React + TypeScript storefront |
| `gateway/` | Go (gin) payments gateway |
| `notifications/` | Node (Express) email service |

Docker, compose and dependency files are included and contain planted bugs too.

**Do not deploy this code.** It is broken on purpose. The passwords and keys in it are fake.

## How the test works

1. Every planted bug is listed in [`planted-bugs.json`](planted-bugs.json): rule, file, count and what is wrong. The list was written before breakpoint was first run on this repo.
2. [`prove.py`](prove.py) runs `breakpoint scan . --deps` and checks off each listed bug. It also prints every finding that is not on the list, so false positives can't hide.

```bash
pipx install breakpoint-scan
breakpoint scan . --deps     # the release report (--deps checks CVEs through osv.dev)
python prove.py              # caught / missed / not-on-the-list
```

## Results

| | 1.0.2: first run, blind | 1.0.3: after fixing what this repo exposed | 1.0.4 to 1.0.6 | 1.0.7 |
|---|---|---|---|---|
| Planted bugs caught | **94 of 97** | 97 of 97 | 97 of 97 | 97 of 97 |
| Real bugs found that were not planted | 5 | 5 | 6 | 7 |
| False positives | 2 | 0 | 0 | 0 |
| Findings | 5 CRITICAL · 37 HIGH · 34 MEDIUM · 19 LOW · 6 INFO | 5 CRITICAL · 38 HIGH · 32 MEDIUM · 21 LOW · 6 INFO | 5 CRITICAL · 38 HIGH · 33 MEDIUM · 21 LOW · 6 INFO | 5 CRITICAL · 30 HIGH · 42 MEDIUM · 21 LOW · 6 INFO |
| Verdict | BLOCK RELEASE (42 at HIGH or above) | BLOCK RELEASE (43 at HIGH or above) | BLOCK RELEASE (43 at HIGH or above) | BLOCK RELEASE (35 at HIGH or above) |
| Scan time with `--deps` | 9.3 s | 9.5 s | 8.9 s cold; 0.2 s on a repeat run (OSV cache) | 7.6 to 15.6 s cold over 3 runs (CVE lookups over the network); 0.0 s on a repeat run |

**Read the later columns with care.** Their rules were fixed using this repo, so it is a regression test now, not a blind test. The 1.0.2 column is the honest first result. 1.0.4, 1.0.5 and 1.0.6 report the same findings here; they also put DOCKER-ROOT and DEP-WILDCARD on the right line instead of line 1. The full report (identical for 1.0.5 and 1.0.6) is in [`breakpoint-report.txt`](breakpoint-report.txt).

**1.0.7** finds one more real bug, the database password in `.env` (below). It also reports `CONTRACT-MISSING-ROUTE`, `CONTRACT-METHOD-MISMATCH` and `API-NO-AUTH` at MEDIUM instead of HIGH, which moves 8 findings from HIGH to MEDIUM. The findings are otherwise the same as 1.0.6.

**Blind numbers on real code** are in breakpoint's [benchmark report](https://github.com/Harshitraiii2005/breakpoint/blob/main/benchmark/REPORT.md): two sets of 4 open-source repos that no version had scanned, labelled without knowing which version produced each finding.

The top of the report:

```
 CRITICAL  5
  DEPLOY-ENV-TRACKED       .env:1                       .env is tracked by git: secrets are in history
  PY-SQLI                  backend/app/main.py:24       SQL built with string formatting: SQL injection
  DEP-VULN                 backend/requirements.txt:3   PyYAML 5.3 (PyPI) has known vulnerabilities: GHSA-6757-jp84-gxfx, ...
  GO-SQLI                  gateway/main.go:35           SQL built via string formatting
  JS-SQLI                  notifications/server.js:13   SQL built with string interpolation: SQL injection

 HIGH (contract checks)
  CONTRACT-MISSING-ROUTE   frontend/src/api.ts:6        Frontend calls POST /api/auth/login but no backend route matches
  CONTRACT-METHOD-MISMATCH frontend/src/api.ts:15       Frontend sends DELETE /api/products/{} but backend only allows GET
  CONTRACT-MISSING-ROUTE   frontend/src/api.ts:17       Frontend calls GET /api/cart but no backend route matches
  CONTRACT-MISSING-ROUTE   frontend/src/api.ts:27       Frontend calls POST /api/payments/{}/refund but no backend route matches
```

### Real bugs that were not planted

- `fastapi 0.65.1` in `backend/requirements.txt` has known CVEs. It was left off the list by mistake.
- `gateway/Dockerfile` has no HEALTHCHECK and no `.dockerignore`.
- `gateway/main.go:16`: the `stripe` HTTP client has no `Timeout`, so a stalled payment provider hangs the gateway. Found from 1.0.4 on; only the `http.Get` at line 40 was planted.
- The two routes in `notifications/server.js` are never called by the frontend. These are INFO findings: another service calls them.
- `.env:1`: `DATABASE_URL` has the database password inline (`SECRET`, MEDIUM). Found from 1.0.7 on; only the fact that `.env` is tracked by git was planted.

### What 1.0.2 got wrong (fixed in 1.0.3)

- **Missed (2):** `useState<any>()` in `ProductPage.tsx`. `any` used as a generic argument was not detected.
- **Missed (1):** `rates = fetch_exchange_rates()` in `backend/app/main.py`. A coroutine assigned to a variable and never awaited was not detected; only bare calls were.
- **False positives (2):** `export const listProducts = () => fetch(...).then(...)` in `frontend/src/api.ts` was reported as an unhandled promise, but it returns the promise to its caller.
