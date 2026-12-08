"""Salvamento dos gráficos em PNG e em SVG temporário para a interface."""

from pathlib import Path
import tempfile


PASTA_SVG = Path(tempfile.gettempdir()) / "psb_t2_graficos_svg"


def salvar_grafico(figura, arquivo_png, dpi=220):
    """Salva um gráfico no repositório em PNG e cria uma cópia SVG temporária.

    Args:
        figura: Figura Matplotlib que será gravada.
        arquivo_png: Caminho de destino do PNG dentro da pasta do item.
        dpi: Resolução aplicada ao PNG.

    Returns:
        Caminho do PNG salvo.
    """
    arquivo_png = Path(arquivo_png)
    arquivo_png.parent.mkdir(parents=True, exist_ok=True)
    figura.savefig(arquivo_png, format="png", dpi=dpi)
    destino_svg = PASTA_SVG / f"{arquivo_png.parent.name}__{arquivo_png.stem}.svg"
    destino_svg.parent.mkdir(parents=True, exist_ok=True)
    figura.savefig(destino_svg, format="svg")
    return arquivo_png


def caminho_svg(caminho_relativo_png):
    """Obtém o caminho SVG temporário correspondente a um PNG de resultado.

    Args:
        caminho_relativo_png: Caminho relativo do gráfico PNG no projeto.

    Returns:
        Caminho do SVG temporário associado.
    """
    caminho_png = Path(caminho_relativo_png)
    return PASTA_SVG / f"{caminho_png.parent.name}__{caminho_png.stem}.svg"
