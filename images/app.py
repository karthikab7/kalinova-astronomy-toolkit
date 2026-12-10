"""Offline Streamlit wrapper for the same browser calculation/rendering code."""
import base64
import json
from pathlib import Path
import streamlit as st
ROOT=Path(__file__).resolve().parents[1]
st.set_page_config(page_title='Kalinova | FITS Image Viewer',page_icon='🔭',layout='wide')
st.caption('FITS IMAGE WORKSPACE · same browser adapter as the public workbench')
html=(ROOT/'image.html').read_text()
html=html.replace('<link rel="stylesheet" href="web/style.css">','<style>'+(ROOT/'web/style.css').read_text()+'</style>')
code='\n'.join((ROOT/'web'/name).read_text().replace('export ','') for name in ['sha256.js','fits.js'])
viewer='\n'.join(line for line in (ROOT/'web/viewer.js').read_text().splitlines() if not line.startswith('import '))
examples={name:base64.b64encode((ROOT/'images/data'/name).read_bytes()).decode() for name in ['synthetic-optical.fits','synthetic-xray.fits']}
script='<script>window.KALINOVA_EXAMPLES='+json.dumps(examples)+'</script><script type="module">'+code+'\n'+viewer+'</script>'
html=html.replace('<script type="module" src="web/viewer.js"></script>',script)
html=html.replace('href="index.html"','href="https://karthikab7.github.io/kalinova-astronomy-toolkit/"').replace('href="docs/image-viewer.md"','href="https://github.com/karthikab7/kalinova-astronomy-toolkit/blob/main/docs/image-viewer.md"')
st.iframe(html,height=1250,alt='FITS image workspace with local upload, image display and region controls')
