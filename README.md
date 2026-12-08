# Conferência de faturas e pedidos de compra

Protótipo local em Python 3.10+ com interface web em português. Compara uma fatura integral em reais com um pedido de compra cadastrado. A leitura do PDF de exemplo acontece no computador, sem API. O motor calcula diferenças com Decimal e associa linhas pelo código do produto.

## Rodar no Windows

Extraia o ZIP e abra o PowerShell na pasta de app.py. Execute:

```powershell
py -m pip install -r requirements.txt
py app.py
```

Se sua instalação usa python, execute `python app.py`. Abra http://127.0.0.1:8765 no navegador. O leitor local usa a biblioteca pypdf.

## Demonstração local

Clique em **Carregar fatura de exemplo** e depois em **Conferir valores**. Para o pedido PC-1042, o preço de dez suportes passa de R$ 45 para R$ 48. Os quatro cabos mantêm o preço. O resultado é uma diferença de R$ 30. Troque o preço para 45 e o total declarado para 550 para ver uma conferência sem divergências. O arquivo fatura_exemplo.pdf representa o mesmo cenário. O botão de exemplo usa dados pré-preenchidos, sem analisar o PDF.

## Ler um PDF localmente

Escolha fatura_exemplo.pdf e clique em **Ler PDF localmente**. Revise os campos e confira. O leitor reconhece texto selecionável no layout fornecido, em BRL. Documentos digitalizados e layouts diferentes exigem outra estratégia de extração. A leitura funciona offline após instalar as dependências.

## Como funciona

- app.py serve a interface e consulta os pedidos. leitor_local.py extrai os campos e valida o layout.
- pedidos.json contém os pedidos. Para experimentar outro, acrescente um registro com referência única, fornecedor e itens, e reinicie.
- motor.py compara fornecedor, SKU, quantidade e preço unitário. Aponta itens ausentes e extras e verifica se o total declarado coincide com a soma dos itens.
- index.html permite revisar os campos antes da comparação.
- test_motor.py cobre oito cenários. Rode `py -m unittest -v`.

## Escopo e limites

Uso local individual, um pedido por fatura, quantidades inteiras e preços em reais com até duas casas decimais. Pressupõe valores sem frete, impostos e descontos adicionais. Códigos repetidos precisam de revisão. A extração pode errar mesmo quando a soma confere. Não há histórico persistente das conferências, controle de recebimento ou autorização de pagamento.

## Experimento para o portfólio

Prepare PDFs fictícios com layouts diferentes e rotule os campos esperados antes de processá-los. Registre os acertos por campo e se a divergência final foi detectada. Avalie separadamente a leitura local do PDF e as regras de conferência. Inclua exemplos de erros e o tamanho da amostra no README.

## Sugestões locais para itens sem código

No layout de uma página, escreva um traço (-) na coluna SKU quando o código estiver ausente.
Carregue fatura_sem_sku.pdf e clique em Ler PDF localmente. Confirme a sugestão para cada linha antes da conferência.
O sistema compara apenas os produtos do pedido mencionado. Usa TF-IDF e similaridade de cosseno, calculados localmente em Python.
Termos do produto ausentes, baixa similaridade ou empate levam à revisão manual. A confiança depende do vocabulário do catálogo.
Um acessório descrito como “adaptador para cabo HDMI” ainda pode parecer um cabo. Confira a descrição antes de aceitar.
Os dez exemplos rotulados em test_sugestao.py são casos de demonstração com dois produtos.
