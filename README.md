# HTTP Cache Policy Audit

Read saved HTTP response header lines and summarize `Cache-Control`, `Expires`, `Vary`, `ETag`, and `Last-Modified` metadata. It performs no requests and does not predict browser/proxy behavior beyond the listed directive facts.

```powershell
python http_cache_policy_audit.py response-headers.txt
```

Requires Python 3.10+ and uses only the standard library. Run tests with `python -m unittest discover -s tests -v`.
