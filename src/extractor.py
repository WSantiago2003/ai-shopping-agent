import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from src.schemas import ProdutoExtraido

load_dotenv()

def _buscar_modelos_disponiveis(client: genai.Client) -> list[str]:
    """Lista modelos Gemini ativos na conta que suportam geração de texto."""
    modelos = ["gemini-3.1-flash-lite", "gemini-3.8-flash"]
    try:
        for m in client.models.list():
            nome = m.name.replace("models/", "")
            acoes = getattr(m, "supported_actions", []) or []
            if (
                "gemini" in nome
                and "generateContent" in acoes
                and not any(x in nome for x in ["embedding", "imagen", "image", "veo", "tts", "audio", "robotics"])
                and nome not in modelos
            ):
                modelos.append(nome)
    except Exception:
        pass
    return modelos

def extrair_dados_produto(conteudo_markdown: str, url: str) -> ProdutoExtraido:
    """Usa o Gemini para interpretar o Markdown da página e retornar um objeto ProdutoExtraido."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY não encontrada no arquivo .env")

    client = genai.Client(api_key=api_key)

    # Envia os primeiros 18.000 caracteres (onde ficam título, preço e ficha técnica)
    # para acelerar o processamento e evitar filas no servidor
    prompt = f"""
    Analise o conteúdo abaixo extraído da página de um e-commerce ({url}) e extraia os dados estruturados do produto principal anunciado.
    
    Regras importantes:
    - Ignore produtos sugeridos, anúncios relacionados ou itens de "quem viu também comprou".
    - Converta os preços para float puro (ex: R$ 1.299,90 -> 1299.90).
    - Se houver preço com desconto no PIX/boleto e preço normal no cartão, preencha ambos nos respectivos campos.
    - Se o anúncio for apenas de um acessório (ex: controle remoto, capa, cabo, suporte) e não do aparelho principal, marque 'eh_acessorio_ou_peca_avulsa' como True.

    Conteúdo da página:
    {conteudo_markdown[:18000]}
    """

    modelos = _buscar_modelos_disponiveis(client)
    ultimo_erro = None

    for modelo in modelos:
        try:
            response = client.models.generate_content(
                model=modelo,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=ProdutoExtraido,
                    temperature=0.1,
                ),
            )
            print(f"   Extraído com sucesso usando o modelo: {modelo}")
            return ProdutoExtraido.model_validate_json(response.text)
        except Exception as e:
            ultimo_erro = e
            if any(cod in str(e) for cod in ["503", "429", "404"]):
                print(f"   Modelo {modelo} indisponível no momento, alternando...")
                time.sleep(1)
                continue
            raise e

    raise ultimo_erro

from src.schemas import ProdutoExtraido, IntencaoCompra

def interpretar_pedido_usuario(pedido: str) -> IntencaoCompra:
    """Transforma o pedido em linguagem natural do usuário em critérios estruturados de busca."""
    api_key = os.getenv("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    prompt = f"""
    Extraia a intenção de compra do seguinte pedido do usuário:
    "{pedido}"
    """

    for modelo in _buscar_modelos_disponiveis(client):
        try:
            response = client.models.generate_content(
                model=modelo,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    response_schema=IntencaoCompra,
                    temperature=0.1,
                ),
            )
            return IntencaoCompra.model_validate_json(response.text)
        except Exception as e:
            if any(cod in str(e) for cod in ["503", "429", "404"]):
                continue
            raise e

def recomendar_melhor_opcao(pedido: str, produtos_validos: list[dict]) -> str:
    """Compara os produtos filtrados e gera uma recomendação final justificada."""
    api_key = os.getenv("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)

    prompt = f"""
    Você é um Personal Shopper especialista. O usuário pediu: "{pedido}".
    Abaixo estão os produtos reais encontrados e validados:
    {produtos_validos}

    Compare as opções encontradas e recomende a melhor escolha custo-benefício, citando nome, preço e o motivo técnico da escolha. Seja direto e objetivo.
    """

    for modelo in _buscar_modelos_disponiveis(client):
        try:
            response = client.models.generate_content(
                model=modelo,
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0.3),
            )
            return response.text
        except Exception as e:
            if any(cod in str(e) for cod in ["503", "429", "404"]):
                continue
            raise e