"""
DevDocs CLI - Local developer documentation manager
"""
import json
import os
import shutil
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional, Any
import hashlib


# Built-in doc sources
DOC_SOURCES = {
    "python": {
        "name": "Python",
        "url": "https://docs.python.org/3/",
        "format": "html"
    },
    "javascript": {
        "name": "JavaScript (MDN)",
        "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/",
        "format": "html"
    },
    "react": {
        "name": "React",
        "url": "https://react.dev/",
        "format": "html"
    },
    "nodejs": {
        "name": "Node.js",
        "url": "https://nodejs.org/docs/latest/api/",
        "format": "html"
    },
    "go": {
        "name": "Go",
        "url": "https://pkg.go.dev/std",
        "format": "html"
    },
    "rust": {
        "name": "Rust",
        "url": "https://doc.rust-lang.org/std/",
        "format": "html"
    },
    "docker": {
        "name": "Docker",
        "url": "https://docs.docker.com/reference/",
        "format": "html"
    },
    "git": {
        "name": "Git",
        "url": "https://git-scm.com/doc",
        "format": "html"
    }
}


class DocSource:
    """Represents a documentation source."""
    
    def __init__(self, doc_id: str, name: str, url: str, fmt: str = "html"):
        self.id = doc_id
        self.name = name
        self.url = url
        self.format = fmt
        self.downloaded_at: Optional[str] = None
        self.size: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "name": self.name,
            "url": self.url,
            "format": self.format,
            "downloaded_at": self.downloaded_at,
            "size": self.size
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> "DocSource":
        d = cls(data["id"], data["name"], data["url"], data.get("format", "html"))
        d.downloaded_at = data.get("downloaded_at")
        d.size = data.get("size", 0)
        return d


class DocStore:
    """Local storage for documentation."""
    
    def __init__(self, store_path: Optional[Path] = None):
        if store_path is None:
            store_path = Path.home() / ".devdocs"
        self.store_path = Path(store_path)
        self.docs_dir = self.store_path / "docs"
        self.index_file = self.store_path / "index.json"
        self._ensure_init()
    
    def _ensure_init(self):
        """Initialize store if not exists."""
        self.store_path.mkdir(parents=True, exist_ok=True)
        self.docs_dir.mkdir(parents=True, exist_ok=True)
        
        if not self.index_file.exists():
            self._save_index({})
    
    def _load_index(self) -> Dict[str, Any]:
        """Load index file."""
        try:
            with open(self.index_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}
    
    def _save_index(self, data: Dict):
        """Save index file."""
        with open(self.index_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def add(self, doc: DocSource) -> DocSource:
        """Add a documentation source."""
        index = self._load_index()
        index[doc.id] = doc.to_dict()
        self._save_index(index)
        return doc
    
    def get(self, doc_id: str) -> Optional[DocSource]:
        """Get a documentation source."""
        index = self._load_index()
        if doc_id in index:
            return DocSource.from_dict(index[doc_id])
        return None
    
    def list(self) -> List[DocSource]:
        """List all documentation sources."""
        index = self._load_index()
        return [DocSource.from_dict(d) for d in index.values()]
    
    def remove(self, doc_id: str) -> bool:
        """Remove a documentation source."""
        index = self._load_index()
        if doc_id in index:
            # Remove docs directory
            doc_dir = self.docs_dir / doc_id
            if doc_dir.exists():
                shutil.rmtree(doc_dir)
            
            del index[doc_id]
            self._save_index(index)
            return True
        return False
    
    def get_doc_path(self, doc_id: str) -> Path:
        """Get the path to documentation files."""
        return self.docs_dir / doc_id
    
    def search(self, query: str, doc_id: Optional[str] = None) -> List[Dict]:
        """Search documentation (simple filename search)."""
        results = []
        index = self._load_index()
        
        docs_to_search = {doc_id: index[doc_id]} if doc_id and doc_id in index else index
        
        for doc_id, doc_data in docs_to_search.items():
            doc_path = self.docs_dir / doc_id
            if not doc_path.exists():
                continue
            
            # Simple search - just look at filenames
            query_lower = query.lower()
            for file_path in doc_path.rglob("*"):
                if file_path.is_file() and query_lower in file_path.name.lower():
                    rel_path = file_path.relative_to(doc_path)
                    results.append({
                        "doc_id": doc_id,
                        "doc_name": doc_data["name"],
                        "file": str(rel_path),
                        "path": str(file_path)
                    })
        
        return results
    
    def mark_downloaded(self, doc_id: str, size: int):
        """Mark a document as downloaded."""
        index = self._load_index()
        if doc_id in index:
            index[doc_id]["downloaded_at"] = datetime.now().isoformat()
            index[doc_id]["size"] = size
            self._save_index(index)


class SearchIndex:
    """Simple full-text search index."""
    
    def __init__(self, store: DocStore):
        self.store = store
        self.index_file = store.store_path / "search_index.json"
    
    def build(self, doc_id: str):
        """Build search index for a document."""
        doc_path = self.store.get_doc_path(doc_id)
        if not doc_path.exists():
            return
        
        index = {}
        for file_path in doc_path.rglob("*.md"):
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    # Index by first 1000 chars
                    index[file_path.name] = content[:1000]
            except:
                pass
        
        # Save index
        all_indexes = {}
        if self.index_file.exists():
            with open(self.index_file, 'r') as f:
                all_indexes = json.load(f)
        
        all_indexes[doc_id] = index
        
        with open(self.index_file, 'w') as f:
            json.dump(all_indexes, f)
    
    def search(self, query: str, doc_id: Optional[str] = None) -> List[Dict]:
        """Search indexed content."""
        if not self.index_file.exists():
            return []
        
        with open(self.index_file, 'r') as f:
            all_indexes = json.load(f)
        
        results = []
        docs_to_search = {doc_id: all_indexes.get(doc_id, {})} if doc_id else all_indexes
        
        for d_id, index in docs_to_search.items():
            for filename, content in index.items():
                if query.lower() in content.lower():
                    results.append({
                        "doc_id": d_id,
                        "file": filename,
                        "snippet": content[:200]
                    })
        
        return results
