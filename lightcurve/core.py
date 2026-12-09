"""CSV validation and export rules. No telescope reduction or inference."""
import csv
import hashlib
import io
import json
import math
import platform
import zipfile
from collections import Counter
from datetime import datetime, timezone

VERSION = '0.3.0'
COLUMNS = ('time', 'rate', 'rate_error')
TIME_UNITS = ('s', 'ks', 'day')
RATE_UNITS = ('count/s', 'count/ks')
MAX_BYTES = 5 * 1024 * 1024
MAX_ROWS = 100000
POLICY = 'Exclude invalid rows and every occurrence of a duplicate finite timestamp; sort retained rows by time. Inclusive interval; no conversion, binning or inference.'


def validate(raw):
    if len(raw) > MAX_BYTES:
        raise ValueError('CSV exceeds the 5 MiB limit.')
    try:
        reader = csv.reader(io.StringIO(raw.decode('utf-8-sig'), newline=''), strict=True)
        header = next(reader)
        if len(header) != len(set(header)):
            raise ValueError('Column names must be unique.')
        if not set(COLUMNS).issubset(header):
            raise ValueError('Required columns: time, rate, rate_error (exact names).')
        records = []
        for number, cells in enumerate(reader, start=1):
            if number > MAX_ROWS:
                raise ValueError('CSV exceeds the 100,000 data-record limit.')
            reasons = []
            values = {}
            original = {col: cells[header.index(col)] if header.index(col) < len(cells) else '' for col in COLUMNS}
            if len(cells) != len(header):
                reasons.append('wrong field count')
            for col in COLUMNS:
                value = original[col].strip()
                try:
                    if not value:
                        reasons.append(f'{col}: missing value')
                        continue
                    n = float(value)
                    if not math.isfinite(n):
                        reasons.append(f'{col}: non-finite value')
                    else:
                        values[col] = n
                        if col == 'rate_error' and n < 0:
                            reasons.append('rate_error: negative uncertainty')
                except ValueError:
                    reasons.append(f'{col}: nonnumeric value')
            records.append(dict(source_row=number, original=original, values=values, reasons=reasons))
    except (UnicodeDecodeError, csv.Error) as exc:
        raise ValueError('Use a well-formed UTF-8 comma-separated CSV.') from exc
    except StopIteration:
        raise ValueError('CSV is empty; include a header and data.') from None
    counts = Counter(r['values']['time'] for r in records if 'time' in r['values'])
    for r in records:
        if counts.get(r['values'].get('time'), 0) > 1:
            r['reasons'].append('duplicate timestamp: all occurrences excluded')
    retained = [dict(source_row=r['source_row'], **r['values']) for r in records if not r['reasons']]
    retained.sort(key=lambda r: r['time'])
    audit = [dict(source_row=r['source_row'], **r['original'], status='excluded' if r['reasons'] else 'retained', reason='; '.join(r['reasons']) or 'valid') for r in records]
    return retained, audit


def select(rows, lower, upper):
    if not (math.isfinite(lower) and math.isfinite(upper)) or lower > upper:
        raise ValueError('Time interval must be finite, with start ≤ end.')
    return [r for r in rows if lower <= r['time'] <= upper]


def csv_bytes(rows, fields):
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, fieldnames=fields)
    writer.writeheader()
    # Escape spreadsheet formula prefixes only in text; numeric measurements stay numeric.
    for row in rows:
        writer.writerow({k: ("'" + v if isinstance(v, str) and v.lstrip().startswith(('=', '+', '-', '@')) else v) for k, v in row.items() if k in fields})
    return out.getvalue().encode('utf-8')


def export_run(raw, filename, time_unit, rate_unit, synthetic, lower, upper):
    if time_unit not in TIME_UNITS or rate_unit not in RATE_UNITS:
        raise ValueError('Select supported time and rate units before reviewing an upload.')
    retained, audit = validate(raw)
    selected = select(retained, lower, upper)
    kind = 'synthetic' if synthetic else 'user_upload_unverified'
    digest = hashlib.sha256(raw).hexdigest()
    rows = [dict(**r, data_kind=kind, time_unit=time_unit, rate_unit=rate_unit, source_filename=filename, input_sha256=digest) for r in selected]
    fields = ['source_row', *COLUMNS, 'data_kind', 'time_unit', 'rate_unit', 'source_filename', 'input_sha256']
    selected_csv = csv_bytes(rows, fields)
    audit_csv = csv_bytes(audit, ['source_row', *COLUMNS, 'status', 'reason'])
    summary = dict(app='Kalinova X-ray Light Curve Explorer', version=VERSION, created_utc=datetime.now(timezone.utc).isoformat(), source_filename=filename, input_sha256=digest, data_kind=kind,
                   units=dict(time=time_unit, rate=rate_unit, rate_error=rate_unit), interval=dict(start=lower, end=upper, boundaries='inclusive'),
                   rows=dict(input=len(audit), retained=len(retained), excluded=len(audit)-len(retained), selected=len(selected), outside_interval=len(retained)-len(selected)),
                   validation_policy=POLICY, source_row_definition='1-based CSV data record, excluding header; not physical line number for multiline records',
                   error_assumption='Supplied symmetric uncertainties, in rate units; confidence level and background treatment are not inferred.',
                   time_assumption='Numeric coordinates in the declared unit; no epoch, time-system or barycentric conversion.',
                   selected_csv_sha256=hashlib.sha256(selected_csv).hexdigest(), audit_csv_sha256=hashlib.sha256(audit_csv).hexdigest(),
                   python=platform.python_version(), synthetic_recipe='lightcurve/data/generate_example.py' if synthetic else None,
                   text_export_policy='Spreadsheet formula prefixes in text cells are escaped with an apostrophe; original input is identified by SHA-256.')
    summary_json = json.dumps(summary, indent=2, allow_nan=False).encode()
    bundle = io.BytesIO()
    with zipfile.ZipFile(bundle, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('selected_rows.csv', selected_csv)
        z.writestr('validation_audit.csv', audit_csv)
        z.writestr('run_summary.json', summary_json)
    return selected, audit, summary, selected_csv, audit_csv, summary_json, bundle.getvalue()
