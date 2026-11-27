from pydantic import BaseModel, Field
from typing import Optional

class ProdutoExtraido(BaseModel):
    nome: str = Field(
        description="Nome completo, marca e modelo principal do produto"
    )
    preco_a_vista: Optional[float] = Field(
        default=None,
        description="Valor numérico do preço à vista (PIX ou boleto). Retorne None se não encontrar."
    )
    preco_parcelado: Optional[float] = Field(
        default=None,
        description="Valor total numérico a prazo/parcelado. Retorne None se não encontrar."
    )
    disponivel: bool = Field(
        description="True se o produto estiver disponível para compra, False se estiver esgotado ou indisponível."
    )
    voltagem: Optional[str] = Field(
        default=None,
        description="Voltagem do aparelho (ex: '110V', '220V', 'Bivolt') ou None se não se aplicar ao tipo de produto."
    )
    especificacoes_principais: list[str] = Field(
        description="Lista com até 5 especificações técnicas mais relevantes extraídas da página."
    )
    eh_acessorio_ou_peca_avulsa: bool = Field(
        description="True se o anúncio for apenas um acessório, capa, controle remoto, suporte ou peça de reposição em vez do produto principal."
    )

class IntencaoCompra(BaseModel):
    termo_busca: str = Field(
        description="Termo de pesquisa limpo e objetivo para buscar em e-commerces (ex: 'Smart TV 43 QLED')"
    )
    orcamento_maximo: Optional[float] = Field(
        default=None,
        description="Valor máximo em reais que o usuário aceita pagar, ou None se não informou limite."
    )
    requisitos_obrigatorios: list[str] = Field(
        default_factory=list,
        description="Características exigidas pelo usuário (ex: ['43 polegadas', 'QLED'])"
    )