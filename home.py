import streamlit as st
st.set_page_config(page_title='Kalinova Astronomy Toolkit', page_icon='🔭', layout='wide')
st.caption('KALINOVA · ASTRONOMY TOOLKIT · v0.2.0')
st.title('Inspect data. Preserve your choices.')
st.write('Small local tools for research groups to evaluate with synthetic examples or their own approved tables.')
a,b=st.columns(2)
with a:
 st.subheader('X-ray Light Curve Explorer')
 st.write('Validate time, rate and uncertainty columns. Select an interval and export the exact plotted records with an audit trail.')
 st.page_link('lightcurve/app.py',label='Open Light Curve Explorer')
with b:
 st.subheader('Optical Spectrum Explorer')
 st.write('Inspect wavelength and flux samples. Declare units and coordinate conventions. Export a window and review an emission-line centroid with explicit continuum assumptions.')
 st.page_link('optical/app.py',label='Open Optical Spectrum Explorer')
st.info('Both examples are synthetic. These tools run locally without an API key or cloud data service.')
st.markdown('[Code, quick start and methods](https://github.com/karthikab7/kalinova-astronomy-toolkit)')
st.caption('Released checkpoint: Phase 1 + Phase 2A. X-ray spectrum adapters, gamma-ray SEDs and FITS image inspection are future milestones.')
