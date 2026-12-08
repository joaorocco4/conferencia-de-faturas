import json
import unittest
from pathlib import Path
from leitor_local import extrair
from motor import conferir

PASTA = Path(__file__).resolve().parent


class LeituraLocal(unittest.TestCase):
    def test_pdf_ate_resultado(self):
        fatura = extrair((PASTA / 'fatura_exemplo.pdf').read_bytes())
        self.assertEqual(fatura['pedido'], 'PC-1042')
        self.assertEqual(fatura['fornecedor'], 'Oficina Sul')
        self.assertEqual(fatura['total'], '580.00')
        pedidos = json.loads((PASTA / 'pedidos.json').read_text(encoding='utf-8-sig'))
        resultado = conferir(fatura, pedidos)
        self.assertEqual(resultado['diferenca'], '30.00')
        self.assertTrue(resultado['revisar'])

    def test_recusa_arquivo_invalido(self):
        with self.assertRaises(ValueError):
            extrair(b'arquivo de texto')
