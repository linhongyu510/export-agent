"""
图片处理模块：上传封面图和内容图片到微信公众平台
"""
import re
import os
import requests
from pathlib import Path
from typing import Dict, Tuple, Optional, List
import logging

from config import Config

logger = logging.getLogger(__name__)


def upload_cover_image(access_token: str, image_path: str, article_dir: Path) -> Optional[str]:
    """
    上传封面图到微信素材库（永久素材）
    
    Args:
        access_token: 微信access_token
        image_path: 图片路径（相对或绝对路径）
        article_dir: 文章所在目录，用于解析相对路径
    
    Returns:
        Optional[str]: media_id，失败时返回None
    
    Raises:
        FileNotFoundError: 图片文件不存在时
        Exception: API请求失败时
    """
    # 解析图片路径
    if os.path.isabs(image_path):
        full_path = Path(image_path)
    else:
        full_path = article_dir / image_path
    
    if not full_path.exists():
        raise FileNotFoundError(f"封面图片不存在: {full_path}")
    
    url = Config.get_add_material_url(access_token)
    
    try:
        logger.info(f"正在上传封面图: {full_path.name}")
        with open(full_path, 'rb') as f:
            files = {
                'media': (full_path.name, f, 'image/jpeg')
            }
            data = {
                'type': 'image'
            }
            response = requests.post(url, files=files, data=data, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            
            if "media_id" in result:
                media_id = result["media_id"]
                logger.info(f"封面图上传成功，media_id: {media_id}")
                return media_id
            else:
                error_code = result.get("errcode", "unknown")
                error_msg = result.get("errmsg", "unknown error")
                raise Exception(f"上传封面图失败: {error_code} - {error_msg}")
                
    except requests.RequestException as e:
        logger.error(f"上传封面图网络请求失败: {e}")
        raise
    except IOError as e:
        logger.error(f"读取封面图片文件失败: {e}")
        raise
    except Exception as e:
        logger.error(f"上传封面图时发生错误: {e}")
        raise


def upload_content_image(access_token: str, image_path: str, article_dir: Path) -> Optional[str]:
    """
    上传内容图片到微信服务器（临时图片，返回URL）
    
    Args:
        access_token: 微信access_token
        image_path: 图片路径（相对或绝对路径）
        article_dir: 文章所在目录，用于解析相对路径
    
    Returns:
        Optional[str]: 图片URL，失败时返回None
    
    Raises:
        FileNotFoundError: 图片文件不存在时
        Exception: API请求失败时
    """
    # 解析图片路径
    if os.path.isabs(image_path):
        full_path = Path(image_path)
    else:
        full_path = article_dir / image_path
    
    if not full_path.exists():
        raise FileNotFoundError(f"内容图片不存在: {full_path}")
    
    url = Config.get_uploadimg_url(access_token)
    
    try:
        logger.info(f"正在上传内容图片: {full_path.name}")
        with open(full_path, 'rb') as f:
            files = {
                'media': (full_path.name, f, 'image/jpeg')
            }
            response = requests.post(url, files=files, timeout=30)
            response.raise_for_status()
            
            result = response.json()
            
            if "url" in result:
                image_url = result["url"]
                logger.info(f"内容图片上传成功: {image_url}")
                return image_url
            else:
                error_code = result.get("errcode", "unknown")
                error_msg = result.get("errmsg", "unknown error")
                raise Exception(f"上传内容图片失败: {error_code} - {error_msg}")
                
    except requests.RequestException as e:
        logger.error(f"上传内容图片网络请求失败: {e}")
        raise
    except IOError as e:
        logger.error(f"读取内容图片文件失败: {e}")
        raise
    except Exception as e:
        logger.error(f"上传内容图片时发生错误: {e}")
        raise


def extract_image_paths(markdown_content: str) -> List[str]:
    """
    从Markdown内容中提取所有图片路径
    
    Args:
        markdown_content: Markdown文本内容
    
    Returns:
        List[str]: 图片路径列表
    """
    # 匹配Markdown图片语法: ![alt](path)
    pattern = r'!\[([^\]]*)\]\(([^)]+)\)'
    matches = re.findall(pattern, markdown_content)
    
    # 返回所有图片路径（去掉alt文本，只保留路径）
    image_paths = [match[1] for match in matches]
    
    return image_paths


def replace_image_urls(markdown_content: str, image_replacements: Dict[str, str]) -> str:
    """
    替换Markdown中的图片路径为微信URL
    
    Args:
        markdown_content: 原始Markdown内容
        image_replacements: 图片路径到URL的映射字典
    
    Returns:
        str: 替换后的Markdown内容
    """
    def replace_match(match):
        alt_text = match.group(1)
        image_path = match.group(2)
        
        # 如果该路径在替换字典中，则替换为URL
        if image_path in image_replacements:
            new_url = image_replacements[image_path]
            return f'![{alt_text}]({new_url})'
        else:
            # 如果没有找到替换，保持原样
            return match.group(0)
    
    pattern = r'!\[([^\]]*)\]\(([^)]+)\)'
    result = re.sub(pattern, replace_match, markdown_content)
    
    return result


def process_images(
    access_token: str, 
    markdown_content: str, 
    cover_image_path: Optional[str], 
    article_dir: Path
) -> Tuple[Optional[str], str]:
    """
    处理所有图片：上传封面图和内容图片，并替换Markdown中的路径
    
    Args:
        access_token: 微信access_token
        markdown_content: Markdown内容
        cover_image_path: 封面图路径
        article_dir: 文章所在目录
    
    Returns:
        Tuple[Optional[str], str]: (封面图media_id, 处理后的Markdown内容)
    """
    # 1. 上传封面图
    cover_media_id = None
    if cover_image_path:
        cover_media_id = upload_cover_image(access_token, cover_image_path, article_dir)
    
    # 2. 提取并上传所有内容图片
    image_paths = extract_image_paths(markdown_content)
    image_replacements: Dict[str, str] = {}
    
    logger.info(f"发现 {len(image_paths)} 张内容图片")
    for image_path in image_paths:
        try:
            image_url = upload_content_image(access_token, image_path, article_dir)
            if image_url:
                image_replacements[image_path] = image_url
        except Exception as e:
            logger.error(f"处理图片 {image_path} 时出错: {e}")
            # 继续处理其他图片，不中断流程
    
    # 3. 替换Markdown中的图片路径
    processed_content = replace_image_urls(markdown_content, image_replacements)
    
    return cover_media_id, processed_content

