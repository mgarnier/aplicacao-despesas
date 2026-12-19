# Aplicação de classificação de despesas

A aplicação recebe uma descrição de despesa e apresenta uma categoria sugerida pelo modelo.

## Ambiente

O modelo local foi treinado com Python 3.15.1. As dependências estão fixadas em [requirements.txt](requirements.txt), incluindo as versões usadas pelo modelo, registradas em [modelo_despesas_metadados.json](modelo/modelo_despesas_metadados.json).

No PowerShell, a partir desta pasta, usando Python 3.15.1:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Se `python` não estiver disponível no PATH, substitua-o pelo caminho do executável Python 3.15.1.

## Executar a aplicação

Na pasta da aplicação, inicie o servidor local:

```powershell
.\.venv\Scripts\python.exe app.py
```

Abra `http://127.0.0.1:5000/` no navegador, informe uma descrição e selecione **Classificar despesa**. É necessário habilitar JavaScript.

## API

Em outro terminal, envie uma descrição para classificação:

```powershell
Invoke-RestMethod -Uri 'http://127.0.0.1:5000/classificar' -Method Post `
  -ContentType 'application/json; charset=utf-8' `
  -Body '{"descricao":"paguei o aluguel"}'
```

O endpoint retorna JSON no formato `{"categoria": "Moradia"}`. Uma descrição ausente, vazia ou inválida retorna status 400; uma requisição sem conteúdo JSON retorna 415. Nessas situações, a resposta contém uma mensagem no campo `erro`.

Para executar os testes funcionais do back-end:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

## Modelo

`modelo\modelo_despesas.joblib` é uma cópia do modelo local preservado no repositório do notebook; não é o modelo exportado pela execução no Colab. O pipeline já inclui a transformação do texto e o classificador. Arquivos `joblib` só devem ser carregados de fontes confiáveis.

O modelo sempre sugere uma das sete categorias, inclusive para descrições fora do escopo. Os dados de treinamento são sintéticos; seu desempenho em despesas reais não foi estabelecido.
