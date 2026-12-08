"""Conferência de uma fatura integral em reais contra um pedido."""
from decimal import Decimal, InvalidOperation
import re


def dinheiro(valor):
    texto = str(valor).strip().replace(',', '.')
    if not re.fullmatch(r'\d{1,10}(\.\d{1,2})?', texto):
        raise ValueError('Informe valores em reais, com até duas casas e sem separador de milhar.')
    return Decimal(texto)


def indexar(itens):
    if not isinstance(itens, list) or not 1 <= len(itens) <= 500:
        raise ValueError('Informe de 1 a 500 itens.')
    resultado = {}
    for item in itens:
        sku = str(item.get('sku') or '').strip().upper()
        qtd = str(item.get('quantidade', '')).strip()
        if not sku or sku in resultado:
            raise ValueError('Confira os códigos dos itens: há código vazio ou repetido.')
        if not re.fullmatch(r'[1-9]\d{0,6}', qtd):
            raise ValueError('A quantidade deve ser um inteiro positivo de até sete dígitos.')
        resultado[sku] = (int(qtd), dinheiro(item.get('unitario')))
    return resultado


def conferir(fatura, pedidos):
    referencia = str(fatura.get('pedido') or '').strip().upper()
    pedido = next((p for p in pedidos if p['pedido'] == referencia), None)
    if pedido is None:
        raise ValueError('Pedido não localizado. Confira o número no documento.')
    if not str(fatura.get('fornecedor') or '').strip():
        raise ValueError('Preencha o fornecedor para conferir.')
    solicitado = indexar(pedido['itens'])
    cobrado = indexar(fatura.get('itens'))
    avisos = []
    if fatura['fornecedor'].strip().casefold() != pedido['fornecedor'].strip().casefold():
        avisos.append('Fornecedor diferente do pedido.')
    linhas = []
    previsto = faturado = Decimal('0.00')
    for sku in sorted(solicitado.keys() | cobrado.keys()):
        qp, pp = solicitado.get(sku, (0, Decimal('0')))
        qf, pf = cobrado.get(sku, (0, Decimal('0')))
        motivos = []
        if sku not in solicitado:
            motivos.append('Item extra')
        elif sku not in cobrado:
            motivos.append('Item ausente')
        else:
            if qp != qf:
                motivos.append('Quantidade')
            if pp != pf:
                motivos.append('Preço unitário')
        previsto += qp * pp
        faturado += qf * pf
        linhas.append([sku, qp, str(pp), qf, str(pf), str(qf*pf-qp*pp), ', '.join(motivos) or 'Confere'])
    if dinheiro(fatura.get('total')) != faturado:
        avisos.append('O total declarado difere da soma dos itens da fatura.')
    revisar = bool(avisos) or any(l[-1] != 'Confere' for l in linhas)
    return dict(linhas=linhas, previsto=str(previsto), faturado=str(faturado),
                diferenca=str(faturado-previsto), avisos=avisos, revisar=revisar)
