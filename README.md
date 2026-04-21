# 🥩 Meat Fat Analyzer API

Uma API RESTful construída em Python para análise de imagens e cálculo automático do percentual de gordura (marmoreio) em cortes de carne, utilizando técnicas de Visão Computacional Clássica e Machine Learning.

Este projeto nasceu como uma refatoração de um antigo script estatístico em R (baseado em Random Forest pixel-a-pixel) para um sistema robusto, escalável e arquitetado para produção.

## 🚀 Tecnologias e Arquitetura

* **Linguagem:** Python 3.10+
* **Framework Web:** FastAPI (alta performance, tipagem estática e documentação automática)
* **Visão Computacional & ML:** OpenCV e Scikit-Learn (K-Means Clustering)
* **Padrão Arquitetural:** Clean Architecture / Hexagonal Architecture

O sistema foi desenhado com forte desacoplamento entre a regra de negócio e os frameworks externos. O algoritmo de detecção (Core Domain) é agnóstico à internet, facilitando a troca da API Web por uma interface CLI ou a substituição do algoritmo K-Means por modelos de Deep Learning no futuro.

### Estrutura de Diretórios
```text
src/
├── core/                  # Regras de Negócio e Domínio (Imutável)
│   ├── analyzer.py        # Casos de uso e Padrão Strategy para Analisadores
│   └── entities.py        # Contratos de dados (Dataclasses e Enums)
├── infrastructure/        # Adaptadores e Frameworks (Volátil)
│   └── web/
│       ├── api.py         # Factory de inicialização do FastAPI
│       └── routes.py      # Endpoints HTTP e injeção de dependências
└── utils/                 # Funções auxiliares genéricas
```

## ⚙️ Como a Fase 1 (MVP) funciona

Atualmente, o sistema utiliza uma abordagem *Zero-Labeling* baseada em cores:
1. Recebe os bytes da imagem da carne via requisição HTTP `POST`.
2. O algoritmo `K-Means` agrupa os pixels da imagem em 3 clusters distintos (Fundo, Gordura e Carne Magra).
3. Uma heurística de luminosidade classifica automaticamente qual cluster representa cada componente.
4. A API retorna as porcentagens exatas e uma imagem (em Base64) contendo a máscara de segmentação visual (ex: carne em vermelho, gordura em verde).

## 💻 Como rodar localmente

1. Clone este repositório:
```bash
git clone [https://github.com/seu-usuario/meat-fat-analyzer.git](https://github.com/seu-usuario/meat-fat-analyzer.git)
cd meat-fat-analyzer
```

2. Crie e ative um ambiente virtual:
```bash
python -m venv venv
# Linux/Mac: source venv/bin/activate
# Windows: venv\Scripts\activate
```

3. Instale as dependências:
```bash
pip install fastapi uvicorn opencv-python numpy scikit-learn python-multipart
```

4. Inicie o servidor:
```bash
uvicorn src.infrastructure.web.api:app --reload
```

5. Acesse a documentação interativa (Swagger UI) para testar a API com suas próprias imagens:
Acesse no seu navegador: `http://127.0.0.1:8000/docs`

## 🛣️ Roadmap e Próximos Passos (Fase 2)

* [ ] **Integração com Foundation Models:** Substituir a segmentação básica do fundo da foto pelo `Segment Anything Model (SAM)` da Meta, isolando o bife com precisão cirúrgica antes da análise de cor.
* [ ] **Testes Automatizados:** Implementação de suíte de testes com `pytest` para a camada Core.
* [ ] **Containerização:** Criação de `Dockerfile` e `docker-compose` para simplificar o deploy.
