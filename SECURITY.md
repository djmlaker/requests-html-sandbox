# Security Policy

## Supported versions

Only the latest release on PyPI receives security fixes.

## Reporting a vulnerability

Please report vulnerabilities privately through GitHub's
[private vulnerability reporting](https://docs.github.com/en/code-security/security-advisories/guidance-on-reporting-and-writing-information-about-vulnerabilities/privately-reporting-a-security-vulnerability)
("Report a vulnerability" under the repository's **Security** tab) rather than in a public issue.

Include the affected version, a minimal reproduction and the impact you expect. You should
get an acknowledgement within a week.

## Scope notes

`HTML.render()` executes the page's JavaScript in a headless Chromium. Only render pages you
trust, and keep `verify=True` (the default) unless you understand the risk of disabling TLS
certificate checks.
