"""Toolkit entry point. Each released tool also runs independently."""
import streamlit as st
st.navigation([
    st.Page('home.py', title='Toolkit home', icon='🔭', default=True),
    st.Page('images/app.py', title='FITS Image Viewer', icon='🔭', url_path='images'),
    st.Page('lightcurve/app.py', title='Light Curve Explorer', icon='📈', url_path='lightcurve'),
    st.Page('optical/app.py', title='Optical Spectrum Explorer', icon='🌈', url_path='optical'),
]).run()
