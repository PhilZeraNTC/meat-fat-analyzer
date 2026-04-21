import cv2
import numpy as np
from sklearn.cluster import KMeans
import base64
from abc import ABC, abstractmethod

from src.core.entities import MeatSample, MeatAnalysisResult, AnalysisMethod

class MeatAnalyzerStrategy(ABC):
    """
    Interface (Contrato) para os analisadores.
    Qualquer nova técnica (SAM, U-Net, etc.) terá que herdar desta classe
    e implementar obrigatoriamente o método 'analyze'.
    """
    @abstractmethod
    def analyze(self, sample: MeatSample) -> MeatAnalysisResult:
        pass


class KMeansAnalyzer(MeatAnalyzerStrategy):
    """
    Implementação concreta do analisador usando K-Means e cores.
    """
    def __init__(self, k_clusters: int = 3, random_state: int = 42):
        self.k_clusters = k_clusters
        self.random_state = random_state

    def analyze(self, sample: MeatSample) -> MeatAnalysisResult:
        # Abre a imagem a partir dos bytes
        nparr = np.frombuffer(sample.raw_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise ValueError(f"Não foi possível decodificar a imagem: {sample.filename}")

        # Converte para RGB e achata a imagem
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        pixels = img_rgb.reshape((-1, 3))
        
        # Matemática do K-Means
        kmeans = KMeans(n_clusters=self.k_clusters, random_state=self.random_state, n_init=10)
        labels = kmeans.fit_predict(pixels)
        centroids = kmeans.cluster_centers_
        
        # Ordenação por luminosidade para achar as classes
        luminance = centroids.sum(axis=1)
        sorted_indices = np.argsort(luminance)
        
        meat_cluster = sorted_indices[0]
        fat_cluster = sorted_indices[1]
        background_cluster = sorted_indices[2]
        
        # Contagem e cálculo da regra de negócio
        meat_pixels = np.sum(labels == meat_cluster)
        fat_pixels = np.sum(labels == fat_cluster)
        total_meat_area = meat_pixels + fat_pixels
        
        if total_meat_area == 0:
            raise ValueError("Não foi detectada área de carne válida na imagem.")
            
        fat_percentage = (fat_pixels / total_meat_area) * 100
        meat_percentage = (meat_pixels / total_meat_area) * 100
        
        # Gera a imagem visual (A máscara)
        segmented_img = np.zeros_like(pixels)
        segmented_img[labels == meat_cluster] = [200, 0, 0]    # Vermelho para carne
        segmented_img[labels == fat_cluster] = [0, 255, 0]     # Verde para gordura
        segmented_img[labels == background_cluster] = [0, 0, 0] # Preto para o fundo
        
        segmented_img = segmented_img.reshape(img_rgb.shape)
        segmented_bgr = cv2.cvtColor(segmented_img, cv2.COLOR_RGB2BGR)
        _, buffer = cv2.imencode('.jpg', segmented_bgr)
        img_base64 = base64.b64encode(buffer).decode('utf-8')
        
        return MeatAnalysisResult(
            fat_percentage=round(fat_percentage, 2),
            meat_percentage=round(meat_percentage, 2),
            method=AnalysisMethod.KMEANS_COLOR,
            processed_image_data=img_base64
        )