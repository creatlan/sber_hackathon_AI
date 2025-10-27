from torch import nn, cat
from backend.model.productEmbedding.ml.learn.ProductEncoder import ProductEncoder

class SimilarityPredictor(nn.Module):
    def __init__(self):
        super().__init__()
        self.a_encoder = ProductEncoder()
        self.b_encoder = ProductEncoder()
        inner = 150
        self.predictor = nn.Sequential(
            nn.Linear(ProductEncoder.output_dim * 2, inner),
            nn.ReLU(),
            nn.BatchNorm1d(inner),
            nn.Linear(inner, 1),
            nn.Sigmoid()
        )

    def forward(self, to_find, system_electric):
        ua = self.a_encoder(*to_find)
        ub = self.b_encoder(*system_electric)
        combined = cat([ua, ub], dim=1)
        return self.predictor(combined)

