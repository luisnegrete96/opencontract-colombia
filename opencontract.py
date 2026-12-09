"""Revisión documental preliminar basada en reglas, no en asesoría jurídica."""
import argparse
import json
import re
import unicodedata
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path
from xml.etree import ElementTree as ET

MAX_BYTES = 10 * 1024 * 1024
MAX_XML = 20 * 1024 * 1024

@dataclass(frozen=True)
class Hallazgo:
    tema: str
    nivel: str
    observacion: str
    sugerencia: str


def normalizar(texto):
    texto = unicodedata.normalize('NFKD', texto.lower())
    return ' '.join(''.join(c for c in texto if not unicodedata.combining(c)).split())


def extraer(archivo):
    archivo = Path(archivo)
    if archivo.stat().st_size > MAX_BYTES:
        raise ValueError('El archivo supera 10 MB.')
    if archivo.suffix.lower() == '.txt':
        return archivo.read_text(encoding='utf-8-sig')
    if archivo.suffix.lower() != '.docx':
        raise ValueError('Formatos admitidos: TXT y DOCX.')
    ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    with zipfile.ZipFile(archivo) as z:
        info = z.getinfo('word/document.xml')
        if info.file_size > MAX_XML:
            raise ValueError('El contenido XML supera 20 MB.')
        root = ET.fromstring(z.read(info))
    return '\n'.join(''.join(n.text or '' for n in p.findall('.//w:t', ns)) for p in root.findall('.//w:p', ns))


PERFILES = {
    'estudio_previo': [
        ('Necesidad', r'justificacion|descripcion de la necesidad|necesidad que|necesidad de', 'Identificar la necesidad y explicar por qué se requiere contratar.'),
        ('Objeto', r'\bobjeto\b', 'Incluir un objeto contractual concreto, verificable y relacionado con la necesidad.'),
        ('Obligaciones', r'obligaciones|actividades especificas', 'Precisar actividades y entregables acordes con el objeto y el plazo.'),
        ('Plazo', r'\bplazo\b|duracion|termino de ejecucion', 'Definir el plazo de ejecución y el evento a partir del cual se cuenta.'),
        ('Valor estimado', r'valor estimado|valor del contrato|presupuesto|cuantia', 'Verificar el valor estimado y su soporte, según corresponda.'),
        ('Riesgos', r'\briesgos?\b', 'Verificar el análisis de riesgos o su documento separado, si corresponde.'),
    ],
    'modificacion': [
        ('Identificación', r'contrato\s*(?:no\.?|n[oú]mero|n[°º]|ggc|cd|[0-9])', 'Identificar el contrato y la modificación solicitada.'),
        ('Justificación', r'justificacion|motivos|razones|necesidad', 'Explicar las razones concretas de la modificación y su relación con el objeto.'),
        ('Condiciones modificadas', r'clausula|plazo|valor|obligaciones|suspension', 'Precisar qué condiciones se modifican y cómo quedan.'),
        ('Garantías', r'garantias?|poliza|amparos?', 'Verificar si corresponde actualizar garantías o justificar su no aplicación.'),
    ],
}


def analizar(texto, perfil='estudio_previo'):
    if perfil not in PERFILES:
        raise ValueError('Perfil no reconocido.')
    if not texto.strip():
        raise ValueError('El documento no contiene texto analizable.')
    t = normalizar(texto)
    hallazgos = []
    for tema, patron, sugerencia in PERFILES[perfil]:
        if not re.search(patron, t):
            hallazgos.append(Hallazgo(tema, 'Verificar', f'No se detectaron palabras clave asociadas a {tema.lower()}. Puede estar en otro documento o bajo otra denominación.', sugerencia))
    if re.search(r'\[\s*(?:pendiente|completar|xx+|fecha|valor)\s*\]|\b(?:por definir|por diligenciar|pendiente de diligenciar)\b|_{3,}', t):
        hallazgos.append(Hallazgo('Campos pendientes', 'Revisar', 'Se encontraron posibles marcadores de información pendiente.', 'Completar los campos con soportes verificables antes de finalizar el documento.'))
    if re.search(r'\bpaz y salvo\b', t) and re.search(r'pagos? pendientes?|cuentas? de cobro pendientes?|sin pagos?', t):
        hallazgos.append(Hallazgo('Coherencia de pagos', 'Revisar', 'Se detectaron expresiones de paz y salvo junto con posibles referencias a pagos pendientes; pueden referirse a hechos distintos.', 'Contrastar las afirmaciones con la ejecución financiera y los soportes de pago.'))
    return hallazgos


def reporte(texto, perfil):
    return {'perfil': perfil, 'metodo': 'Reglas de palabras clave; no valida requisitos legales ni hechos.', 'hallazgos': [asdict(x) for x in analizar(texto, perfil)]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archivo', type=Path)
    parser.add_argument('--perfil', choices=PERFILES, default='estudio_previo')
    parser.add_argument('--salida', type=Path, help='Ruta opcional del reporte JSON.')
    args = parser.parse_args()
    try:
        resultado = json.dumps(reporte(extraer(args.archivo), args.perfil), ensure_ascii=False, indent=2)
        if args.salida:
            args.salida.write_text(resultado + '\n', encoding='utf-8')
        else:
            print(resultado)
    except (OSError, ValueError, UnicodeError, zipfile.BadZipFile, KeyError, ET.ParseError) as e:
        parser.exit(1, f'Error: {e}\n')

if __name__ == '__main__':
    main()
