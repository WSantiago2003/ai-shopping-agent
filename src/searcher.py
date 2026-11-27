import time
from urllib.parse import quote_plus
from selenium import webdriver
from selenium.webdriver.common.by import By

DOMINIOS_IGNORADOS = [
    "youtube.com", "facebook.com", "instagram.com", "tiktok.com",
    "twitter.com", "x.com", "reddit.com", "wikipedia.org",
    "techtudo.com.br", "canaltech.com.br", "tudocelular.com",
    "reclameaqui.com.br", "buscape.com.br", "zoom.com.br", "duckduckgo.com"
]

PADROES_CATEGORIA = [
    "lista.mercadolivre.com.br",
    "/s?k=",
    "/busca",
    "/pesquisa",
    "/categoria",
    "/c/",
    "/b?",
]

def _eh_anuncio_valido(url: str) -> bool:
    """Filtra fora redes sociais, reviews e páginas genéricas de vitrine/categoria."""
    if not url or not url.startswith("http"):
        return False

    url_lower = url.lower().rstrip("/")
    if any(dominio in url_lower for dominio in DOMINIOS_IGNORADOS):
        return False

    if any(padrao in url_lower for padrao in PADROES_CATEGORIA) or url_lower.endswith("/b"):
        return False

    return True

def buscar_links_produtos(driver: webdriver.Chrome, termo_busca: str, limite: int = 5) -> list[str]:
    """Pesquisa o produto em múltiplas fontes reutilizando o navegador ativo."""
    links_encontrados = []

    # 1. Busca aberta na web (tenta capturar até 2 anúncios diretos de outras lojas)
    query_web = quote_plus(f"{termo_busca} comprar online")
    driver.get(f"https://duckduckgo.com/?q={query_web}&kl=br-pt&ia=web")
    time.sleep(3.5)

    resultados_web = driver.find_elements(By.CSS_SELECTOR, "a[data-testid='result-title-a']")
    for el in resultados_web:
        href = el.get_attribute("href")
        if _eh_anuncio_valido(href) and href not in links_encontrados:
            links_encontrados.append(href)
        if len(links_encontrados) >= 2:
            break

    # 2. Completa com anúncios diretos da Amazon para garantir 3 a 4 opções comparáveis
    driver.get(f"https://www.amazon.com.br/s?k={quote_plus(termo_busca)}")
    time.sleep(3)

    resultados_amazon = driver.find_elements(
        By.CSS_SELECTOR, "div[data-component-type='s-search-result'] a.a-link-normal[href*='/dp/']"
    )
    for el in resultados_amazon:
        href = el.get_attribute("href")
        if href and "/dp/" in href:
            url_limpa = href.split("?")[0].split("/ref=")[0]
            if url_limpa not in links_encontrados:
                links_encontrados.append(url_limpa)
            if len(links_encontrados) >= limite:
                break

    return links_encontrados[:limite]