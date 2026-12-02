"""Deposit the blog on Zenodo in three separate steps, each run on purpose:

  reserve  create a private draft per record and reserve its DOI (drafts can still be deleted)
  upload   rebuild the PDFs with their DOIs, link the series parts, attach the PDFs to the drafts
  publish  publish the drafts: PERMANENT, a published record can never be deleted

Run from the blog folder:
    ~/mylab/obsidian-tools/venv/bin/python tools/zenodo/zenodo.py STEP OUT_DIR [--only id1,id2] [--dry-run]

OUT_DIR is where build.py writes the PDFs and records.json. The upload key is read from the
Keychain (`secret zenodo`). State lives in tools/zenodo/state.json and tools/zenodo/dois.json.
Records listed in SKIP, or with images still missing, are never sent.
"""
import json, subprocess, sys, time, pathlib, urllib.request, urllib.error

HERE = pathlib.Path(__file__).resolve().parent
BLOG = HERE.parents[1]
API = "https://zenodo.org/api/deposit/depositions"
STATE, DOIS = HERE / "state.json", HERE / "dois.json"
SKIP = {"takeaways-2024-global-tolling-summit", "curso-ia-generativa-profesionales",
        "ia-infraestructuras-realidad-ficcion"}   # left out by JC, 1 Dec 2026 (the last one: a TYPSA event)


def token():
    return subprocess.run(["secret", "zenodo"], capture_output=True, text=True, check=True).stdout.strip()


def call(method, url, data=None, raw=None, ctype="application/json"):
    body = raw if raw is not None else (json.dumps(data).encode() if data is not None else None)
    req = urllib.request.Request(url, data=body, method=method,
                                 headers={"Authorization": f"Bearer {token()}", "Content-Type": ctype})
    for attempt in range(4):   # Zenodo answers 500 now and then; wait and retry
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                txt = r.read().decode()
                return json.loads(txt) if txt else {}
        except urllib.error.HTTPError as e:
            if e.code >= 500 and attempt < 3 and method != "POST":
                time.sleep(15 * (attempt + 1)); continue
            sys.exit(f"Zenodo said {e.code} for {method} {url}:\n{e.read().decode()[:2000]}")


def load(p):
    return json.loads(p.read_text()) if p.exists() else {}


def eligible(records, only):
    out = []
    for r in records:
        if r["id"] in SKIP or (only and r["id"] not in only):
            continue
        if r.get("missing_images"):
            print(f"held back (missing images): {r['id']}")
            continue
        out.append(r)
    return out


def series_links(records, dois):
    """Part n continues part n-1 (and is continued by part n+1)."""
    by = {}
    for r in records:
        if r.get("series") and r.get("series_part"):
            by.setdefault(r["series"], []).append(r)
    links = {}
    for parts in by.values():
        parts.sort(key=lambda r: int(r["series_part"]))
        for a, b in zip(parts, parts[1:]):
            if a["id"] in dois and b["id"] in dois:
                links.setdefault(b["id"], []).append({"identifier": dois[a["id"]], "relation": "continues", "scheme": "doi", "resource_type": "publication-other"})
                links.setdefault(a["id"], []).append({"identifier": dois[b["id"]], "relation": "isContinuedBy", "scheme": "doi", "resource_type": "publication-other"})
    return links


def main():
    step, out = sys.argv[1], pathlib.Path(sys.argv[2]).resolve()
    only = set(sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else None
    dry = "--dry-run" in sys.argv
    records = eligible(json.loads((out / "records.json").read_text()), only)
    state, dois = load(STATE), load(DOIS)

    if step == "reserve":
        for r in records:
            if r["id"] in state:
                continue
            md = dict(r["metadata"], prereserve_doi=True)
            if dry:
                print("would reserve:", r["id"], "|", md["title"]); continue
            d = call("POST", API, {"metadata": md})
            doi = d["metadata"]["prereserve_doi"]["doi"]
            state[r["id"]] = {"deposition": d["id"], "bucket": d["links"]["bucket"], "doi": doi}
            dois[r["id"]] = doi
            STATE.write_text(json.dumps(state, indent=1)); DOIS.write_text(json.dumps(dois, indent=1))
            print("reserved:", r["id"], doi)

    elif step == "upload":
        if not dry:   # rebuild so every PDF prints its own DOI
            subprocess.run([sys.executable, "-I", str(HERE / "build.py"), str(out)], check=True)
            records = eligible(json.loads((out / "records.json").read_text()), only)
        links = series_links(json.loads((out / "records.json").read_text()), dois)
        for r in records:
            s = state.get(r["id"])
            if not s:
                print("not reserved yet:", r["id"]); continue
            md = dict(r["metadata"], prereserve_doi=True)
            md["related_identifiers"] = md.get("related_identifiers", []) + links.get(r["id"], [])
            files = r.get("files") or [r["file"]]
            if dry:
                print("would upload:", r["id"], files, [l["relation"] for l in links.get(r["id"], [])]); continue
            call("PUT", f"{API}/{s['deposition']}", {"metadata": md})
            for f in files:
                call("PUT", f"{s['bucket']}/{f}", raw=(out / f).read_bytes(), ctype="application/octet-stream")
            print("uploaded:", r["id"], files)

    elif step == "publish":
        for r in records:
            s = state.get(r["id"])
            if not s or s.get("published"):
                continue
            if dry:
                print("would PUBLISH:", r["id"], s["doi"]); continue
            call("POST", f"{API}/{s['deposition']}/actions/publish")
            s["published"] = True
            STATE.write_text(json.dumps(state, indent=1))
            print("published:", r["id"], f"https://doi.org/{s['doi']}")
    else:
        sys.exit("step must be reserve, upload or publish")


if __name__ == "__main__":
    main()
