from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from src.core.entities import MeatSample
from src.core.analyzer import MeatAnalyzerStrategy, KMeansAnalyzer

# cria um "Roteador" para organizar as URLs separadas do app principal
router = APIRouter(prefix="/analyze", tags=["Análise de Carne"])

def get_analyzer() -> MeatAnalyzerStrategy:
    """
    Injeção de Dependência:
    A rota não precisa saber COMO instanciar o analisador. 
    Se amanhã mudarmos para o SAM (Deep Learning), mudamos apenas AQUI:
    return SamDeepLearningAnalyzer()
    E o resto da API continua funcionando intacta!
    """
    return KMeansAnalyzer(k_clusters=3)

@router.post("/")
async def analyze_meat_image(
    file: UploadFile = File(...), 
    analyzer: MeatAnalyzerStrategy = Depends(get_analyzer)
):
    """
    Recebe a imagem, converte para a Entidade e passa para o Analisador.
    """
    # Validação da Camada Web (Garante que é uma imagem antes de incomodar o Core)
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="O arquivo enviado não é uma imagem válida.")

    try:
        # Lendo os bytes da requisição web
        image_bytes = await file.read()
        
        # Empacotando na nossa Entidade Pura
        sample = MeatSample(
            filename=file.filename,
            raw_bytes=image_bytes,
            content_type=file.content_type
        )

        result = analyzer.analyze(sample)
        
        # Traduzindo a Entidade de volta para JSON para a resposta HTTP
        return {
            "status": "success",
            "message": "Análise concluída com sucesso.",
            "data": result.to_dict()
        }
        
    except ValueError as ve:
        # Erros de regra de negócio (Ex: imagem corrompida, não achou carne) viram HTTP 400
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        # Erros inesperados de servidor viram HTTP 500
        raise HTTPException(status_code=500, detail=f"Erro interno do servidor: {str(e)}")