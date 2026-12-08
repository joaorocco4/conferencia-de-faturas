"""Recuperação lexical local: TF-IDF das descrições do pedido e similaridade de cosseno."""
from collections import Counter
from math import log, sqrt
import re
import unicodedata


def palavras(texto):
    normalizado = unicodedata.normalize('NFKD', texto.casefold())
    termos = re.findall(r'[a-z0-9]+', normalizado.encode('ascii', 'ignore').decode())
    return Counter(t for t in termos if t not in {'de', 'da', 'do', 'para', 'p', 'com'})


def sugerir(descricao, itens):
    consulta = palavras(descricao)
    if not consulta or not itens:
        return None
    documentos = [palavras(item['descricao']) for item in itens]
    frequencias = Counter(t for doc in documentos for t in doc)
    def peso(t):
        return 1 + log((1 + len(itens)) / (1 + frequencias[t]))
    def norma(doc):
        return sqrt(sum((n * peso(t)) ** 2 for t, n in doc.items()))
    candidatos = []
    for item, doc in zip(itens, documentos):
        if not doc:
            continue
        produto = sum(n * consulta[t] * peso(t)**2 for t, n in doc.items())
        score = produto / (norma(doc) * norma(consulta))
        candidatos.append((score, item, doc))
    candidatos.sort(key=lambda c: c[0], reverse=True)
    if not candidatos:
        return None
    score, item, doc = candidatos[0]
    # Recusar termos essenciais ausentes ou empate entre itens semelhantes.
    if score < 0.55 or not doc.keys() <= consulta.keys():
        return None
    if len(candidatos) > 1 and score - candidatos[1][0] < 0.12:
        return None
    return {'sku': item['sku'], 'descricao': item['descricao']}


def preparar_revisao(fatura, pedidos):
    itens = next((p['itens'] for p in pedidos if p['pedido'] == fatura['pedido']), [])
    for linha in fatura['itens']:
        if not linha.get('sku'):
            linha['sugestao'] = sugerir(linha.get('descricao', ''), itens)
    return fatura
