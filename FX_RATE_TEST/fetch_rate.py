import sys
import json
import urllib.request
import urllib.error


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Currency Exchange Rate</title>
  <style>
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background: #f0f4f8;
      display: flex;
      align-items: center;
      justify-content: center;
      min-height: 100vh;
      padding: 24px;
    }}
    .card {{
      background: #ffffff;
      border-radius: 16px;
      box-shadow: 0 4px 24px rgba(0,0,0,0.10);
      padding: 48px 56px;
      max-width: 480px;
      width: 100%;
      text-align: center;
    }}
    .label {{
      font-size: 13px;
      font-weight: 600;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: #6b7280;
      margin-bottom: 12px;
    }}
    .pair {{
      font-size: 28px;
      font-weight: 700;
      color: #111827;
      margin-bottom: 32px;
    }}
    .arrow {{ color: #6366f1; margin: 0 10px; }}
    .rate-box {{
      background: #f5f3ff;
      border: 2px solid #e0e7ff;
      border-radius: 12px;
      padding: 28px 24px;
      margin-bottom: 28px;
    }}
    .rate {{
      font-size: 42px;
      font-weight: 800;
      color: #4f46e5;
      letter-spacing: -0.02em;
    }}
    .rate-unit {{
      font-size: 16px;
      font-weight: 500;
      color: #6366f1;
      margin-top: 6px;
    }}
    .meta {{
      font-size: 13px;
      color: #9ca3af;
    }}
    .meta a {{
      color: #6366f1;
      text-decoration: none;
    }}
    .error-card {{
      background: #ffffff;
      border-radius: 16px;
      box-shadow: 0 4px 24px rgba(0,0,0,0.10);
      padding: 48px 56px;
      max-width: 480px;
      width: 100%;
      text-align: center;
    }}
    .error-icon {{ font-size: 48px; margin-bottom: 16px; }}
    .error-title {{
      font-size: 22px;
      font-weight: 700;
      color: #dc2626;
      margin-bottom: 12px;
    }}
    .error-msg {{
      font-size: 15px;
      color: #6b7280;
      line-height: 1.6;
    }}
  </style>
</head>
<body>
  {body}
</body>
</html>"""

SUCCESS_BODY = """
  <div class="card">
    <div class="label">Currency Exchange Rate</div>
    <div class="pair">
      {from_currency} <span class="arrow">&#8594;</span> {to_currency}
    </div>
    <div class="rate-box">
      <div class="rate">{rate}</div>
      <div class="rate-unit">{to_currency} per 1 {from_currency}</div>
    </div>
    <div class="meta">
      As of {date} &nbsp;&bull;&nbsp;
      Source: <a href="https://www.frankfurter.app/" target="_blank">Frankfurter API</a>
    </div>
  </div>
"""

ERROR_BODY = """
  <div class="error-card">
    <div class="error-icon">&#9888;</div>
    <div class="error-title">Failed to fetch exchange rate</div>
    <div class="error-msg">{message}</div>
  </div>
"""


def write_html(body: str, output_file: str = "exchange_rate.html") -> None:
    html = HTML_TEMPLATE.format(body=body)
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)


def fetch_exchange_rate(from_currency: str, to_currency: str) -> None:
    from_currency = from_currency.upper().strip()
    to_currency = to_currency.upper().strip()

    if from_currency == to_currency:
        rate = 1.0
        import datetime
        date = datetime.date.today().isoformat()
        print(f"Exchange Rate ({date})")
        print(f"  1 {from_currency} = {rate} {to_currency}")
        write_html(SUCCESS_BODY.format(
            from_currency=from_currency,
            to_currency=to_currency,
            rate=rate,
            date=date,
        ))
        return

    url = f"https://api.frankfurter.app/latest?from={from_currency}&to={to_currency}"
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})

    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8")
        msg = f"API request failed with HTTP {e.code}: {body}"
        print(f"ERROR: {msg}", file=sys.stderr)
        write_html(ERROR_BODY.format(message=msg))
        sys.exit(1)
    except urllib.error.URLError as e:
        msg = f"Could not reach the exchange rate API: {e.reason}"
        print(f"ERROR: {msg}", file=sys.stderr)
        write_html(ERROR_BODY.format(message=msg))
        sys.exit(1)

    if "rates" not in data or to_currency not in data["rates"]:
        msg = (
            f"Currency code '{to_currency}' was not found. "
            "Please check that both codes are valid (e.g. USD, EUR, GBP, JPY)."
        )
        print(f"ERROR: {msg}", file=sys.stderr)
        write_html(ERROR_BODY.format(message=msg))
        sys.exit(1)

    rate = data["rates"][to_currency]
    date = data.get("date", "unknown date")

    print(f"Exchange Rate ({date})")
    print(f"  1 {from_currency} = {rate} {to_currency}")
    print("  exchange_rate.html written successfully.")

    write_html(SUCCESS_BODY.format(
        from_currency=from_currency,
        to_currency=to_currency,
        rate=rate,
        date=date,
    ))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python fetch_rate.py <FROM_CURRENCY> <TO_CURRENCY>", file=sys.stderr)
        print("Example: python fetch_rate.py USD EUR", file=sys.stderr)
        sys.exit(1)

    fetch_exchange_rate(sys.argv[1], sys.argv[2])
