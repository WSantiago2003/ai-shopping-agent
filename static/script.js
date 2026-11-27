const form = document.getElementById("form-pesquisa");
const inputPedido = document.getElementById("input-pedido");
const btnBuscar = document.getElementById("btn-buscar");
const painelStatus = document.getElementById("painel-status");
const loader = document.getElementById("loader");
const textoStatus = document.getElementById("texto-status");
const detalhesCriterios = document.getElementById("detalhes-criterios");
const secaoVeredito = document.getElementById("secao-veredito");
const conteudoVeredito = document.getElementById("conteudo-veredito");
const secaoProdutos = document.getElementById("secao-produtos");
const gridProdutos = document.getElementById("grid-produtos");
const contadorProdutos = document.getElementById("contador-produtos");

let totalProdutos = 0;

document.querySelectorAll(".chip").forEach((chip) => {
    chip.addEventListener("click", () => {
        inputPedido.value = chip.dataset.query;
        form.dispatchEvent(new Event("submit"));
    });
});

function formatarMoeda(valor) {
    if (valor === null || valor === undefined) return "Consultar loja";
    return valor.toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}

function extrairDominio(url) {
    try {
        return new URL(url).hostname.replace("www.", "");
    } catch {
        return "Loja Online";
    }
}

function adicionarCardProduto(produto) {
    totalProdutos++;
    contadorProdutos.textContent = totalProdutos;
    secaoProdutos.classList.remove("hidden");

    const preco = produto.preco_a_vista ?? produto.preco_parcelado;
    const specsHtml = (produto.especificacoes_principais || [])
        .slice(0, 4)
        .map((spec) => `<li>${spec}</li>`)
        .join("");

    const card = document.createElement("article");
    card.className = "product-card";
    card.innerHTML = `
        <div>
            <div class="store-tag">${extrairDominio(produto.url)} ${produto.voltagem ? `• ${produto.voltagem}` : ""}</div>
            <h3>${produto.nome}</h3>
            <div class="price">${formatarMoeda(preco)}</div>
            <ul class="specs-list">${specsHtml}</ul>
        </div>
        <a href="${produto.url}" target="_blank" rel="noopener noreferrer" class="btn-loja">
            Ver oferta na loja ↗
        </a>
    `;
    gridProdutos.appendChild(card);
}

form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const pedido = inputPedido.value.trim();
    if (!pedido) return;

    // Reset da interface
    totalProdutos = 0;
    contadorProdutos.textContent = "0";
    gridProdutos.innerHTML = "";
    detalhesCriterios.textContent = "";
    secaoProdutos.classList.add("hidden");
    secaoVeredito.classList.add("hidden");
    painelStatus.classList.remove("hidden");
    loader.classList.remove("hidden");
    textoStatus.textContent = "Iniciando agente de pesquisa...";
    btnBuscar.disabled = true;

    try {
        const response = await fetch("/api/pesquisar", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ pedido, limite: 5 }),
        });

        const reader = response.body.getReader();
        const decoder = new TextDecoder("utf-8");
        let buffer = "";

        while (true) {
            const { value, done } = await reader.read();
            if (done) break;

            buffer += decoder.decode(value, { stream: true });
            const partes = buffer.split("\n\n");
            buffer = partes.pop();

            for (const parte of partes) {
                if (!parte.startsWith("data: ")) continue;
                const evento = JSON.parse(parte.replace("data: ", ""));

                if (evento.tipo === "status") {
                    textoStatus.textContent = evento.mensagem;
                } else if (evento.tipo === "criterios") {
                    const orcamentoTxt = evento.orcamento
                        ? `Orçamento máximo: ${formatarMoeda(evento.orcamento)}`
                        : "Sem limite de orçamento";
                    detalhesCriterios.textContent = `Termo: "${evento.termo}" | ${orcamentoTxt}`;
                } else if (evento.tipo === "produto") {
                    adicionarCardProduto(evento.dados);
                } else if (evento.tipo === "veredito") {
                    conteudoVeredito.innerHTML = DOMPurify.sanitize(marked.parse(evento.texto));
                    secaoVeredito.classList.remove("hidden");
                } else if (evento.tipo === "erro") {
                    textoStatus.textContent = evento.mensagem;
                    loader.classList.add("hidden");
                } else if (evento.tipo === "fim") {
                    textoStatus.textContent = "Pesquisa concluída com sucesso!";
                    loader.classList.add("hidden");
                }
            }
        }
    } catch (erro) {
        textoStatus.textContent = "Erro de conexão com o servidor.";
        loader.classList.add("hidden");
    } finally {
        btnBuscar.disabled = false;
    }
});