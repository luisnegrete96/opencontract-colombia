import tempfile
import unittest
import zipfile
from pathlib import Path
from opencontract import analizar, extraer, reporte

class TestRevision(unittest.TestCase):
    def test_completo(self):
        self.assertEqual(analizar('Justificación. Objeto. Obligaciones. Plazo. Valor estimado. Riesgos.'), [])
    def test_faltantes(self):
        temas = [x.tema for x in analizar('Objeto: servicios de apoyo.')]
        self.assertIn('Necesidad', temas)
        self.assertNotIn('Objeto', temas)
    def test_pendiente(self):
        self.assertIn('Campos pendientes', [x.tema for x in analizar('Valor: [pendiente]')])
    def test_pagos(self):
        self.assertIn('Coherencia de pagos', [x.tema for x in analizar('Paz y salvo. Pagos pendientes.')])
    def test_modificacion(self):
        self.assertEqual(analizar('Contrato No. 123. Justificación. Plazo. Garantías.', 'modificacion'), [])
    def test_vacio(self):
        with self.assertRaises(ValueError):
            reporte(' ', 'estudio_previo')
    def test_docx(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'test.docx'
            with zipfile.ZipFile(p, 'w') as z:
                z.writestr('word/document.xml', '<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body><w:p><w:r><w:t>Objeto</w:t></w:r></w:p></w:body></w:document>')
            self.assertEqual(extraer(p), 'Objeto')
    def test_txt(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)/'test.txt'
            p.write_text('Justificación', encoding='utf-8')
            self.assertEqual(extraer(p), 'Justificación')

if __name__ == '__main__':
    unittest.main()
