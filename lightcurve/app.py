from pathlib import Path
import hashlib
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from lightcurve.core import TIME_UNITS, RATE_UNITS, POLICY, validate, export_run

st.set_page_config(page_title='Kalinova | X-ray Light Curve Explorer', page_icon='✦', layout='wide')
st.markdown('''<style>
.stApp {background:#f7f7f4} h1,h2,h3 {color:#1f2a5a}
[data-testid="stMetric"] {background:white;border:1px solid #e4e4de;border-radius:12px;padding:14px}
.block-container {padding-top:4rem;max-width:1250px}
</style>''', unsafe_allow_html=True)
st.caption('KALINOVA  /  ASTRONOMY SOFTWARE  /  LOCAL PROTOTYPE')
st.title('X-ray Light Curve Explorer')
st.write('Inspect an existing light curve. Keep the exact rows behind your plot.')
with st.sidebar:
    st.header('Input & units')
    source = st.radio('Data source', ['Synthetic example', 'Upload CSV'])
    synthetic = source == 'Synthetic example'
    if synthetic:
        raw = (Path(__file__).parent / 'data/synthetic_lightcurve.csv').read_bytes()
        filename = 'synthetic_lightcurve.csv'
        time_unit, rate_unit = 's', 'count/s'
        st.success('Synthetic demonstration · no telescope data')
        st.caption('Time: s · Rate and uncertainty: count/s')
    else:
        upload = st.file_uploader('CSV light curve (maximum 5 MiB)', type=['csv'], max_upload_size=5)
        time_unit = st.selectbox('Time unit (required)', TIME_UNITS, index=None, placeholder='Select time unit')
        rate_unit = st.selectbox('Rate unit (required)', RATE_UNITS, index=None, placeholder='Select rate unit')
        st.caption('rate_error uses the same unit as rate. Units are declarations; values are not converted.')
        if upload is None:
            st.info('Choose a CSV with time, rate, rate_error columns.')
            st.stop()
        raw, filename = upload.getvalue(), upload.name
        if not time_unit or not rate_unit:
            st.info('Select both units to review this upload.')
            st.stop()
    st.divider()
    st.caption('Local processing. No ChatGPT or API connection. No uploaded files are saved by this app.')
    with st.expander('Scientific scope'):
        st.write('Numeric time coordinates and supplied symmetric errors. Negative rates are allowed, since background-subtracted rates can be negative. Zero errors are retained for inspection. No FITS ingestion, GTIs, time conversion, rebinning, variability tests or physical inference.')

try:
    retained, audit = validate(raw)
except ValueError as exc:
    st.error(str(exc))
    st.stop()
st.info(('SYNTHETIC EXAMPLE' if synthetic else 'USER UPLOAD · origin unverified') + f' · {filename}')
if not retained:
    st.error('No valid rows remain. Review the audit below and correct the input.')
    from lightcurve.core import csv_bytes
    st.dataframe(pd.DataFrame(audit), hide_index=True)
    st.download_button('Download validation audit', csv_bytes(audit, ['source_row','time','rate','rate_error','status','reason']), 'validation_audit.csv', 'text/csv')
    st.stop()
identity = hashlib.sha256(raw + f'{time_unit}|{rate_unit}'.encode()).hexdigest()[:16]
left, right = st.columns([3,2])
with left:
    st.subheader('Select the rows to plot & export')
    st.caption('Inclusive boundaries. Chart zoom changes the view only; these fields control exports.')
with right:
    st.caption(f'Time: {time_unit} · Rate: {rate_unit}')
c1, c2 = st.columns(2)
lower = c1.number_input(f'Start time ({time_unit})', value=float(retained[0]['time']), format='%.9g', key=f'lower_{identity}')
upper = c2.number_input(f'End time ({time_unit})', value=float(retained[-1]['time']), format='%.9g', key=f'upper_{identity}')
try:
    selected, audit, summary, selected_csv, audit_csv, summary_json, bundle = export_run(raw, filename, time_unit, rate_unit, synthetic, lower, upper)
except ValueError as exc:
    st.error(str(exc))
    st.stop()
counts = summary['rows']
for col, (key, title) in zip(st.columns(4), [('input','Input records'), ('retained','Valid records'), ('excluded','Excluded records'), ('selected','Plotted / exported')]):
    col.metric(title, counts[key])
if counts['excluded']:
    st.warning(f"{counts['excluded']} records excluded. Every occurrence of duplicate timestamps is excluded; no averaging or silent deduplication.")
if not selected:
    st.warning('No valid rows in this interval. The export contains a header only.')
fig = go.Figure(go.Scatter(x=[r['time'] for r in selected], y=[r['rate'] for r in selected], mode='markers', marker=dict(size=6,color='#1f2a5a'), error_y=dict(type='data', array=[r['rate_error'] for r in selected], visible=True,color='#2ba69a'), customdata=[r['source_row'] for r in selected], hovertemplate='Time: %{x}<br>Rate: %{y}<br>Input record: %{customdata}<extra></extra>'))
fig.update_layout(height=390, template='plotly_white', margin=dict(l=40,r=20,t=40,b=45), xaxis_title=f'Time ({time_unit})', yaxis_title=f'Count rate ({rate_unit})', title='Synthetic example · illustrative values' if synthetic else 'Uploaded light curve · supplied uncertainties', dragmode='zoom')
st.plotly_chart(fig, width='stretch', config={'scrollZoom':True,'displaylogo':False}, key=f'plot_{identity}')
st.caption(f"Interval [{lower:g}, {upper:g}] {time_unit} · {counts['outside_interval']} valid records outside interval · Drag to zoom; double-click to reset.")
a,b,c = st.columns(3)
a.download_button('Download plotted rows · CSV', selected_csv, 'synthetic_selected_rows.csv' if synthetic else 'selected_rows.csv', 'text/csv', width='stretch')
b.download_button('Download run summary · JSON', summary_json, 'run_summary.json', 'application/json', width='stretch')
c.download_button('Download review bundle · ZIP', bundle, 'lightcurve_review.zip', 'application/zip', width='stretch')
with st.expander('Validation audit · every input record'):
    st.write(POLICY)
    st.dataframe(pd.DataFrame(audit), hide_index=True, width='stretch')
    st.download_button('Download validation audit', audit_csv, 'validation_audit.csv', 'text/csv')
with st.expander('Plotted rows & provenance'):
    st.dataframe(pd.DataFrame(selected), hide_index=True, width='stretch')
    st.json(summary)
st.caption('Kalinova Pvt Ltd · Bengaluru · Prototype for workflow review; no variability or physical claims.')
