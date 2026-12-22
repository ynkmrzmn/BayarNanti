"""Small security helpers: response headers and CSV formula-injection protection."""

CSP = ("default-src 'self'; "
       "script-src 'self'; "
       "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
       "font-src 'self' https://fonts.gstatic.com; "
       "img-src 'self' data:; "
       "connect-src 'self'; "
       "form-action 'self'; "
       "frame-ancestors 'none'; "
       "base-uri 'self'")

HEADERS = {
    "Content-Security-Policy": CSP,
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


def apply_headers(response):
    for k, v in HEADERS.items():
        response.headers.setdefault(k, v)
    return response


def csv_safe(value):
    """Stop spreadsheet apps from running a cell as a formula (CSV injection, OWASP).

    Any text cell starting with = + - @ tab or carriage return gets a leading apostrophe.
    """
    text = "" if value is None else str(value)
    if text and text[0] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + text
    return text
