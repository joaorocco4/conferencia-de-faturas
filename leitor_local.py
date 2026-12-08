import re
from io import BytesIO
from decimal import Decimal
from pypdf import PdfReader
from pypdf.errors import PdfReadError

VALOR = r'\d+(?:,\d{2})'
ITEM = re.compile(rf'(\S+)\s+(.+?)\s+(\d+)\s+({VALOR})\s+({VALOR})')


def extrair(pdf):
    if not pdf.startswith(b'%PDF-'):
        raise ValueError('Selecione um PDF válido.')
    try:
        leitor = PdfReader(BytesIO(pdf))
        if leitor.is_encrypted or len(leitor.pages) != 1:
            raise ValueError('Use uma fatura de uma página sem senha.')
        texto = leitor.pages[0].extract_text() or ''
    except (PdfReadError, OSError) as erro:
        raise ValueError('Não foi possível ler o PDF.') from erro
    linhas = [l.strip() for l in texto.splitlines() if l.strip()]
    if not linhas:
        raise ValueError('O documento precisa ter texto selecionável.')

    def campo(rotulo):
        valores = [l[len(rotulo):].strip() for l in linhas if l.startswith(rotulo)]
        if len(valores) != 1 or not valores[0]:
            raise ValueError(f'Campo ausente ou repetido: {rotulo}')
        return valores[0]

    if campo('Moeda:') != 'BRL':
        raise ValueError('A moeda do documento deve ser BRL.')
    cabecalho = next((i for i,l in enumerate(linhas) if l.startswith('SKU ') and 'Quantidade' in l), None)
    total = campo('Total da fatura:').removeprefix('R$').strip()
    if cabecalho is None or not re.fullmatch(VALOR, total) or not linhas[-1].startswith('Total da fatura:'):
        raise ValueError('Layout diferente da fatura de exemplo.')
    itens = []
    for linha in linhas[cabecalho+1:-1]:
        m = ITEM.fullmatch(linha)
        if not m:
            raise ValueError('Item ilegível. Confira o layout do PDF.')
        sku, descricao, quantidade, unitario, subtotal = m.groups()
        if sku in {'-', '—'}:
            sku = ''
        preco = unitario.replace(',', '.')
        if Decimal(preco)*int(quantidade) != Decimal(subtotal.replace(',', '.')):
            raise ValueError(f'Subtotal inconsistente no PDF para {sku}.')
        itens.append(dict(sku=sku, descricao=descricao, quantidade=int(quantidade), unitario=preco))
    if not itens:
        raise ValueError('Fatura sem itens.')
    return dict(pedido=campo('Pedido de compra:'), fornecedor=campo('Fornecedor:'),
                total=total.replace(',', '.'), itens=itens)
