import csv
from pathlib import Path

from sklearn.metrics import f1_score

from app import categorias, modelo


BASE_AVALIACAO = Path(__file__).resolve().parent / "dados" / "avaliacao_despesas.csv"
LIMIAR_F1_MACRO = 0.90


def test_desempenho_modelo() -> None:
    with BASE_AVALIACAO.open(encoding="utf-8", newline="") as arquivo:
        leitor = csv.DictReader(arquivo)
        assert leitor.fieldnames == ["id", "texto", "categoria"], "Colunas da base inválidas."
        registros = list(leitor)

    assert len(registros) == 59, "A base de avaliação deve conter 59 registros."
    assert all(
        registro["id"] and registro["texto"].strip() and registro["categoria"]
        for registro in registros
    ), "A base contém campos vazios."
    assert len({registro["id"] for registro in registros}) == len(registros), (
        "A base contém identificadores duplicados."
    )

    classes = set(categorias)
    esperadas = [registro["categoria"] for registro in registros]
    assert len(classes) == 7 and set(esperadas) == classes, (
        "As categorias da base devem corresponder às sete categorias da aplicação."
    )

    predicoes = modelo.predict([registro["texto"] for registro in registros])
    assert set(predicoes).issubset(classes), "O modelo previu categorias desconhecidas."
    f1_macro = float(
        f1_score(esperadas, predicoes, labels=sorted(classes), average="macro", zero_division=0)
    )
    print(f"\nF1 macro: {f1_macro} | limiar: {LIMIAR_F1_MACRO:.2f}")
    assert f1_macro >= LIMIAR_F1_MACRO, (
        f"F1 macro {f1_macro} abaixo do limiar {LIMIAR_F1_MACRO:.2f}."
    )
