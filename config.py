"""
配置模块：加载环境变量和API配置
"""
import os
from pathlib import Path
from dotenv import load_dotenv
from typing import Optional

# 加载 .env 文件
load_dotenv()


class Config:
    """微信公众平台配置类"""
    
    # 从环境变量加载配置
    APP_ID: str = os.getenv("APP_ID", "")
    APP_SECRET: str = os.getenv("APP_SECRET", "")
    ACCOUNT_NAME: str = os.getenv("ACCOUNT_NAME", "")
    PUBLIC_ACCOUNT_NAME: str = os.getenv("PUBLIC_ACCOUNT_NAME", "")
    
    # API 基础URL
    API_BASE_URL: str = "https://api.weixin.qq.com/cgi-bin"
    
    # Token缓存文件路径
    TOKEN_CACHE_FILE: Path = Path(".token_cache.json")
    
    @classmethod
    def validate(cls) -> bool:
        """验证配置是否完整"""
        if not cls.APP_ID or not cls.APP_SECRET:
            return False
        return True
    
    @classmethod
    def get_access_token_url(cls) -> str:
        """获取access_token的API URL"""
        return f"{cls.API_BASE_URL}/token"
    
    @classmethod
    def get_add_material_url(cls, access_token: str) -> str:
        """获取添加素材的API URL"""
        return f"{cls.API_BASE_URL}/material/add_material?access_token={access_token}"
    
    @classmethod
    def get_uploadimg_url(cls, access_token: str) -> str:
        """获取上传图片的API URL"""
        return f"{cls.API_BASE_URL}/media/uploadimg?access_token={access_token}"
    
    @classmethod
    def get_draft_add_url(cls, access_token: str) -> str:
        """获取添加草稿的API URL"""
        return f"{cls.API_BASE_URL}/draft/add?access_token={access_token}"

