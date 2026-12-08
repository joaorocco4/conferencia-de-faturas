# Conferência de faturas e pedidos de compra

Protótipo local em Python 3.10+ com interface web em português. Compara uma fatura integral em reais com um pedido de compra cadastrado. A extração por IA é opcional. O motor calcula diferenças com Decimal e associa linhas pelo código do produto.

## Rodar no Windows

Extraia o ZIP e abra o PowerShell na pasta de app.py. Execute:

```powershell
py app.py
```

Se sua instalação usa python, execute `python app.py`. Abra http://127.0.0.1:8765 no navegador. O projeto usa apenas a biblioteca padrão do Python.

## Demonstração local

Clique em **Carregar fatura de exemplo** e depois em **Conferir valores**. Para o pedido PC-1042, o preço de dez suportes passa de R$ 45 para R$ 48. Os quatro cabos mantêm o preço. O resultado é uma diferença de R$ 30. Troque o preço para 45 e o total declarado para 550 para ver uma conferência sem divergências. O arquivo fatura_exemplo.pdf representa o mesmo cenário. O botão de exemplo usa dados pré-preenchidos, sem analisar o PDF.

## Ler um PDF com IA

Configure a variável OPENAI_API_KEY no ambiente antes de iniciar o servidor. Para escolher outro modelo compatível com PDF e saída JSON, configure OPENAI_MODEL (padrão gpt-4o-mini). Selecione um PDF e clique em **Enviar PDF para IA**. Essa ação envia o documento para a API com a sua chave e pode gerar cobrança. Comece pelo documento fictício incluído. Revise os dados ao lado do documento original e clique em Conferir valores.

## Como funciona

- app.py serve a interface local, consulta os pedidos e integra a API. A chave fica no servidor.
- pedidos.json contém os pedidos. Para experimentar outro, acrescente um registro com referência única, fornecedor e itens, e reinicie.
- motor.py compara fornecedor, SKU, quantidade e preço unitário. Aponta itens ausentes e extras e verifica se o total declarado coincide com a soma dos itens.
- index.html permite revisar os campos antes da comparação.
- test_motor.py cobre oito cenários. Rode `py -m unittest -v`.

## Escopo e limites

Uso local individual, um pedido por fatura, quantidades inteiras e preços em reais com até duas casas decimais. Pressupõe valores sem frete, impostos e descontos adicionais. Códigos repetidos precisam de revisão. A extração pode errar mesmo quando a soma confere. Não há histórico persistente das conferências, controle de recebimento ou autorização de pagamento.

## Experimento para o portfólio

Prepare PDFs fictícios com layouts diferentes e rotule os campos esperados antes de processá-los. Registre os acertos por campo e se a divergência final foi detectada. Avalie separadamente a extração do PDF e as regras de conferência. Inclua exemplos de erros e o tamanho da amostra no README.
