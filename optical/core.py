"""Adapter optical_csv_v1 and a sampled emission-line centroid, inspectable without UI."""
import csv
import hashlib
import io
import json
import math
import statistics
import zipfile
from collections import Counter
from datetime import datetime, timezone
from lightcurve.core import csv_bytes, MAX_BYTES, MAX_ROWS

ADAPTER='optical_csv_v1'
WAVELENGTH_UNITS=('Angstrom','nm')
FLUX_UNITS=('erg / (s cm2 Angstrom)','W / (m2 nm)','relative flux (dimensionless)')
CONVENTIONS=('vacuum','air','unspecified')
KINDS=('synthetic','measured spectrum (user-declared)','model (user-declared)')
METHOD='Centroid = sum(lambda_i * (flux_i-C) * w_i) / sum((flux_i-C) * w_i); w_i are trapezoidal nodal widths on the retained samples within the inclusive window. C is a user-supplied constant continuum. Signed excesses are not clipped. No fit or redshift conversion.'


def validate(raw):
    if len(raw)>MAX_BYTES: raise ValueError('CSV exceeds the 5 MiB limit.')
    try:
        reader=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),strict=True)
        header=next(reader)
        if len(header)!=len(set(header)): raise ValueError('Column names must be unique.')
        if not {'wavelength','flux'}.issubset(header): raise ValueError('Required columns: wavelength, flux; optional flux_error.')
        cols=['wavelength','flux']+(['flux_error'] if 'flux_error' in header else [])
        records=[]
        for number,cells in enumerate(reader,1):
            if number>MAX_ROWS: raise ValueError('CSV exceeds the 100,000 data-record limit.')
            original={c:cells[header.index(c)] if header.index(c)<len(cells) else '' for c in cols}
            reasons=[]; values={}
            if len(cells)!=len(header): reasons.append('wrong field count')
            for col in cols:
                token=original[col].strip()
                if not token: reasons.append(f'{col}: missing value');continue
                try: val=float(token)
                except ValueError: reasons.append(f'{col}: nonnumeric value');continue
                if not math.isfinite(val): reasons.append(f'{col}: non-finite value');continue
                values[col]=val
                if col=='wavelength' and val<=0: reasons.append('wavelength: must be positive')
                if col=='flux_error' and val<0: reasons.append('flux_error: negative uncertainty')
            records.append(dict(source_row=number,original=original,values=values,reasons=reasons))
    except (UnicodeDecodeError,csv.Error) as exc: raise ValueError('Use a well-formed UTF-8 comma-separated CSV.') from exc
    except StopIteration: raise ValueError('CSV is empty; include wavelength and flux headers.') from None
    counts=Counter(r['values']['wavelength'] for r in records if 'wavelength' in r['values'])
    for r in records:
        if counts.get(r['values'].get('wavelength'),0)>1: r['reasons'].append('duplicate wavelength: all occurrences excluded')
    rows=[dict(source_row=r['source_row'],**r['values']) for r in records if not r['reasons']]
    rows.sort(key=lambda r:r['wavelength'])
    audit=[dict(source_row=r['source_row'],**r['original'],status='excluded' if r['reasons'] else 'retained',reason='; '.join(r['reasons']) or 'valid') for r in records]
    return rows,audit,cols


def select(rows,lower,upper):
    if not all(math.isfinite(v) for v in (lower,upper)) or lower>upper: raise ValueError('Wavelength window must be finite, with start ≤ end.')
    return [r for r in rows if lower<=r['wavelength']<=upper]


def centroid(rows,continuum):
    result=dict(value=None,status='unavailable',warnings=[],method=METHOD,continuum=continuum,centroid_uncertainty=None)
    if not math.isfinite(continuum): result['warnings'].append('Continuum must be finite.');return result
    if len(rows)<3: result['warnings'].append('At least three distinct samples are required.');return result
    x=[r['wavelength'] for r in rows]; y=[r['flux']-continuum for r in rows]
    gaps=[b-a for a,b in zip(x,x[1:])]
    if min(gaps)<=0: raise ValueError('Centroid samples must have strictly increasing wavelength.')
    if max(gaps)>3*statistics.median(gaps): result['warnings'].append('Large sampling gap: interpolation across missing data can bias the centroid.')
    w=[gaps[0]/2]+[(gaps[i-1]+gaps[i])/2 for i in range(1,len(x)-1)]+[gaps[-1]/2]
    # Scale flux first to reduce overflow/underflow and cancellation in the sums.
    scale=max(abs(v) for v in y)
    if scale==0: result['warnings'].append('No excess above the declared continuum.');return result
    q=[v/scale*width for v,width in zip(y,w)]
    area=math.fsum(q); absolute=math.fsum(abs(v) for v in q)
    if area<=0 or area<=absolute*1e-10:
        result['warnings'].append('No stable positive integrated emission excess; emission centroid withheld.');return result
    origin=x[0]
    value=origin+math.fsum((v-origin)*weight for v,weight in zip(x,q))/area
    if not math.isfinite(value) or not x[0]<=value<=x[-1]:
        result['warnings'].append('Centroid outside sampled window or non-finite; withheld.');return result
    if min(y)<0: result['warnings'].append('Some continuum-subtracted samples are negative; signed cancellation can bias the emission centroid.')
    peak=max(y)
    if max(y[0],y[-1])>0.1*peak: result['warnings'].append('Emission remains at a window edge; the line may be truncated or the continuum may be wrong.')
    result['value']=value
    result['status']='review_required' if result['warnings'] else 'calculated'
    return result


def export_run(raw,filename,wavelength_unit,flux_unit,convention,kind,lower,upper,continuum):
    if wavelength_unit not in WAVELENGTH_UNITS or flux_unit not in FLUX_UNITS: raise ValueError('Select supported wavelength and flux units.')
    if convention not in CONVENTIONS or kind not in KINDS: raise ValueError('Declare coordinate convention and data origin.')
    if not math.isfinite(continuum): raise ValueError('Continuum must be finite.')
    rows,audit,cols=validate(raw); selected=select(rows,lower,upper); measurement=centroid(selected,continuum)
    if len(rows)<len(audit): measurement['warnings'].append('Input records were excluded; inspect the audit before interpreting the centroid.')
    if convention=='unspecified': measurement['warnings'].append('Air/vacuum convention unspecified; do not identify a physical line from this centroid.')
    if kind=='model (user-declared)': measurement['warnings'].append('Centroid is of a supplied model, not a measurement of observed data.')
    if measurement['value'] is not None and measurement['warnings']:measurement['status']='review_required'
    digest=hashlib.sha256(raw).hexdigest()
    fields=['source_row',*cols,'data_kind','wavelength_unit','flux_unit','wavelength_convention','source_filename','input_sha256']
    exported=[dict(**r,data_kind=kind,wavelength_unit=wavelength_unit,flux_unit=flux_unit,wavelength_convention=convention,source_filename=filename,input_sha256=digest) for r in selected]
    data=csv_bytes(exported,fields)
    audit_data=csv_bytes(audit,['source_row',*cols,'status','reason'])
    summary=dict(tool='Optical Spectrum Explorer',version='0.2.0',adapter=ADAPTER,created_utc=datetime.now(timezone.utc).isoformat(),source_filename=filename,input_sha256=digest,data_kind=kind,
        units=dict(wavelength=wavelength_unit,flux=flux_unit,flux_error=flux_unit if 'flux_error' in cols else None),wavelength_convention=convention,
        window=dict(start=lower,end=upper,boundaries='inclusive; no interpolated endpoints'),
        rows=dict(input=len(audit),retained=len(rows),excluded=len(audit)-len(rows),selected=len(selected),outside_window=len(rows)-len(selected)),centroid=measurement,
        validation_policy='Invalid rows and all duplicate finite wavelengths excluded; retained samples sorted; additional columns not propagated.',
        uncertainty='Supplied symmetric flux_error only, not reweighted. No centroid uncertainty or detection significance is estimated.',
        limitations='No wavelength/flux conversion, line identification, redshift, dereddening, instrumental resolution correction, fitting or residual interpretation.',
        selected_csv_sha256=hashlib.sha256(data).hexdigest(),audit_csv_sha256=hashlib.sha256(audit_data).hexdigest(),
        source_row_definition='1-based data record excluding header; not physical line number for multiline fields',
        synthetic_recipe='optical/data/generate_example.py' if kind=='synthetic' else None)
    js=json.dumps(summary,indent=2,allow_nan=False).encode()
    output=io.BytesIO()
    with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as archive:
        for name,content in [('selected_samples.csv',data),('validation_audit.csv',audit_data),('run_summary.json',js)]:archive.writestr(name,content)
    return selected,audit,summary,data,js,output.getvalue()
