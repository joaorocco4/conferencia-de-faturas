import unittest
from copy import deepcopy
from motor import conferir
from app import PEDIDOS


class Conferencia(unittest.TestCase):
    def setUp(self):
        self.f = deepcopy(PEDIDOS[0])
        self.f['total'] = '550.00'

    def resultado(self):
        return conferir(self.f, PEDIDOS)

    def test_igual(self):
        self.assertFalse(self.resultado()['revisar'])

    def test_preco(self):
        self.f['itens'][0]['unitario'] = '48,00'
        self.f['total'] = '580.00'
        self.assertEqual(self.resultado()['diferenca'], '30.00')

    def test_precos_incorretos_que_se_compensam(self):
        self.f['itens'][0]['unitario'] = '46.00'
        self.f['itens'][1]['unitario'] = '22.50'
        self.f['total'] = '550.00'

        resultado = self.resultado()

        self.assertEqual(resultado['diferenca'], '0.00')
        self.assertTrue(resultado['revisar'])

        divergencias = {
            linha[0]: linha[-1] for linha in resultado['linhas']
        }
        self.assertEqual(divergencias, {
            'SUP-10': 'Preço unitário',
            'CAB-02': 'Preço unitário',
        })    
    

    def test_quantidade(self):
        self.f['itens'][0]['quantidade'] = 9
        self.assertIn('Quantidade', str(self.resultado()['linhas']))

    def test_delta_zero_com_itens_distintos(self):
        self.f['itens'][0]['sku'] = 'OUTRO'
        r = self.resultado()
        self.assertEqual(r['diferenca'], '0.00')
        self.assertTrue(r['revisar'])
        self.assertIn('Item extra', str(r['linhas']))
        self.assertIn('Item ausente', str(r['linhas']))

    def test_total(self):
        self.f['total'] = '555'
        self.assertTrue(self.resultado()['avisos'])

    def test_duplicado(self):
        self.f['itens'].append(self.f['itens'][0])
        with self.assertRaises(ValueError):
            self.resultado()

    def test_referencia(self):
        self.f['pedido'] = 'OUTRO'
        with self.assertRaises(ValueError):
            self.resultado()

    def test_fornecedor(self):
        self.f['fornecedor'] = 'Outro'
        self.assertTrue(self.resultado()['revisar'])
