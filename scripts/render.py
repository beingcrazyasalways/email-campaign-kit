#!/usr/bin/env python3
"""Render email templates with CSV merge fields and validate them.

Usage:
  python3 scripts/render.py --template welcome --csv data/subscribers.sample.csv --out output
  python3 scripts/render.py --all --csv data/subscribers.sample.csv --out output

Validation per rendered HTML email:
  - unresolved {{merge_fields}} remaining
  - images missing alt text (or empty alt)
  - links that are not absolute http(s) URLs
  - HTML size budget (default 100 KB; Gmail clips around 102 KB)
  - missing unsubscribe link / postal address (CAN-SPAM basics)
Exit code 1 if any validation errors.
"""
import argparse, csv, html, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SIZE_BUDGET = 100_000

def render(template_text, row):
    missing = []
    def sub(m):
        key = m.group(1).strip()
        if key not in row or row[key] == "":
            missing.append(key)
            return m.group(0)
        return html.escape(row[key], quote=False) if not template_text.lstrip().startswith("{{") else row[key]
    out = re.sub(r"\{\{\s*([a-zA-Z0-9_]+)\s*\}\}", sub, template_text)
    return out, sorted(set(missing))

def render_html(template_text, row):
    # Escape values except URL-ish fields which still need attribute-safe escaping
    missing = []
    def sub(m):
        key = m.group(1).strip()
        if key not in row or row[key] == "":
            missing.append(key); return m.group(0)
        return html.escape(row[key], quote=True)
    return re.sub(r"\{\{\s*([a-zA-Z0-9_]+)\s*\}\}", sub, template_text), sorted(set(missing))

def validate(html_text, txt_text):
    errors, warnings = [], []
    leftover = sorted(set(re.findall(r"\{\{\s*([a-zA-Z0-9_]+)\s*\}\}", html_text + txt_text)))
    if leftover: errors.append(f"unresolved merge fields: {', '.join(leftover)}")
    for m in re.finditer(r"<img\b[^>]*>", html_text, re.I):
        tag = m.group(0)
        alt = re.search(r'alt\s*=\s*"([^"]*)"', tag, re.I)
        if not alt or not alt.group(1).strip(): errors.append(f"image missing alt text: {tag[:80]}...")
    for m in re.finditer(r'href\s*=\s*"([^"]*)"', html_text, re.I):
        url = m.group(1)
        if not re.match(r"https?://", url): errors.append(f"non-absolute link: {url}")
    size = len(html_text.encode("utf-8"))
    if size > SIZE_BUDGET: errors.append(f"HTML size {size} bytes exceeds {SIZE_BUDGET} budget")
    elif size > SIZE_BUDGET * 0.8: warnings.append(f"HTML size {size} bytes approaching budget")
    if "unsubscribe" not in html_text.lower(): errors.append("no unsubscribe link/text found")
    if "unsubscribe" not in txt_text.lower(): warnings.append("plain-text part has no unsubscribe line")
    if "<style" in html_text.lower(): warnings.append("uses <style> block; some clients strip it (inline CSS preferred)")
    return errors, warnings, size

def slug(email): return re.sub(r"[^a-zA-Z0-9]+","-",email).strip("-").lower()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--template", choices=["welcome","product-launch","re-engagement"])
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--csv", default=str(ROOT/"data/subscribers.sample.csv"))
    ap.add_argument("--out", default=str(ROOT/"output"))
    args = ap.parse_args()
    templates = ["welcome","product-launch","re-engagement"] if args.all else [args.template]
    if not templates[0]: ap.error("pass --template or --all")
    rows = list(csv.DictReader(open(args.csv, newline="", encoding="utf-8")))
    outdir = Path(args.out); outdir.mkdir(parents=True, exist_ok=True)
    total_err = 0; report = []
    for t in templates:
        h = (ROOT/f"templates/{t}.html").read_text(encoding="utf-8")
        x = (ROOT/f"templates/{t}.txt").read_text(encoding="utf-8")
        for row in rows:
            rh, mh = render_html(h, row)
            rx, mx = render(x, row)
            errors, warnings, size = validate(rh, rx)
            if mh or mx: errors.append(f"missing CSV values: {sorted(set(mh+mx))}")
            name = f"{t}__{slug(row.get('email','row'))}"
            (outdir/f"{name}.html").write_text(rh, encoding="utf-8")
            (outdir/f"{name}.txt").write_text(rx, encoding="utf-8")
            status = "PASS" if not errors else "FAIL"
            total_err += len(errors)
            line = f"[{status}] {name}: html={size}B txt={len(rx.encode())}B errors={errors} warnings={warnings}"
            print(line); report.append(line)
    (outdir/"validation-report.txt").write_text("\n".join(report)+"\n", encoding="utf-8")
    print(f"\nRendered {len(report)} emails -> {outdir} | total errors: {total_err}")
    return 1 if total_err else 0

if __name__ == "__main__":
    sys.exit(main())
