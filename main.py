"""
主入口文件：微信公众号Markdown文章发布工具
"""
import argparse
import sys
import logging
from pathlib import Path
from typing import Optional

from config import Config
from auth import get_access_token
from utils import read_markdown_file
from image_handler import process_images
from converter import markdown_to_html
from publisher import publish_draft

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)


def validate_front_matter(front_matter: dict) -> tuple[str, str, str]:
    """
    验证Front Matter必需字段
    
    Args:
        front_matter: Front Matter字典
    
    Returns:
        tuple[str, str, str]: (title, author, digest)
    
    Raises:
        ValueError: 必需字段缺失时
    """
    title = front_matter.get("title", "")
    author = front_matter.get("author", "")
    digest = front_matter.get("digest", "")
    
    if not title:
        raise ValueError("Front Matter中缺少必需字段: title")
    if not author:
        raise ValueError("Front Matter中缺少必需字段: author")
    if not digest:
        raise ValueError("Front Matter中缺少必需字段: digest")
    
    return title, author, digest


def main():
    """主函数：协调整个发布流程"""
    parser = argparse.ArgumentParser(
        description="将Markdown文件发布到微信公众号草稿箱",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "markdown_file",
        type=str,
        help="Markdown文件路径（必须包含YAML Front Matter）"
    )
    parser.add_argument(
        "-v", "--verbose",
        action="store_true",
        help="显示详细日志"
    )
    
    args = parser.parse_args()
    
    # 设置日志级别
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        # 1. 验证配置
        logger.info("验证配置...")
        if not Config.validate():
            logger.error("配置验证失败：请检查.env文件中的APP_ID和APP_SECRET")
            sys.exit(1)
        logger.info("配置验证通过")
        
        # 2. 读取Markdown文件
        markdown_path = Path(args.markdown_file)
        logger.info(f"读取Markdown文件: {markdown_path}")
        
        try:
            front_matter, markdown_content = read_markdown_file(markdown_path)
            logger.info("Markdown文件读取成功")
        except FileNotFoundError as e:
            logger.error(f"文件不存在: {e}")
            sys.exit(1)
        except Exception as e:
            logger.error(f"读取文件失败: {e}")
            sys.exit(1)
        
        # 3. 验证Front Matter
        logger.info("验证Front Matter...")
        try:
            title, author, digest = validate_front_matter(front_matter)
        except ValueError as e:
            logger.error(f"Front Matter验证失败: {e}")
            sys.exit(1)
        
        cover_image_path = front_matter.get("cover_image")
        logger.info(f"标题: {title}, 作者: {author}")
        if cover_image_path:
            logger.info(f"封面图: {cover_image_path}")
        
        # 4. 获取access_token
        logger.info("获取access_token...")
        try:
            access_token = get_access_token()
            logger.info("access_token获取成功")
        except Exception as e:
            logger.error(f"获取access_token失败: {e}")
            sys.exit(1)
        
        # 5. 处理图片
        logger.info("开始处理图片...")
        article_dir = markdown_path.parent
        try:
            cover_media_id, processed_markdown = process_images(
                access_token,
                markdown_content,
                cover_image_path,
                article_dir
            )
            logger.info("图片处理完成")
            if cover_media_id:
                logger.info(f"封面图media_id: {cover_media_id}")
        except Exception as e:
            logger.error(f"处理图片失败: {e}")
            sys.exit(1)
        
        # 6. 转换为HTML
        logger.info("开始转换Markdown为HTML...")
        try:
            html_content = markdown_to_html(processed_markdown)
            logger.info("HTML转换完成")
        except Exception as e:
            logger.error(f"转换HTML失败: {e}")
            sys.exit(1)
        
        # 7. 发布到草稿箱
        logger.info("开始发布到微信草稿箱...")
        try:
            result = publish_draft(
                access_token,
                title,
                author,
                digest,
                html_content,
                cover_media_id
            )
            
            if result.get("success"):
                logger.info("=" * 50)
                logger.info("发布成功！")
                logger.info(f"草稿media_id: {result.get('media_id', 'N/A')}")
                logger.info("=" * 50)
                sys.exit(0)
            else:
                logger.error("发布失败")
                sys.exit(1)
                
        except Exception as e:
            logger.error(f"发布失败: {e}")
            sys.exit(1)
    
    except KeyboardInterrupt:
        logger.info("\n操作被用户中断")
        sys.exit(1)
    except Exception as e:
        logger.error(f"发生未预期的错误: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()

