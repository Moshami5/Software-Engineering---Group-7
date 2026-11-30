# Study-Path Advisor demo page

A browser front end for the advisor. It talks to the interface server (:8000), which passes
each request to the orchestrator (:8001) and an AI server.

## Run it live

From the repo root, in the CSAI environment:

```
python scripts/run_servers.py                 # interface :8000, orchestrator :8001
python demo/demo_server.py                    # page on :8090, forwards API calls to :8000
```

Open http://127.0.0.1:8090/?api=http://127.0.0.1:8090. The first request takes 10 to 30 s
while the orchestrator starts the AI server and it loads the models.

## Run it without servers

Open `study_path_advisor_demo.html` directly. It then answers only the 15 recorded example
requests in `samples.json` (the "Popular" and "More examples" buttons).

## Job suggestions

While you type, the search field suggests job titles: the 319 ESCO occupations the advisor
matches against (`data/occupations_clean.csv`), including their ESCO synonyms.

## Files

| File | What it is |
|---|---|
| `template.html` | the page: layout, styles and code |
| `samples.json` | 15 recorded answers from the real system |
| `build_page.py` | fills the template with the samples and job titles, writes the page |
| `study_path_advisor_demo.html` | the built page (run `python demo/build_page.py` after editing the template) |
| `demo_server.py` | serves the page and forwards its API calls, so the browser needs no CORS |
