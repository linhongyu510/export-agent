"""
发布模块：将文章内容发布到微信公众平台草稿箱
"""
import requests
import json
from typing import Dict, Any, Optional
import logging

from config import Config

logger = logging.getLogger(__name__)


def publish_draft(
    access_token: str,
    title: str,
    author: str,
    digest: str,
    content: str,
    thumb_media_id: Optional[str] = None
) -> Dict[str, Any]:
    """
    发布文章到微信公众平台草稿箱
    
    Args:
        access_token: 微信access_token
        title: 文章标题
        author: 作者名称
        digest: 文章摘要
        content: HTML内容
        thumb_media_id: 封面图media_id（可选）
    
    Returns:
        Dict[str, Any]: API响应结果
    
    Raises:
        Exception: API请求失败时
    """
    url = Config.get_draft_add_url(access_token)
    
    # 构建请求payload
    payload: Dict[str, Any] = {
        "articles": [
            {
                "title": title,
                "author": author,
                "digest": digest,
                "content": content,
                "content_source_url": ""  # 原文链接（可选）
            }
        ]
    }
    
    # 如果提供了封面图，添加到payload
    if thumb_media_id:
        payload["articles"][0]["thumb_media_id"] = thumb_media_id
    
    try:
        logger.info("正在发布文章到微信草稿箱...")
        logger.debug(f"请求URL: {url}")
        logger.debug(f"标题: {title}, 作者: {author}")
        
        # Use UTF-8 JSON payload without ASCII escaping to avoid \\uXXXX in WeChat drafts.
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        response = requests.post(
            url,
            data=body,
            headers={"Content-Type": "application/json; charset=utf-8"},
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        
        # 检查API响应
        if "errcode" in result and result["errcode"] != 0:
            error_code = result.get("errcode", "unknown")
            error_msg = result.get("errmsg", "unknown error")
            raise Exception(f"发布失败: {error_code} - {error_msg}")
        
        # 成功响应
        if "media_id" in result:
            logger.info("文章发布成功！")
            logger.info(f"草稿media_id: {result['media_id']}")
            return {
                "success": True,
                "media_id": result["media_id"],
                "message": "发布成功"
            }
        else:
            # 某些情况下可能没有返回media_id，但仍可能成功
            logger.warning("发布响应中未包含media_id，但可能已成功")
            return {
                "success": True,
                "message": "发布可能成功（未返回media_id）"
            }
            
    except requests.RequestException as e:
        logger.error(f"发布文章网络请求失败: {e}")
        raise Exception(f"网络请求失败: {e}")
    except Exception as e:
        logger.error(f"发布文章时发生错误: {e}")
        raise

