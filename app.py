"""Interfaz local opcional: streamlit run app.py."""
import json
import tempfile
from pathlib import Path
import streamlit as st
from opencontract import extraer, reporte, MAX_BYTES

st.set_page_config(page_title='OpenContract Colombia', page_icon='⚖️')
st.title('OpenContract Colombia')
st.caption('Prototipo abierto de revisión documental preliminar')
st.warning('No sustituye la revisión jurídica. No cargues documentos reservados o datos personales sin autorización. El análisis por reglas no utiliza inteligencia artificial ni certifica cumplimiento normativo.')
perfil = st.selectbox('Tipo de documento', ['estudio_previo', 'modificacion'], format_func=lambda x: {'estudio_previo':'Estudio previo','modificacion':'Modificación contractual'}[x])
modo = st.radio('Fuente', ['Pegar texto', 'Cargar archivo TXT/DOCX'], horizontal=True)
texto = ''
archivo = None
if modo == 'Pegar texto':
    texto = st.text_area('Texto del documento', height=220)
else:
    archivo = st.file_uploader('Documento (máximo 10 MB)', type=['txt', 'docx'])
if st.button('Analizar documento', type='primary'):
    try:
        if archivo is not None:
            if archivo.size > MAX_BYTES:
                raise ValueError('El archivo supera 10 MB.')
            with tempfile.TemporaryDirectory() as tmp:
                ruta = Path(tmp) / ('documento' + Path(archivo.name).suffix.lower())
                ruta.write_bytes(archivo.getvalue())
                texto = extraer(ruta)
        resultado = reporte(texto, perfil)
        st.subheader(f"Hallazgos preliminares: {len(resultado['hallazgos'])}")
        if not resultado['hallazgos']:
            st.info('No se activaron reglas. Esto no acredita que el documento esté completo o correcto.')
        for h in resultado['hallazgos']:
            with st.expander(f"{h['nivel']} · {h['tema']}", expanded=True):
                st.write(h['observacion'])
                st.markdown('**Sugerencia de revisión:**')
                st.write(h['sugerencia'])
        st.download_button('Descargar reporte JSON', json.dumps(resultado, ensure_ascii=False, indent=2), 'reporte.json', 'application/json')
    except Exception as e:
        st.error(f'No fue posible analizar el documento: {e}')
