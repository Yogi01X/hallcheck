from pathlib import Path
from xml.etree import ElementTree

from PIL import Image


FIGURES = Path(__file__).resolve().parents[1] / "docs" / "figures"


def test_readme_plot_is_high_resolution():
    with Image.open(FIGURES / "q1d_curve.png") as image:
        assert image.width >= 2400
        assert image.height >= 900


def test_readme_animation_is_legible_and_animated():
    with Image.open(FIGURES / "anim_filling.gif") as image:
        assert image.is_animated
        assert image.n_frames > 1
        assert image.width >= 550
        assert image.height >= 350


def test_workflow_animation_is_legible_and_animated():
    with Image.open(FIGURES / "workflow_flow.gif") as image:
        assert image.is_animated
        assert image.n_frames == 5
        assert image.width >= 1500
        assert image.height >= 500


def test_workflow_keeps_editable_svg_text():
    root = ElementTree.parse(FIGURES / "workflow_flow.svg").getroot()
    namespace = {"svg": "http://www.w3.org/2000/svg"}
    assert root.findall(".//svg:text", namespace)


def test_schematic_keeps_editable_svg_text():
    root = ElementTree.parse(FIGURES / "fig_band_schematic.svg").getroot()
    namespace = {"svg": "http://www.w3.org/2000/svg"}
    assert root.findall(".//svg:text", namespace)
