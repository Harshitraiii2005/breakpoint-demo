# breakpoint demo: Acme Shop

A small full-stack shop with **real-world bugs planted on purpose**, used to prove what
[breakpoint](https://github.com/Harshitraiii2005/breakpoint) catches before a release.

| Service | Stack |
|---|---|
| `backend/` | FastAPI catalog and orders API |
| `frontend/` | React + TypeScript storefront |
| `gateway/` | Go (gin) payments gateway |
| `notifications/` | Node (Express) email service |

Every planted bug is listed in [`planted-bugs.json`](planted-bugs.json).

## Run it

```bash
pipx install breakpoint-scan
breakpoint scan .            # the release report
python prove.py              # checks every planted bug was caught
```

**Do not deploy this code.** It is broken on purpose.
