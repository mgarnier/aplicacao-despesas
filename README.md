# Aplicação de classificação de despesas

A aplicação recebe uma descrição de despesa em português e apresenta uma categoria sugerida pelo modelo. A página e a API são servidas pelo Flask; a aplicação não utiliza banco de dados.

## Ambiente

Use Python 3.15.1, versão utilizada no treinamento do modelo local. As dependências estão fixadas em [requirements.txt](requirements.txt), e as versões do modelo estão registradas em [modelo_despesas_metadados.json](modelo/modelo_despesas_metadados.json).

No PowerShell, a partir da pasta `aplicacao-despesas`, confira a versão e crie o ambiente virtual na primeira execução:

```powershell
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Se `python` não estiver disponível no PATH ou apontar para outra versão, use o caminho do executável Python 3.15.1 no lugar de `python`. Nas próximas execuções, use o ambiente `.venv` já criado.

## Executar a aplicação

Na pasta da aplicação, inicie o servidor local:

```powershell
.\.venv\Scripts\python.exe app.py
```

Abra `http://127.0.0.1:5000/` no navegador, informe uma descrição e selecione **Classificar despesa**. Por exemplo, `paguei o aluguel` retorna a sugestão **Moradia**. É necessário habilitar JavaScript.

Mantenha o terminal aberto enquanto utiliza a aplicação; pressione `Ctrl+C` nele para encerrar o servidor. O servidor Flask utilizado é destinado ao desenvolvimento local, não à implantação em produção.

## API

Em outro terminal, envie uma descrição para classificação:

```powershell
Invoke-RestMethod -Uri 'http://127.0.0.1:5000/classificar' -Method Post `
  -ContentType 'application/json; charset=utf-8' `
  -Body '{"descricao":"paguei o aluguel"}'
```

O endpoint retorna JSON no formato `{"categoria": "Moradia"}`. Uma descrição ausente, vazia ou inválida, ou um JSON malformado, retorna status 400; uma requisição sem conteúdo JSON retorna 415. Nessas situações, a resposta contém uma mensagem no campo `erro`.

## Testes funcionais

Para executar os testes da página e da API, a partir da pasta da aplicação:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Esses testes verificam o funcionamento da aplicação; não medem o desempenho do modelo.

## Base de avaliação do modelo

A base fixa [avaliacao_despesas.csv](tests/dados/avaliacao_despesas.csv) contém 59 despesas em português, distribuídas entre as sete categorias. Ela é utilizada no teste de desempenho; o arquivo traz o identificador original, o texto e a categoria original em inglês.

Fonte: [LazyFinance/ExpenseDataset, partição `test_clean`](https://huggingface.co/datasets/LazyFinance/ExpenseDataset/blob/e00137f3f18266ddc9000042492367d6d506c6ff/data/test_clean.jsonl), revisão `e00137f3f18266ddc9000042492367d6d506c6ff`, de LazyFinance, sob licença [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). A base foi adaptada: foram selecionados os registros `pt-BR` com categoria, mantidos apenas identificador, transcrição e categoria, e removidos os espaços nas extremidades do texto.

Conforme o notebook, o modelo local foi treinado com `train` e `validation`, sem usar `test_clean` no treinamento. Não foram encontrados textos exatamente iguais entre a base de avaliação e essas partições, após remoção de espaços nas extremidades e comparação sem distinção de maiúsculas e minúsculas. Isso não descarta textos semelhantes. O notebook já utilizou `test_clean` para avaliação final; por isso, esta base não substitui uma avaliação nova e independente. Modelos futuros também não devem ser treinados com ela.

Os registros são sintéticos e a amostra é pequena; os resultados não demonstram desempenho em despesas reais.

### Critério de desempenho

O critério escolhido para o teste de desempenho é **F1 macro maior ou igual a 0,90**, sem arredondamento antes da comparação. A média considera igualmente as sete categorias, combinando precisão e revocação em cada uma.

Esse limiar é uma meta para o MVP, não uma garantia de desempenho em produção. O modelo selecionado no notebook obteve F1 macro de 0,824849 na validação, antes do retreinamento final com treino e validação; esse resultado não é diretamente comparável ao teste do modelo final na base fixa.

Para executar o teste de desempenho, instale as dependências de [requirements-dev.txt](requirements-dev.txt) e execute o PyTest a partir da pasta da aplicação:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest tests/test_desempenho_modelo.py -q -s
```

O teste carrega o mesmo modelo utilizado pela aplicação, informa o F1 macro e falha caso ele fique abaixo do limiar. Erros de carregamento ou problemas na base também causam falha. Execute-o antes de implantar um modelo substituto; não há bloqueio automático de implantação configurado.

### Resultado da validação

Em 19/12/2026, o modelo local preservado obteve F1 macro de **0,9161998132586368** na base fixa e passou no teste. Em uma cópia isolada, um classificador de controle que sempre prevê Educação obteve **0,03411513859275053** e foi reprovado. O modelo original não foi substituído.

O classificador de controle foi usado apenas nessa verificação e não é executado automaticamente pelo comando acima. Os resultados dependem do modelo e da base utilizados e não comprovam desempenho em dados reais.

## Modelo

`modelo\modelo_despesas.joblib` é uma cópia do modelo local preservado no repositório do notebook; não é o modelo exportado pela execução no Colab. O pipeline já inclui a transformação do texto e o classificador. Arquivos `joblib` só devem ser carregados de fontes confiáveis.

A aplicação verifica na inicialização se a versão do scikit-learn e as classes do modelo correspondem aos metadados. Se houver erro de carregamento ou incompatibilidade, confira os arquivos do modelo e reinstale as dependências do arquivo `requirements.txt` no ambiente virtual.

As categorias são: Alimentação, Compras, Educação, Entretenimento, Moradia, Saúde e Transporte. O modelo sempre sugere uma delas, inclusive para descrições fora do escopo. Os dados de treinamento são sintéticos; seu desempenho em despesas reais não foi estabelecido. Confira a sugestão antes de utilizá-la.
