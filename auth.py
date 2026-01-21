"""
认证模块：获取和管理微信公众平台的access_token
包含缓存机制以避免频繁请求
"""
import json
import time
import requests
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
import logging

from config import Config

logger = logging.getLogger(__name__)


def load_token_cache() -> Optional[Dict[str, Any]]:
    """从本地文件加载token缓存"""
    if not Config.TOKEN_CACHE_FILE.exists():
        return None
    
    try:
        with open(Config.TOKEN_CACHE_FILE, 'r', encoding='utf-8') as f:
            cache = json.load(f)
            return cache
    except (json.JSONDecodeError, IOError) as e:
        logger.warning(f"加载token缓存失败: {e}")
        return None


def save_token_cache(token: str, expires_in: int) -> None:
    """保存token到本地缓存文件"""
    cache = {
        "access_token": token,
        "expires_at": (datetime.now() + timedelta(seconds=expires_in - 300)).timestamp(),  # 提前5分钟过期
        "created_at": datetime.now().timestamp()
    }
    
    try:
        with open(Config.TOKEN_CACHE_FILE, 'w', encoding='utf-8') as f:
            json.dump(cache, f, ensure_ascii=False, indent=2)
        logger.info("Token缓存已保存")
    except IOError as e:
        logger.warning(f"保存token缓存失败: {e}")


def is_token_valid(cache: Dict[str, Any]) -> bool:
    """检查缓存中的token是否仍然有效"""
    if not cache or "expires_at" not in cache:
        return False
    
    expires_at = cache.get("expires_at", 0)
    current_time = time.time()
    
    return current_time < expires_at


def fetch_access_token() -> Optional[str]:
    """从微信API获取新的access_token"""
    if not Config.validate():
        raise ValueError("配置不完整：请检查APP_ID和APP_SECRET是否在.env文件中设置")
    
    url = Config.get_access_token_url()
    params = {
        "grant_type": "client_credential",
        "appid": Config.APP_ID,
        "secret": Config.APP_SECRET
    }
    
    try:
        logger.info("正在从微信API获取access_token...")
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if "access_token" in data:
            token = data["access_token"]
            expires_in = data.get("expires_in", 7200)
            save_token_cache(token, expires_in)
            logger.info("成功获取access_token")
            return token
        else:
            error_code = data.get("errcode", "unknown")
            error_msg = data.get("errmsg", "unknown error")
            raise Exception(f"获取access_token失败: {error_code} - {error_msg}")
            
    except requests.RequestException as e:
        logger.error(f"网络请求失败: {e}")
        raise
    except Exception as e:
        logger.error(f"获取access_token时发生错误: {e}")
        raise


def get_access_token() -> str:
    """
    获取access_token（带缓存机制）
    
    Returns:
        str: access_token字符串
    
    Raises:
        ValueError: 配置不完整时
        Exception: API请求失败时
    """
    # 先尝试从缓存加载
    cache = load_token_cache()
    
    if cache and is_token_valid(cache):
        logger.info("使用缓存的access_token")
        return cache["access_token"]
    
    # 缓存无效，重新获取
    logger.info("缓存无效或不存在，重新获取access_token")
    return fetch_access_token()

