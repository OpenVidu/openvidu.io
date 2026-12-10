---
description: Start the local Zensical dev server with live reload (Docker)
---

Serve the website locally with live reload. Run from the repo root, in the background:

```bash
docker run --name=zensical --rm -p 8000:8000 -v ${PWD}:/docs openvidu-io-zensical
```

- If the image is missing, build it first: `docker build -t openvidu-io-zensical .`
- If host port 8000 is taken, map another one (`-p 9100:8000`) — do not stop whatever holds it.
- Report the URL (http://localhost:8000 or the port used) and watch the startup log: the build
  must reach "Serving" and report "No issues found".

Known local-server behaviour, all expected — do not "fix" any of it:

- It serves a **single unversioned site at the root** (`/meet/`, not `/latest/meet/`); version
  handling happens at publish time. To preview the real versioned layout, see
  `contributing/local-testing.md` (`mike serve`).
- Canonicals and JSON-LD show `http://0.0.0.0:8000/...`.
- ovweb's finishing step does not run under `zensical serve`: the footer shows no year, the
  header's GitHub widget no counts, and `llms.txt` lists nav labels without descriptions. Use
  `ovweb build` for the published form.

Stop it afterwards with `docker stop zensical`.
