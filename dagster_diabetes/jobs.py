"""Job = um conjunto de assets que roda junto.

Aqui o job materializa os 3 assets, na ordem das dependências.
"""

from dagster import AssetSelection, define_asset_job

treinar_modelo_job = define_asset_job(
    name="treinar_modelo_job",
    selection=AssetSelection.all(),
    description="Baixa a base, treina os modelos e salva em disco.",
)