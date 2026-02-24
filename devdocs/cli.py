#!/usr/bin/env python3
"""
DevDocs CLI - Command Line Interface
"""
import click
import sys
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint

from devdocs import DocStore, DocSource, DOC_SOURCES, SearchIndex

console = Console()


def get_store() -> DocStore:
    """Get or create document store."""
    return DocStore()


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """🗂️ DevDocs CLI - 本地文档管理工具"""
    pass


@cli.command()
def init():
    """初始化 DevDocs"""
    store = get_store()
    console.print(f"[green]✅ DevDocs 已初始化[/green]")
    console.print(f"存储位置: {store.store_path}")
    console.print(f"\n[dim]使用 'ddocs add <name>' 添加文档[/dim]")


@cli.command()
@click.argument("name")
def add(name: str):
    """添加文档源"""
    store = get_store()
    
    # Check if built-in
    if name in DOC_SOURCES:
        source_info = DOC_SOURCES[name]
        doc = DocSource(name, source_info["name"], source_info["url"], source_info["format"])
        store.add(doc)
        console.print(f"[green]✅ 已添加 {source_info['name']}[/green]")
        console.print(f"[dim]使用 'ddocs download {name}' 下载文档[/dim]")
    elif name in ["--list", "-l"]:
        # List available sources
        _list_sources()
    else:
        # Custom source
        console.print(f"[yellow]可用文档:[/yellow]")
        _list_sources()
        console.print(f"\n[red]未知文档: {name}[/red]")


def _list_sources():
    """List available doc sources."""
    table = Table(title="可用文档源", show_header=True)
    table.add_column("ID", style="cyan")
    table.add_column("名称", style="yellow")
    table.add_column("URL", style="blue")
    
    for doc_id, info in DOC_SOURCES.items():
        table.add_row(doc_id, info["name"], info["url"])
    
    console.print(table)


@cli.command()
def list():
    """列出已添加的文档"""
    store = get_store()
    docs = store.list()
    
    if not docs:
        console.print("[yellow]暂无文档，使用 'ddocs add <name>' 添加[/yellow]")
        console.print("\n[dim]可用: python, javascript, react, nodejs, go, rust, docker, git[/dim]")
        return
    
    table = Table(title="📚 已添加的文档", show_header=True)
    table.add_column("ID", style="cyan")
    table.add_column("名称", style="yellow")
    table.add_column("状态", style="green")
    table.add_column("大小", style="blue")
    
    for doc in docs:
        status = "✅ 已下载" if doc.downloaded_at else "⏳ 未下载"
        size_str = _format_size(doc.size) if doc.size else "-"
        table.add_row(doc.id, doc.name, status, size_str)
    
    console.print(table)


def _format_size(size: int) -> str:
    """Format file size."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


@cli.command()
@click.argument("name")
def download(name: str):
    """下载文档到本地"""
    store = get_store()
    doc = store.get(name)
    
    if not doc:
        console.print(f"[red]文档 '{name}' 未添加，请先 'ddocs add {name}'[/red]")
        return
    
    console.print(f"[blue]📥 正在下载 {doc.name}...[/blue]")
    console.print(f"[dim]实际下载需要网络连接，此为模拟演示[/dim]")
    
    # Simulate download
    import time
    time.sleep(0.5)
    
    # Mark as downloaded (in real impl, would actually download)
    store.mark_downloaded(name, 1024 * 1024 * 50)  # 50MB simulated
    
    console.print(f"[green]✅ {doc.name} 下载完成![/green]")


@cli.command()
@click.argument("query")
@click.option("-d", "--doc", help="只在指定文档中搜索")
@click.option("-l", "--limit", default=10, help="结果数量限制")
def search(query: str, doc: str, limit: int):
    """搜索文档内容"""
    store = get_store()
    index = SearchIndex(store)
    
    results = index.search(query, doc)
    
    if not results:
        console.print(f"[yellow]未找到 '{query}' 相关内容[/yellow]")
        console.print("[dim]提示: 请先下载文档 'ddocs download <name>'[/dim]")
        return
    
    console.print(f"[blue]🔍 找到 {len(results)} 个结果:[/blue]\n")
    
    for i, r in enumerate(results[:limit], 1):
        panel = Panel(
            r.get("snippet", "No preview")[:150] + "...",
            title=f"{i}. {r['file']}",
            subtitle=f"文档: {r['doc_id']}",
            border_style="blue"
        )
        console.print(panel)


@cli.command()
@click.argument("name")
def open(name: str):
    """打开文档（浏览器）"""
    store = get_store()
    doc = store.get(name)
    
    if not doc:
        console.print(f"[red]文档 '{name}' 未找到[/red]")
        return
    
    if not doc.downloaded_at:
        console.print(f"[yellow]文档未下载，使用 'ddocs download {name}'[/yellow]")
        return
    
    doc_path = store.get_doc_path(name)
    console.print(f"[blue]📂 文档位置: {doc_path}[/blue]")
    
    # Try to open in browser or file manager
    import subprocess
    try:
        subprocess.run(["open", str(doc_path)])
    except:
        console.print(f"[dim]请手动打开: {doc_path}[/dim]")


@cli.command()
@click.argument("name")
def remove(name: str):
    """删除文档"""
    store = get_store()
    
    if store.remove(name):
        console.print(f"[green]✅ 文档 '{name}' 已删除[/green]")
    else:
        console.print(f"[red]文档 '{name}' 不存在[/red]")


@cli.command()
def stats():
    """查看统计信息"""
    store = get_store()
    docs = store.list()
    
    total_docs = len(docs)
    downloaded = sum(1 for d in docs if d.downloaded_at)
    total_size = sum(d.size for d in docs)
    
    console.print(Panel(
        f"📚 文档总数: {total_docs}\n"
        f"✅ 已下载: {downloaded}\n"
        f"💾 占用空间: {_format_size(total_size)}",
        title="📊 统计信息"
    ))


def main():
    cli()


if __name__ == "__main__":
    main()
