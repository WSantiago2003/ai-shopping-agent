import os
import sys
import time
from bs4 import BeautifulSoup
import html2text
from selenium import webdriver
from selenium.webdriver.chrome.options import Options

class NavegadorScraper:
    """Gerencia uma única instância do navegador (Brave no Windows, Chromium no Linux)."""

    def __init__(self):
        self.driver = None
        self.conversor = html2text.HTML2Text()
        self.conversor.ignore_links = True
        self.conversor.ignore_images = True
        self.conversor.body_width = 0

    def __enter__(self):
        options = Options()
        eh_linux = sys.platform.startswith("linux")

        if eh_linux:
            # Configurações obrigatórias para rodar Chromium dentro de containers Linux
            options.binary_location = "/usr/bin/chromium"
            options.add_argument("--headless=new")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
        else:
            # Caminhos locais do Brave no Windows
            caminhos_brave = [
                r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
                r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
                os.path.expandvars(r"%LOCALAPPDATA%\BraveSoftware\Brave-Browser\Application\brave.exe"),
            ]
            for caminho in caminhos_brave:
                if os.path.exists(caminho):
                    options.binary_location = caminho
                    break

        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_argument("--window-size=1920,1080")
        options.add_argument(
            "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        )
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)

        self.driver = webdriver.Chrome(options=options)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.driver:
            self.driver.quit()

    def extrair_markdown(self, url: str) -> str:
        """Navega até a URL na sessão ativa e converte o HTML renderizado em Markdown limpo."""
        self.driver.get(url)
        time.sleep(3.5)

        soup = BeautifulSoup(self.driver.page_source, "html.parser")
        for tag in soup(["script", "style", "noscript", "svg", "nav", "footer", "header", "iframe"]):
            tag.decompose()

        markdown_limpo = self.conversor.handle(str(soup))
        return markdown_limpo[:35000]