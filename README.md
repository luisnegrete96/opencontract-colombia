# OpenContract Colombia

Herramienta abierta para apoyar la revisión preliminar de documentos de contratación estatal en Colombia. **Estado: prototipo inicial (v0.1).** No está afiliada a ninguna entidad pública ni a Colombia Compra Eficiente.

## Propósito

Facilitar la identificación de posibles omisiones, campos pendientes y señales de inconsistencias en estudios previos y modificaciones contractuales. Está dirigida a profesionales jurídicos, equipos administrativos y personas interesadas en la contratación pública. El impacto es potencial: todavía no se acreditan usuarios, descargas ni adopción institucional.

## Funciones actuales

- Lectura local de documentos TXT (UTF-8) y DOCX (texto del cuerpo, incluidas tablas).
- Dos perfiles de revisión: estudios previos y modificaciones contractuales.
- Detección por palabras clave de apartados posiblemente ausentes y campos pendientes; alerta preliminar sobre expresiones de paz y salvo y pagos pendientes.
- Observaciones y sugerencias de revisión, exportables en JSON.
- Interfaz de navegador opcional mediante Streamlit.

La herramienta no comprueba el cumplimiento normativo, no usa IA actualmente, no analiza imágenes ni PDF, y no verifica datos en SECOP. La mera presencia de una palabra no acredita que un requisito esté satisfecho. Algunos elementos pueden constar en anexos o no resultar aplicables. El DOCX se analiza sin comentarios, encabezados, imágenes ni notas al pie.

## Instalación y uso

Requiere Python 3.10 o posterior. Desde la carpeta del proyecto:

```bash
python opencontract.py examples/estudio_previo_ficticio.txt
python opencontract.py examples/modificacion_ficticia.txt --perfil modificacion --salida reporte.json
python -m unittest discover -s tests -v
```

El modo de consola no necesita dependencias externas. Para la interfaz opcional:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Abre la dirección local que muestra Streamlit. Utiliza exclusivamente documentos de prueba, públicos o cuyo tratamiento esté autorizado. No publiques documentos contractuales internos, datos personales o credenciales en GitHub. La interfaz procesa archivos en el servidor donde se ejecute; no se recomienda desplegarla públicamente sin controles adicionales.

## Próximos pasos propuestos

- Mejorar la extracción de secciones y las alertas de coherencia entre objeto, necesidad, obligaciones y plazo.
- Añadir soporte PDF y exportación a Word, con pruebas de precisión y seguridad.
- Explorar integración opcional de modelos de lenguaje, con anonimización, consentimiento y revisión humana.
- Documentar las reglas con fuentes normativas oficiales, vigencia y ámbito de aplicación, revisadas por profesionales.
- Recoger retroalimentación real y medir falsos positivos y utilidad.

## Contribuir

Se reciben propuestas, casos ficticios y pruebas a través de issues y pull requests una vez publicado el repositorio. Ver CONTRIBUTING.md.

## Licencia y alcance

MIT. Esta herramienta no constituye asesoría jurídica ni reemplaza el criterio del profesional responsable.

## English summary

OpenContract Colombia is an early-stage, open-source, rules-based document review prototype for Colombian public procurement. It flags possible missing sections, placeholders and selected textual inconsistencies in TXT and DOCX documents. The current release does not use AI, and no adoption or usage metrics have been established. Future plans include better document parsing, optional privacy-conscious AI assistance and validation with public or synthetic examples. Human legal review remains essential.
