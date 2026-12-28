# Security Policy

Supported version: v0.1.0, the initial public release.

Known limits: the backend binds all interfaces with open CORS and no authentication, and the status endpoint exposes the full keyword queue. Credentials are read from environment variables and must never be committed. Empty extraction is marked completed and database failures still return success, so dataset completeness is unverified. Bind localhost and keep secrets in environment variables before any shared use.

Report vulnerabilities through the repository issue tracker without sensitive details, or contact the maintainer through his public profile.
