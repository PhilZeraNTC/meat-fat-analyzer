from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional

class AnalysisMethod(Enum):
    KMEANS_COLOR = "kmeans_color"
    SAM_SEGMENTATION = "sam_segmentation"
    DEEP_LEARNING_UNET = "deep_learning_unet"

@dataclass(frozen=True)
class MeatAnalysisResult:
    """
    Entidade que representa o resultado final de uma análise.
    O uso de frozen=True garante imutabilidade, seguindo boas práticas.
    """
    fat_percentage: float
    meat_percentage: float
    method: AnalysisMethod
    timestamp: datetime = datetime.now()
    # armazenando o base64 da imagem processada para facilitar o transporte
    processed_image_data: Optional[str] = None

    def to_dict(self):
        return {
            "fat_percentage": self.fat_percentage,
            "meat_percentage": self.meat_percentage,
            "method": self.method.value,
            "timestamp": self.timestamp.isoformat(),
            "processed_image_data": self.processed_image_data
        }

@dataclass
class MeatSample:
    """
    Representa a amostra de entrada enviada pelo usuário.
    """
    filename: str
    raw_bytes: bytes
    content_type: str