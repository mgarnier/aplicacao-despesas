const formulario = document.querySelector("#formulario");
const descricao = document.querySelector("#descricao");
const botao = document.querySelector("#classificar");
const mensagem = document.querySelector("#mensagem");
const resultado = document.querySelector("#resultado");
const categoria = document.querySelector("#categoria");

descricao.addEventListener("input", () => {
    mensagem.textContent = "";
    resultado.hidden = true;
});

formulario.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    mensagem.textContent = "";
    resultado.hidden = true;

    const texto = descricao.value.trim();
    if (!texto) {
        mensagem.textContent = "Informe uma descrição de despesa não vazia.";
        descricao.focus();
        return;
    }

    descricao.disabled = true;
    botao.disabled = true;
    botao.textContent = "Classificando...";

    try {
        let resposta;
        try {
            resposta = await fetch("/classificar", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ descricao: texto }),
            });
        } catch {
            mensagem.textContent = "Não foi possível conectar à aplicação. Tente novamente.";
            return;
        }

        let dados;
        try {
            dados = await resposta.json();
        } catch {
            mensagem.textContent = "A aplicação retornou uma resposta inválida.";
            return;
        }

        if (!resposta.ok) {
            mensagem.textContent = typeof dados?.erro === "string"
                ? dados.erro
                : "Não foi possível classificar a despesa.";
            return;
        }

        if (typeof dados?.categoria !== "string" || !dados.categoria.trim()) {
            mensagem.textContent = "A aplicação retornou uma resposta inválida.";
            return;
        }

        categoria.textContent = dados.categoria;
        resultado.hidden = false;
    } finally {
        descricao.disabled = false;
        botao.disabled = false;
        botao.textContent = "Classificar despesa";
    }
});
