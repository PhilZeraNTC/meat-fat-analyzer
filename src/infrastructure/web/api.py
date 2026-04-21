from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.infrastructure.web.routes import router as analyze_router

def create_app() -> FastAPI:
    """
    Padrão Factory para criar a aplicação.
    Facilita muito na hora de criar testes automatizados.
    """
    app = FastAPI(
        title="Meat Fat Analyzer API",
        description="API Profissional para segmentação e cálculo de marmoreio em carnes.",
        version="2.0.0"
    )

    # Configuração de CORS (Permite que um frontend em React/Vue converse com esta API)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"], # Em produção, colocaríamos os domínios exatos aqui
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # anexa as rotas que criadas no outro arquivo
    app.include_router(analyze_router)

    @app.get("/", tags=["Health Check"])
    def read_root():
        return {
            "status": "online",
            "architecture": "Clean Architecture / Hexagonal",
            "message": "Acesse /docs para testar a API interativamente."
        }
        
    return app

# Instância final que o Uvicorn vai rodar
app = create_app()