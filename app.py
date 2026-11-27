import json
from flask import Flask, render_template, request, Response, stream_with_context
from src.scraper import NavegadorScraper
from src.searcher import buscar_links_produtos
from src.extractor import (
    interpretar_pedido_usuario,
    extrair_dados_produto,
    recomendar_melhor_opcao,
)

app = Flask(__name__)

def _evento_sse(dados: dict) -> str:
    """Formata um dicionário no padrão Server-Sent Events."""
    return f"data: {json.dumps(dados, ensure_ascii=False)}\n\n"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/pesquisar", methods=["POST"])
def pesquisar():
    body = request.get_json(silent=True) or {}
    pedido = (body.get("pedido") or "").strip()
    limite = int(body.get("limite", 5))

    if not pedido:
        return {"erro": "Informe o que deseja comprar."}, 400

    def gerar_fluxo():
        try:
            yield _evento_sse({"tipo": "status", "mensagem": "Interpretando seus critérios de compra com IA..."})
            criterios = interpretar_pedido_usuario(pedido)
            yield _evento_sse({
                "tipo": "criterios",
                "termo": criterios.termo_busca,
                "orcamento": criterios.orcamento_maximo,
            })

            produtos_validos = []

            with NavegadorScraper() as navegador:
                yield _evento_sse({"tipo": "status", "mensagem": f"Buscando ofertas para '{criterios.termo_busca}' na web..."})
                links = buscar_links_produtos(navegador.driver, criterios.termo_busca, limite=limite)

                if not links:
                    yield _evento_sse({"tipo": "erro", "mensagem": "Nenhum anúncio encontrado para essa busca."})
                    return

                for i, url in enumerate(links, start=1):
                    yield _evento_sse({
                        "tipo": "status",
                        "mensagem": f"Analisando oferta {i} de {len(links)}...",
                    })

                    try:
                        markdown = navegador.extrair_markdown(url)
                        if len(markdown) < 1000:
                            continue

                        produto = extrair_dados_produto(markdown, url)
                        if produto.eh_acessorio_ou_peca_avulsa or not produto.disponivel:
                            continue

                        preco_ref = produto.preco_a_vista or produto.preco_parcelado
                        if criterios.orcamento_maximo and preco_ref and preco_ref > criterios.orcamento_maximo:
                            continue

                        dados = produto.model_dump()
                        dados["url"] = url
                        produtos_validos.append(dados)

                        yield _evento_sse({"tipo": "produto", "dados": dados})
                    except Exception:
                        continue

            if not produtos_validos:
                yield _evento_sse({
                    "tipo": "erro",
                    "mensagem": "Nenhum produto aprovado dentro do orçamento ou especificações informadas.",
                })
                return

            yield _evento_sse({"tipo": "status", "mensagem": "Comparando especificações e gerando veredito final..."})
            veredito = recomendar_melhor_opcao(pedido, produtos_validos)
            yield _evento_sse({"tipo": "veredito", "texto": veredito})
            yield _evento_sse({"tipo": "fim"})

        except Exception as e:
            yield _evento_sse({"tipo": "erro", "mensagem": f"Erro interno: {str(e)}"})

    return Response(stream_with_context(gerar_fluxo()), mimetype="text/event-stream")

if __name__ == "__main__":
    app.run(debug=True, port=5000)