from pathlib import Path
import hashlib
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from optical.core import WAVELENGTH_UNITS,FLUX_UNITS,CONVENTIONS,KINDS,validate,export_run
from lightcurve.core import csv_bytes

st.set_page_config(page_title='Kalinova | Optical Spectrum Explorer',page_icon='🌈',layout='wide')
st.markdown('<style>.block-container{padding-top:4rem;max-width:1250px}.stApp{background:#f7f7f4}h1,h2,h3{color:#1f2a5a}[data-testid="stMetric"]{background:white;border:1px solid #e4e4de;border-radius:10px;padding:12px}</style>',unsafe_allow_html=True)
st.caption('KALINOVA / SPECTRUM EXPLORER / OPTICAL CSV v1')
st.title('Optical Spectrum Explorer')
st.write('Inspect wavelength samples, export a window, and review an emission-line centroid.')
with st.sidebar:
 st.header('Optical input')
 source=st.radio('Spectrum source',['Synthetic example','Upload CSV'])
 synthetic=source=='Synthetic example'
 if synthetic:
  raw=(Path(__file__).parent/'data/synthetic_spectrum.csv').read_bytes()
  filename='synthetic_spectrum.csv';wu='Angstrom';fu='erg / (s cm2 Angstrom)';convention='vacuum';kind='synthetic'
  st.success('Synthetic Gaussian + constant continuum. No telescope data.')
  st.caption('Designed centre: 5000 Angstrom; continuum: 1e-16 erg / (s cm2 Angstrom).')
 else:
  upload=st.file_uploader('Optical CSV (maximum 5 MiB)',type=['csv'],max_upload_size=5)
  wu=st.selectbox('Wavelength unit (required)',WAVELENGTH_UNITS,index=None)
  fu=st.selectbox('Flux unit (required)',FLUX_UNITS,index=None)
  convention=st.selectbox('Wavelength convention (required)',CONVENTIONS,index=None)
  kind=st.selectbox('Data origin (required)',KINDS[1:],index=None)
  if upload is None:st.info('Choose a CSV with wavelength, flux and optional flux_error.');st.stop()
  raw=upload.getvalue();filename=upload.name
  if not all((wu,fu,convention,kind)):st.info('Declare units, wavelength convention and data origin to review this upload.');st.stop()
 st.divider()
 st.caption('Adapter: optical_csv_v1. All required metadata are declared here; CSV carries no embedded units. No conversions or network data calls.')
 st.caption('Additional columns are ignored. Model and residual columns are not auto-detected or interpreted.')
try:rows,audit,cols=validate(raw)
except ValueError as exc:st.error(str(exc));st.stop()
st.info(f'{kind.upper()} · {filename} · {wu} · {fu} · {convention} wavelengths')
if not rows:
 st.error('No valid samples remain. Correct the input after reviewing the audit.')
 st.dataframe(pd.DataFrame(audit),hide_index=True)
 st.download_button('Download validation audit',csv_bytes(audit,['source_row',*cols,'status','reason']),'optical_audit.csv','text/csv')
 st.stop()
identity=hashlib.sha256(raw+f'{wu}|{fu}|{convention}|{kind}'.encode()).hexdigest()[:16]
st.subheader('Wavelength window')
st.caption('Inclusive endpoints, without interpolation. Drag zoom changes the view; these fields define the plotted and exported samples.')
a,b,c=st.columns(3)
lower=a.number_input(f'Start wavelength ({wu})',value=float(rows[0]['wavelength']),format='%.9g',key=f'lo_{identity}')
upper=b.number_input(f'End wavelength ({wu})',value=float(rows[-1]['wavelength']),format='%.9g',key=f'hi_{identity}')
continuum=c.number_input('Constant continuum (flux units)',value=1e-16 if synthetic else 0.0,format='%.8e',key=f'cont_{identity}')
try:selected,audit,summary,data,js,bundle=export_run(raw,filename,wu,fu,convention,kind,lower,upper,continuum)
except ValueError as exc:st.error(str(exc));st.stop()
for col,(field,label) in zip(st.columns(4),[('input','Input samples'),('retained','Valid samples'),('excluded','Excluded samples'),('selected','Plotted / exported')]):col.metric(label,summary['rows'][field])
if summary['rows']['excluded']:st.warning(f"{summary['rows']['excluded']} samples excluded; inspect the audit. All duplicate wavelength occurrences are excluded.")
if not selected:st.warning('No valid samples in this window; CSV export contains a header only.')
figure=go.Figure(go.Scatter(x=[r['wavelength'] for r in selected],y=[r['flux'] for r in selected],mode='lines+markers',line=dict(color='#1f2a5a'),marker=dict(size=3),connectgaps=False,
 error_y=dict(type='data',array=[r['flux_error'] for r in selected],color='#2ba69a') if 'flux_error' in cols else None,name='Synthetic flux' if synthetic else 'Supplied model' if kind.startswith('model') else 'Measured flux (user-declared)'))
figure.add_hline(y=continuum,line_dash='dash',line_color='#b36a22',annotation_text='Declared constant continuum')
figure.update_layout(template='plotly_white',height=380,margin=dict(l=40,r=20,t=40,b=50),xaxis_title=f'Wavelength ({wu}; {convention})',yaxis_title=f'Flux ({fu})',title='Synthetic spectrum — not an observation' if synthetic else kind,dragmode='zoom')
st.plotly_chart(figure,width='stretch',config={'scrollZoom':True,'displaylogo':False},key=f'optical_{identity}')
if 'flux_error' not in cols:st.caption('No flux_error column: no uncertainty bars are available.')
st.caption('Lines connect retained samples for visual guidance, including across gaps. No interpolation is added to the export. Not a fit or residual plot.')
m=summary['centroid']
st.subheader('Emission-line centroid · constant-continuum assumption')
if m['value'] is None:st.info('Centroid unavailable for this window and continuum.')
else:st.metric(f"Centroid ({wu}; {convention})",f"{m['value']:.8g}")
for warning in m['warnings']:st.warning(warning)
st.caption('No centroid uncertainty, line identification or detection significance. A numeric centroid is a review aid, not evidence for an astrophysical line.')
a,b,c=st.columns(3)
a.download_button('Download selected samples · CSV',data,'synthetic_selected_spectrum.csv' if synthetic else 'selected_spectrum.csv','text/csv',width='stretch')
b.download_button('Download spectrum summary · JSON',js,'spectrum_summary.json','application/json',width='stretch')
c.download_button('Download spectrum bundle · ZIP',bundle,'spectrum_review.zip','application/zip',width='stretch')
with st.expander('Method & reliability'):
 st.write(m['method'])
 st.write('Use an isolated emission line with a known locally constant continuum and adequate sampling. Absorption, blends, slopes, bad samples, noise and truncated windows can bias the value. Negative excesses are kept, not clipped. Supplied flux errors are shown but not used as weights. No air/vacuum, rest/observed, wavelength or flux conversion is performed.')
with st.expander('Validation audit · every input sample'):
 st.dataframe(pd.DataFrame(audit),hide_index=True,width='stretch')
 st.download_button('Download validation audit',csv_bytes(audit,['source_row',*cols,'status','reason']),'optical_audit.csv','text/csv')
with st.expander('Metadata & exact selected samples'):
 st.json(summary);st.dataframe(pd.DataFrame(selected),hide_index=True,width='stretch')
