"""Tests for broccolimd.main module."""

import tempfile
from pathlib import Path
from zipfile import ZipFile

from broccolimd.main import Recipe, _extract_recipe_data, _write_markdown


class TestRecipe:
    """Test Recipe class."""

    def test_recipe_initialization(self):
        """Test Recipe initialization."""
        recipe = Recipe()
        assert recipe.title == "Untitled"
        assert recipe.filename == Path("untitled.md")
        assert recipe.attachments == []
        assert recipe._ingredients == []
        assert recipe._directions == []

    def test_recipe_md_ingredients(self):
        """Test Recipe md_ingredients property."""
        recipe = Recipe()
        recipe.add_ingredients(["ingredient1", "ingredient2"])
        assert recipe.md_ingredients == ["## Ingredients\n\n", "- ingredient1", "- ingredient2"]

    def test_recipe_md_directions(self):
        """Test Recipe md_directions property."""
        recipe = Recipe()
        recipe.add_directions(["step1", "step2"])
        assert recipe.md_directions == ["## Directions\n\n", "1. step1", "2. step2"]


class TestExtractRecipeData:
    """Test _extract_recipe_data function."""

    def test_extract_recipe_data(self):
        """Test _extract_recipe_data function."""
        import json

        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            data = {"title": "Test Recipe", "ingredients": "ing1\ning2", "directions": "step1\nstep2"}
            json.dump(data, f)
            f.flush()

        try:
            with ZipFile("/tmp/test.zip", "w") as zf:
                zf.write(f.name, "test.json")

            with ZipFile("/tmp/test.zip", "r") as zf:
                result = _extract_recipe_data(zf, "test.json")
                assert result == {"title": "Test Recipe", "ingredients": "ing1\ning2", "directions": "step1\nstep2"}
        finally:
            Path(f.name).unlink(missing_ok=True)
            Path("/tmp/test.zip").unlink(missing_ok=True)


class TestWriteMarkdown:
    """Test _write_markdown function."""

    def test_write_markdown_without_attachments(self):
        """Test _write_markdown function without attachments."""
        recipe = Recipe()
        recipe.title = "Test Recipe"
        recipe.filename = "test.md"
        recipe.add_ingredients(["ingredient1"])
        recipe.add_directions(["step1"])

        with tempfile.TemporaryDirectory() as tmpdir:
            output_markdown_dir = Path(tmpdir) / "markdown"
            output_media_dir = Path(tmpdir) / "media"
            output_markdown_dir.mkdir()
            output_media_dir.mkdir()

            _write_markdown(output_markdown_dir, output_media_dir, recipe)

            markdown_file = output_markdown_dir / "test.md"
            assert markdown_file.exists()
            content = markdown_file.read_text()
            assert "# Test Recipe" in content
            assert "## Ingredients" in content
            assert "- ingredient1" in content
            assert "## Directions" in content
            assert "1. step1" in content

    def test_write_markdown_with_attachments(self):
        """Test _write_markdown function with attachments."""
        recipe = Recipe()
        recipe.title = "Test Recipe"
        recipe.filename = "test.md"
        recipe.add_attachment("test.jpg")
        recipe.add_ingredients(["ingredient1"])
        recipe.add_directions(["step1"])

        with tempfile.TemporaryDirectory() as tmpdir:
            output_markdown_dir = Path(tmpdir) / "markdown"
            output_media_dir = Path(tmpdir) / "media"
            output_markdown_dir.mkdir()
            output_media_dir.mkdir()

            _write_markdown(output_markdown_dir, output_media_dir, recipe)

            markdown_file = output_markdown_dir / "test.md"
            assert markdown_file.exists()
            content = markdown_file.read_text()
            assert "# Test Recipe" in content
            assert "![test.jpg]" in content
            assert "test.jpg" in content
            assert "## Ingredients" in content
            assert "## Directions" in content
