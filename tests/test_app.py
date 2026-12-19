import unittest
from unittest.mock import patch

from app import app, categorias, modelo


class ClassificarTest(unittest.TestCase):
    def setUp(self) -> None:
        self.cliente = app.test_client()

    def test_pagina_inicial_e_arquivos_da_interface(self) -> None:
        pagina = self.cliente.get("/")

        self.assertEqual(pagina.status_code, 200)
        self.assertIn("Classificador de despesas", pagina.get_data(as_text=True))
        for caminho in ("/static/estilo.css", "/static/aplicacao.js"):
            with self.subTest(caminho=caminho):
                resposta = self.cliente.get(caminho)
                try:
                    self.assertEqual(resposta.status_code, 200)
                finally:
                    resposta.close()

    def test_classifica_descricao_e_traduz_categoria(self) -> None:
        with patch.object(modelo, "predict", return_value=["Housing"]) as predizer:
            resposta = self.cliente.post("/classificar", json={"descricao": "  aluguel  "})

        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta.get_json(), {"categoria": "Moradia"})
        predizer.assert_called_once_with(["aluguel"])

    def test_classifica_com_modelo_real(self) -> None:
        resposta = self.cliente.post("/classificar", json={"descricao": "paguei o aluguel"})

        self.assertEqual(resposta.status_code, 200)
        self.assertIn(resposta.get_json()["categoria"], categorias.values())

    def test_rejeita_descricoes_invalidas(self) -> None:
        for dados in ({}, {"descricao": None}, {"descricao": 10}, {"descricao": "  "}):
            with self.subTest(dados=dados):
                resposta = self.cliente.post("/classificar", json=dados)
                self.assertEqual(resposta.status_code, 400)
                self.assertIn("erro", resposta.get_json())

    def test_rejeita_json_que_nao_e_objeto(self) -> None:
        resposta = self.cliente.post("/classificar", json=["aluguel"])

        self.assertEqual(resposta.status_code, 400)
        self.assertIn("erro", resposta.get_json())

    def test_rejeita_json_malformado(self) -> None:
        resposta = self.cliente.post("/classificar", data="{", content_type="application/json")

        self.assertEqual(resposta.status_code, 400)
        self.assertIn("erro", resposta.get_json())

    def test_rejeita_conteudo_que_nao_e_json(self) -> None:
        resposta = self.cliente.post("/classificar", data="aluguel", content_type="text/plain")

        self.assertEqual(resposta.status_code, 415)
        self.assertIn("erro", resposta.get_json())
