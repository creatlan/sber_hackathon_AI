from torch import nn

from backend.model.globals import exel_columns

class ProductEncoder(nn.Module):
    # - len(["производитель", "линейка", "артикул", "наименование"])
    input_dim = exel_columns - 4
    hidden_dim = 12
    output_dim = 6

    def __init__(self):
        super().__init__()
        self.embedding = nn.Embedding(ProductEncoder.input_dim, ProductEncoder.hidden_dim, 0)
        self.encoder = nn.Sequential(
            nn.Linear(ProductEncoder.input_dim, ProductEncoder.hidden_dim),
            nn.ReLU(),
            nn.Linear(ProductEncoder.hidden_dim, ProductEncoder.output_dim),
        )

    def forward(self, json_representation):
        x = self.embedding(json_representation)
        return self.encoder(x)