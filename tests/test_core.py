"""
Tests for DevDocs CLI
"""
import pytest
import tempfile
import shutil
from pathlib import Path
from devdocs import DocSource, DocStore, DOC_SOURCES


class TestDocSource:
    def test_creation(self):
        doc = DocSource("python", "Python", "https://docs.python.org/")
        assert doc.id == "python"
        assert doc.name == "Python"
    
    def test_to_dict(self):
        doc = DocSource("python", "Python", "https://docs.python.org/")
        d = doc.to_dict()
        assert d["id"] == "python"
        assert d["name"] == "Python"


class TestDocStore:
    @pytest.fixture
    def temp_store(self):
        tmpdir = tempfile.mkdtemp()
        store = DocStore(Path(tmpdir))
        yield store
        shutil.rmtree(tmpdir)
    
    def test_init(self, temp_store):
        assert temp_store.index_file.exists()
    
    def test_add_doc(self, temp_store):
        doc = DocSource("python", "Python", "https://docs.python.org/")
        result = temp_store.add(doc)
        assert result.id == "python"
    
    def test_list_docs(self, temp_store):
        temp_store.add(DocSource("python", "Python", "https://docs.python.org/"))
        temp_store.add(DocSource("go", "Go", "https://go.dev/"))
        
        docs = temp_store.list()
        assert len(docs) == 2
    
    def test_remove_doc(self, temp_store):
        temp_store.add(DocSource("python", "Python", "https://docs.python.org/"))
        assert temp_store.remove("python")
        assert temp_store.get("python") is None


class TestDocSources:
    def test_builtin_sources(self):
        assert "python" in DOC_SOURCES
        assert "javascript" in DOC_SOURCES
        assert DOC_SOURCES["python"]["name"] == "Python"
