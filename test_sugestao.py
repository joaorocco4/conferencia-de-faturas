import unittest
from app import PEDIDOS
from sugestao import preparar_revisao, sugerir


class SugestaoLocal(unittest.TestCase):
    def test_dez_descricoes_rotuladas(self):
        exemplos = [
            ('Suporte ajustável p/ monitor', 'SUP-10'),
            ('Monitor: suporte', 'SUP-10'),
            ('Suporte de monitor', 'SUP-10'),
            ('Cabo HDMI', 'CAB-02'),
            ('HDMI — cabo', 'CAB-02'),
            ('Cabo HDMI preto', 'CAB-02'),
            ('Suporte para notebook', None),
            ('Cabo USB', None),
            ('Adaptador HDMI', None),
            ('Monitor de mesa', None),
        ]
        for texto, esperado in exemplos:
            with self.subTest(texto=texto):
                resultado = sugerir(texto, PEDIDOS[0]['itens'])
                self.assertEqual(resultado and resultado['sku'], esperado)

    def test_empate_exige_revisao(self):
        itens = [dict(sku=sku, descricao='Cabo HDMI') for sku in ['A', 'B']]
        self.assertIsNone(sugerir('Cabo HDMI', itens))

    def test_sugestao_nao_preenche_sku(self):
        f = {'pedido': 'PC-1042', 'itens': [dict(sku='', descricao='Cabo HDMI')]}
        item = preparar_revisao(f, PEDIDOS)['itens'][0]
        self.assertEqual(item['sugestao']['sku'], 'CAB-02')
        self.assertEqual(item['sku'], '')
