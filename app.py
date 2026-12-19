import json
from pathlib import Path

import joblib
import sklearn
from flask import Flask, Response, jsonify, render_template, request
from werkzeug.exceptions import BadRequest


diretorio_modelo = Path(__file__).resolve().parent / "modelo"
with (diretorio_modelo / "modelo_despesas_metadados.json").open(encoding="utf-8") as arquivo:
    metadados = json.load(arquivo)

if sklearn.__version__ != metadados["scikit_learn"]:
    raise RuntimeError(
        f"Versão incompatível do scikit-learn: esperada {metadados['scikit_learn']}, "
        f"encontrada {sklearn.__version__}."
    )

modelo = joblib.load(diretorio_modelo / "modelo_despesas.joblib")
categorias = metadados["categorias"]
if set(modelo.classes_) != set(categorias):
    raise RuntimeError("As categorias do modelo diferem dos metadados.")

app = Flask(__name__)


@app.get("/")
def inicio() -> str:
    return render_template("index.html")


@app.post("/classificar")
def classificar() -> Response | tuple[Response, int]:
    if not request.is_json:
        return jsonify(erro="O conteúdo deve ser JSON."), 415

    try:
        dados = request.get_json()
    except BadRequest:
        return jsonify(erro="JSON inválido."), 400

    if not isinstance(dados, dict):
        return jsonify(erro="O conteúdo JSON deve ser um objeto."), 400

    descricao = dados.get("descricao")
    if not isinstance(descricao, str) or not descricao.strip():
        return jsonify(erro="Informe uma descrição de despesa não vazia."), 400

    classe = str(modelo.predict([descricao.strip()])[0])
    return jsonify(categoria=categorias[classe])


if __name__ == "__main__":
    app.run(debug=False)
