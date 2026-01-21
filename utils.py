"""
工具模块：解析Markdown文件的Front Matter
"""
import re
import base64
import yaml
from pathlib import Path
from typing import Dict, Any, Tuple, Optional, List
import logging

from config import Config

logger = logging.getLogger(__name__)


def parse_front_matter(content: str) -> Tuple[Dict[str, Any], str]:
    """
    解析Markdown文件的YAML Front Matter
    
    Args:
        content: Markdown文件内容
    
    Returns:
        Tuple[Dict[str, Any], str]: (Front Matter字典, 去除Front Matter后的内容)
    
    Raises:
        ValueError: Front Matter格式错误时
    """
    # 匹配Front Matter（---之间的内容）
    pattern = r'^---\s*\n(.*?)\n---\s*\n'
    match = re.match(pattern, content, re.DOTALL)
    
    if not match:
        logger.warning("未找到Front Matter，使用默认值")
        return {}, content
    
    front_matter_str = match.group(1)
    markdown_content = content[match.end():]
    
    try:
        front_matter = yaml.safe_load(front_matter_str)
        if not isinstance(front_matter, dict):
            raise ValueError("Front Matter必须是YAML字典格式")
        return front_matter, markdown_content
    except yaml.YAMLError as e:
        logger.error(f"解析Front Matter失败: {e}")
        raise ValueError(f"Front Matter格式错误: {e}")


def extract_base64_images(markdown_content: str, article_dir: Path) -> str:
    """
    å°†Markdownä¸­çš„base64å›¾ç‰‡ä¿å­˜ä¸ºæ–‡ä»¶ï¼Œå¹¶æ›¿æ¢ä¸ºæ–‡ä»¶è·¯å¾„
    """
    img_dir = article_dir / "images"
    img_dir.mkdir(parents=True, exist_ok=True)

    pattern = re.compile(r'!\[([^\]]*)\]\((data:image/(?P<fmt>[a-zA-Z0-9+.-]+);base64,(?P<data>[^)]+))\)')
    idx = 1
    replacements: List[Tuple[str, str]] = []

    def clean_ext(fmt: str) -> str:
        fmt = fmt.lower()
        if fmt == "jpeg":
            return "jpg"
        return fmt

    for match in list(pattern.finditer(markdown_content)):
        data = match.group("data")
        if not data.strip():
            replacements.append((match.group(0), ""))
            continue
        try:
            raw = base64.b64decode(data)
        except Exception:
            continue
        ext = clean_ext(match.group("fmt"))
        while True:
            filename = f"embedded_{idx:03d}.{ext}"
            idx += 1
            out_path = img_dir / filename
            if not out_path.exists():
                break
        out_path.write_bytes(raw)
        new_md = f"![{match.group(1)}](images/{filename})"
        replacements.append((match.group(0), new_md))

    new_content = markdown_content
    for old, new in replacements:
        new_content = new_content.replace(old, new)

    return new_content


def extract_markdown_defaults(markdown_content: str) -> Dict[str, str]:
    """
    ä»ŽMarkdownå†…å®¹æå–æ ‡é¢˜ã€�æ‘˜è¦å’Œç¬¬ä¸€å¼ å›¾ç‰‡ä½œä¸ºé»˜è®¤å€?
    """
    title = ""
    digest = ""
    cover_image = ""

    for line in markdown_content.splitlines():
        if line.startswith("#"):
            title = line.lstrip("#").strip()
            break

    for line in markdown_content.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith(">"):
            digest = s.lstrip(">").strip()
            break
    if not digest:
        for line in markdown_content.splitlines():
            s = line.strip()
            if not s:
                continue
            if s.startswith("#") or s.startswith("![") or s.startswith(">"):
                continue
            digest = s
            break

    img_match = re.search(r'!\[[^\]]*\]\(([^)]+)\)', markdown_content)
    if img_match:
        cover_image = img_match.group(1).strip()

    return {"title": title, "digest": digest, "cover_image": cover_image}


def read_markdown_file(file_path: Path) -> Tuple[Dict[str, Any], str]:
    """
    读取Markdown文件并解析Front Matter
    
    Args:
        file_path: Markdown文件路径
    
    Returns:
        Tuple[Dict[str, Any], str]: (Front Matter字典, Markdown内容)
    
    Raises:
        FileNotFoundError: 文件不存在时
        IOError: 文件读取失败时
    """
    if not file_path.exists():
        raise FileNotFoundError(f"文件不存在: {file_path}")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        front_matter, markdown_content = parse_front_matter(content)
        markdown_content = extract_base64_images(markdown_content, file_path.parent)
        defaults = extract_markdown_defaults(markdown_content)

        if not front_matter.get("title") and defaults.get("title"):
            front_matter["title"] = defaults["title"]
        if not front_matter.get("digest") and defaults.get("digest"):
            front_matter["digest"] = defaults["digest"]
        if not front_matter.get("cover_image") and defaults.get("cover_image"):
            front_matter["cover_image"] = defaults["cover_image"]

        account_name = Config.PUBLIC_ACCOUNT_NAME or Config.ACCOUNT_NAME
        if account_name:
            front_matter["author"] = account_name
        else:
            front_matter.setdefault("author", "公众号")

        digest = front_matter.get("digest", "")
        if isinstance(digest, str) and len(digest) > 20:
            front_matter["digest"] = digest[:20]

        return front_matter, markdown_content
        
    except IOError as e:
        logger.error(f"读取文件失败: {e}")
        raise

