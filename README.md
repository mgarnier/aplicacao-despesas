# Aplicação de classificação de despesas

Preparação da aplicação full stack. O back-end Flask e a interface serão implementados nos próximos passos.

## Ambiente

O modelo local foi treinado com Python 3.15.1. As dependências estão fixadas em [requirements.txt](requirements.txt), incluindo as versões usadas pelo modelo, registradas em [modelo_despesas_metadados.json](modelo/modelo_despesas_metadados.json).

No PowerShell, a partir desta pasta, usando Python 3.15.1:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Se `python` não estiver disponível no PATH, substitua-o pelo caminho do executável Python 3.15.1.

## Modelo

`modelo\modelo_despesas.joblib` é uma cópia do modelo local preservado no repositório do notebook; não é o modelo exportado pela execução no Colab. O pipeline já inclui a transformação do texto e o classificador. Arquivos `joblib` só devem ser carregados de fontes confiáveis.

O modelo sempre sugere uma das sete categorias, inclusive para descrições fora do escopo. Os dados de treinamento são sintéticos; seu desempenho em despesas reais não foi estabelecido.
