---
title: Personal Shopper AI
emoji: 🛒
colorFrom: blue
colorTo: green
sdk: docker
app_port: 7860
---

# 🛒 Personal Shopper AI — Agente Autônomo de Pesquisa e Comparação de Preços

Agente de Inteligência Artificial desenvolvido em Python, com arquitetura Full-Stack, capaz de interpretar intenções de compra em linguagem natural, pesquisar produtos em diferentes lojas virtuais, extrair informações técnicas e comparar resultados para recomendar as melhores opções de custo-benefício.

A aplicação automatiza o processo de pesquisa de produtos na internet, combinando **LLMs**, **Web Scraping**, **automação de navegador** e **extração estruturada de informações**, apresentando os resultados progressivamente por meio de uma interface web interativa.

---

## 🎯 Problema Resolvido

Pesquisar e comparar produtos na internet pode ser um processo demorado. É necessário acessar diferentes lojas, analisar preços, verificar especificações técnicas, identificar acessórios misturados aos resultados e comparar condições de pagamento.

O **Personal Shopper AI** busca simplificar esse processo, automatizando as principais etapas da pesquisa.

A partir de uma solicitação em linguagem natural, o agente:

- Interpreta o produto desejado e o orçamento informado.
- Pesquisa em múltiplos e-commerces.
- Identifica e filtra resultados que não correspondem ao produto principal, como acessórios e peças avulsas.
- Extrai informações relevantes, como preço, disponibilidade e características técnicas.
- Organiza e compara os produtos encontrados.
- Apresenta recomendações com base nas informações coletadas.

---

## 🏗️ Arquitetura e Fluxo de Dados

O sistema utiliza uma arquitetura modular, dividida em etapas responsáveis pela interpretação da solicitação, pesquisa, extração de informações e comparação dos produtos.

```text
        [ Interface Web ou CLI ]
                  |
                  | POST /api/pesquisar
                  | Streaming SSE
                  v
       1. Intent Parser
          Gemini + Pydantic
                  |
                  v
       2. Multi-Source Searcher
          Selenium WebDriver
                  |
                  v
       3. HTML Cleaner & Scraper
          BeautifulSoup4 + html2text
                  |
                  v
       4. Structured Extractor
          Gemini + Pydantic Schema
                  |
                  v
       5. Decision Engine
          Comparação dos produtos
                  |
                  v
       [ Resultados e Recomendações ]
          Interface Web em tempo real
```

### Etapas do processamento

**1. Intent Parser — Interpretação da solicitação**

Utiliza o modelo Gemini para interpretar a intenção de compra, identificando o produto desejado, os termos de pesquisa e o orçamento máximo informado pelo usuário.

**2. Multi-Source Searcher — Pesquisa em múltiplas lojas**

Utiliza Selenium WebDriver para automatizar a navegação em diferentes lojas virtuais, coletando resultados e filtrando páginas de categorias e vitrines que não correspondem diretamente a produtos individuais.

**3. HTML Cleaner & Scraper — Extração e limpeza do conteúdo**

Realiza a coleta do conteúdo das páginas dos produtos e remove elementos HTML desnecessários, convertendo as informações relevantes para Markdown antes de encaminhá-las ao modelo de IA.

**4. Structured Extractor — Extração estruturada**

Utiliza o Gemini em conjunto com modelos Pydantic para extrair e validar informações dos produtos, como preço, disponibilidade, voltagem e identificação de acessórios ou peças avulsas.

**5. Decision Engine — Comparação e recomendação**

Compara os produtos encontrados considerando suas características e os critérios da pesquisa, apresentando as opções identificadas e o resultado da análise.

---

## ✨ Diferenciais Técnicos

- **Arquitetura Full-Stack com Streaming em Tempo Real (SSE):** o backend desenvolvido em Flask transmite o progresso da pesquisa ao frontend por meio de Server-Sent Events, permitindo acompanhar as etapas do processamento e visualizar os produtos encontrados progressivamente.

- **Extração Estruturada com Pydantic:** utilização de modelos tipados para validar as informações retornadas pela IA, incluindo preços numéricos, disponibilidade, características técnicas e identificação de acessórios.

- **Integração com Google Gemini:** utilização de modelos de linguagem para interpretar solicitações em linguagem natural, extrair informações de páginas de produtos e auxiliar no processo de comparação.

- **Automação Multiplataforma com Selenium:** gerenciamento de uma única sessão do navegador por meio de *Context Manager*, utilizando Brave no Windows e Chromium Headless em ambientes Linux e Docker.

- **Limpeza e Redução de Conteúdo HTML:** utilização de BeautifulSoup4 e html2text para remover elementos desnecessários, reduzir o volume de conteúdo enviado ao modelo de IA e facilitar a extração das informações relevantes.

- **Resiliência e Fallback de Modelos:** tratamento de falhas e indisponibilidades da API, incluindo respostas `503 UNAVAILABLE` e `429`, com mecanismo de descoberta dinâmica de modelos Gemini disponíveis na conta.

- **Interface Web Interativa:** apresentação progressiva dos resultados por meio de cards dinâmicos, utilizando JavaScript e consumo de fluxos de resposta com Fetch API Streams.

---

## 🛠️ Tecnologias Utilizadas

### Back-end e Inteligência Artificial

- **Python** — linguagem principal do projeto.
- **Flask** — microframework responsável pelas rotas e pela comunicação entre frontend e backend.
- **Gunicorn** — servidor WSGI para execução da aplicação em produção.
- **Google GenAI SDK** — integração com os modelos de Inteligência Artificial Gemini.
- **Pydantic v2** — modelagem, tipagem e validação dos dados extraídos.

### Web Scraping e Automação

- **Selenium WebDriver** — automação da navegação em lojas virtuais.
- **BeautifulSoup4** — análise e manipulação do conteúdo HTML.
- **html2text** — conversão de conteúdo HTML para Markdown.

### Front-end

- **HTML5** — estrutura da interface.
- **CSS3** — estilização e layout responsivo com Grid e Flexbox.
- **JavaScript Vanilla** — interatividade e comunicação com o backend.
- **Fetch API Streams** — consumo dos fluxos de dados enviados pelo servidor.
- **Marked.js** — interpretação e renderização de conteúdo Markdown.

### Infraestrutura e Deploy

- **Docker** — containerização da aplicação e configuração do ambiente de execução.
- **Chromium** — navegador utilizado na automação em ambientes Linux.
- **Hugging Face Spaces** — hospedagem e disponibilização da aplicação.

---

## 📂 Estrutura do Projeto

```text
ai-shopping-agent/
│
├── src/
│   ├── schemas.py        # Modelos Pydantic e estruturas de dados
│   ├── scraper.py        # Gerenciamento do navegador e limpeza do HTML
│   ├── searcher.py       # Pesquisa em múltiplas lojas e filtragem de resultados
│   └── extractor.py      # Integração com Gemini e extração estruturada
│
├── static/
│   ├── style.css         # Estilização da interface web
│   └── script.js         # Consumo do SSE e renderização dos produtos
│
├── templates/
│   └── index.html        # Template principal da aplicação
│
├── app.py                # Servidor Flask e rotas HTTP com streaming SSE
├── main.py               # Interface alternativa via linha de comando (CLI)
├── Dockerfile            # Configuração do ambiente Docker
├── requirements.txt      # Dependências do projeto
└── .env.example          # Exemplo de configuração das variáveis de ambiente
```

---

## 🚀 Como Executar Localmente

### Pré-requisitos

Antes de iniciar, certifique-se de ter instalado:

- [Python 3.11 ou superior](https://www.python.org/downloads/) (ajuste conforme a versão utilizada no projeto).
- [Git](https://git-scm.com/).
- [Google AI Studio](https://aistudio.google.com/) para obter uma chave de API do Gemini.
- Navegador compatível com a configuração do Selenium utilizada no ambiente.

### 1. Clonar o Repositório

```bash
git clone https://github.com/WSantiago2003/ai-shopping-agent.git
cd ai-shopping-agent
```

### 2. Criar e Ativar o Ambiente Virtual

**Windows (PowerShell):**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**Windows (CMD):**

```bash
python -m venv venv
venv\Scripts\activate
```

**Linux / macOS:**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar as Dependências

Com o ambiente virtual ativado, execute:

```bash
pip install -r requirements.txt
```

### 4. Configurar as Variáveis de Ambiente

Crie um arquivo `.env` na raiz do projeto, utilizando o `.env.example` como referência.

Configure sua chave de API do Google Gemini:

```env
GEMINI_API_KEY=sua_chave_aqui
```

**Importante:** mantenha sua chave de API protegida e nunca a envie ao GitHub. O arquivo `.env` deve permanecer fora do versionamento.

### 5. Iniciar a Aplicação Web

Execute:

```bash
python app.py
```

Após iniciar o servidor, acesse:

```text
http://127.0.0.1:5000
```

### 6. Executar pela Interface de Linha de Comando (CLI)

O projeto também disponibiliza uma interface alternativa pelo terminal.

Para utilizá-la, execute:

```bash
python main.py
```

---

## 🌐 Deploy e Disponibilização

A aplicação está preparada para execução em containers Docker e hospedagem no **Hugging Face Spaces**.

O ambiente de produção utiliza:

- **Docker:** configuração do ambiente de execução.
- **Chromium:** navegador utilizado pelo Selenium no container Linux.
- **Gunicorn:** servidor WSGI para disponibilização da aplicação.
- **Variáveis de ambiente:** configuração segura da chave de API do Gemini.

A configuração do Hugging Face Spaces está definida no cabeçalho YAML deste README, incluindo o SDK Docker e a porta de execução `7860`.

---

## 👨‍💻 Autor

Desenvolvido por **Wanderson Santiago** como projeto prático de desenvolvimento Full-Stack e aplicação de Inteligência Artificial.

O projeto explora a integração entre modelos de linguagem, automação de navegação, extração estruturada de informações e desenvolvimento de aplicações web, demonstrando como agentes de IA podem automatizar tarefas de pesquisa e apoiar processos de tomada de decisão.