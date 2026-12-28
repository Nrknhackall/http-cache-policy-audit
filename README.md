# HTTP Cache Policy Audit

Read saved HTTP response header lines and summarize `Cache-Control`, `Expires`, `Vary`, `ETag`, and `Last-Modified` metadata. It performs no requests and does not predict browser/proxy behavior beyond the listed directive facts.

`sharedMaxAgeSeconds` is populated only when the selected `s-maxage` or `max-age` value uses the HTTP `delta-seconds` form (ASCII digits). The original directive value is preserved in `directives` when it is not numeric in that form.

CRLF, LF, and CR delimit header lines. Other Unicode separators stay within field values and are not treated as additional headers.

Field names must use the HTTP token syntax (ASCII letters, digits, and token punctuation); whitespace, an empty name, or non-ASCII characters before the colon are rejected.

```powershell
python http_cache_policy_audit.py response-headers.txt
```

Requires Python 3.10+ and uses only the standard library. Run tests with `python -m unittest discover -s tests -v`.
