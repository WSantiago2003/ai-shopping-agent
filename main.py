from src.scraper import NavegadorScraper
from src.searcher import buscar_links_produtos
from src.extractor import (
    interpretar_pedido_usuario,
    extrair_dados_produto,
    recomendar_melhor_opcao,
)

def main():
    pedido = input("O que você deseja comprar hoje? (ex: Smart TV 43 QLED até R$ 1800): ").strip()
    if not pedido:
        return

    print("\n1. Interpretando seus critérios de compra...")
    criterios = interpretar_pedido_usuario(pedido)
    print(f"   Busca: '{criterios.termo_busca}' | Orçamento máx: {criterios.orcamento_maximo}")

    produtos_validos = []

    with NavegadorScraper() as navegador:
        print("\n2. Pesquisando ofertas na web (sessão única)...")
        links = buscar_links_produtos(navegador.driver, criterios.termo_busca, limite=5)
        print(f"   {len(links)} anúncios encontrados.")

        for i, url in enumerate(links, start=1):
            print(f"\n3.{i}. Analisando produto {i}/{len(links)}: {url}")
            try:
                markdown = navegador.extrair_markdown(url)
                if len(markdown) < 1000:
                    print("     [Ignorado] Página bloqueada ou incompleta.")
                    continue

                produto = extrair_dados_produto(markdown, url)
                dados = produto.model_dump()
                dados["url"] = url

                if produto.eh_acessorio_ou_peca_avulsa:
                    print(f"     [Descartado - Acessório] {produto.nome}")
                    continue

                if not produto.disponivel:
                    print(f"     [Descartado - Indisponível] {produto.nome}")
                    continue

                preco_ref = produto.preco_a_vista or produto.preco_parcelado
                if criterios.orcamento_maximo and preco_ref and preco_ref > criterios.orcamento_maximo:
                    print(f"     [Descartado - Acima do orçamento: R$ {preco_ref}] {produto.nome}")
                    continue

                print(f"     [Aprovado] {produto.nome} — R$ {preco_ref}")
                produtos_validos.append(dados)

            except Exception as erro:
                print(f"     [Erro ao analisar link]: {erro}")

    if not produtos_validos:
        print("\nNenhum produto aprovado dentro dos critérios informados.")
        return

    print("\n" + "=" * 50)
    print(f"4. VEREDITO DO PERSONAL SHOPPER AI ({len(produtos_validos)} opções comparadas)")
    print("=" * 50)
    veredito = recomendar_melhor_opcao(pedido, produtos_validos)
    print(veredito)

if __name__ == "__main__":
    main()