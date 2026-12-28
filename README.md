# google-pasf-scraper: People Also Search For Collection, Honest Limits

A personal research rig: a Flask backend holds a keyword queue, Chrome extension workers in up to six browser profiles poll for keywords, open each as a Google search, extract People Also Search For phrases, People Also Ask questions and AI Overview text, and post results back to SQLite and JSON storage. Read the limits before trusting the dataset.

Write-up with honest limits: https://muhammadrauf.com/google-pasf-scraper-people-also-search-for/

## Honest scope

- Credit: worker aware dispatch returns a worker its own locked keyword, locks release after ten minutes, duplicate loading is filtered case insensitively, the queue persists across restarts, extraction uses layered selectors, and a watchdog closes stuck research tabs. Queue behaviour verified with stubbed execution.
- Empty extraction still saves and marks the keyword completed, verified. A query never in the queue also saves as success, verified. The backend never creates the database table, and a database failure still returns success, verified.
- Paths are hardcoded to one Windows machine: queue, data, database, keyword sources, extension folder and Chrome profile location. Helper scripts use relative paths that disagree with the backend. There is no requirements file.
- The backend binds all interfaces with open CORS and no authentication. The status endpoint exposes the full keyword queue, verified. Bind localhost before running it anywhere shared.
- Helper scripts read the site credential from environment variables (`PASF_DOMAIN`, `PASF_USERNAME`, `PASF_PASSWORD`). Never commit real credentials, logs or collected keywords.
- JSON storage appends duplicates forever while SQLite replaces, verified, and case variants become separate database rows, verified. A corrupt queue file loads as empty, verified.
- Extension resource blocking applies to every site while collecting, the popup is never registered in the manifest, and the watchdog never tells the backend, so failed keywords wait out the full lock.

## Installation

```bash
git clone https://github.com/muhammadrauf786/google-pasf-scraper.git
cd google-pasf-scraper
pip install flask flask-cors pandas
python app.py
```

As committed this only runs after editing the hardcoded Windows paths in the backend, database manager, launcher and helpers to match your machine. Load the pasf-extension folder as an unpacked Chrome extension in each worker profile. Respect Google terms and rate limits, and expect selectors to break when Google markup changes.

## Testing

Checked 28 December 2026. All thirteen Python files compile, all three JavaScript files pass a syntax check, and the manifest is valid JSON. Behaviour exercised with the web framework stubbed and invented temporary files: save succeeding without a database table, a keyword string loading as single letters, a numeric keyword crashing, same worker resend, lock timeout release, empty results marked completed, unknown query saved, duplicate JSON entries, case variant database rows, corrupt queue loading empty, malformed entry crashing dispatch, full queue exposed by status, swallowed queue save failure. There is no test suite and no requirements file in the repo. No live Google search was run, no real queue or database was touched, and no browser profile was launched.

## Build order

1. Empty extraction becomes a retryable failure with a reason, provenance per phrase, database result checked before success.
2. Create the table at startup, one canonical store, case insensitive deduplication everywhere, atomic queue writes with backup.
3. Input validation for keyword lists and queue entries, corrupt files quarantined.
4. Configuration for all paths, relative defaults, shared path module, requirements file, current user Chrome profiles.
5. Bind localhost, restrict CORS, shared token, status returns counts only.
6. Scope resource blocking to search pages, register the popup, escape the widget query, report watchdog failures to the backend.
7. Set credentials through environment variables only.
8. Dry run, backup and confirmation for destructive helper scripts, plus queue tests.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Keep honest limits explicit in any change.

## License

MIT, see [LICENSE](LICENSE).
