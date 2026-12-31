## SEC fair access
SEC EDGAR requires a real `User-Agent` identifying you (`Name you@example.com`) on every live request. Pass `--user-agent "Name you@example.com"` or set `SEC_USER_AGENT` (for `read-a-13f`, pass `--who` and `--contact` per its usage instructions). Never use a placeholder email or bypass SEC rate limits; wait and retry manually if SEC returns HTTP 429 or 503.
