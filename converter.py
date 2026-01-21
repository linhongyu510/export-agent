"""
Markdown到HTML转换模块
将Markdown转换为HTML并注入内联样式以适配微信公众号
"""
import re
import markdown
from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)


def inject_inline_styles(html_content: str) -> str:
    """
    为HTML内容注入内联样式（微信公众号不支持外部CSS）
    
    Args:
        html_content: 原始HTML内容
    
    Returns:
        str: 注入样式后的HTML内容
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # 1. 处理标题样式
    for h1 in soup.find_all('h1'):
        h1['style'] = 'font-size: 24px; font-weight: bold; color: #2c3e50; margin: 20px 0 15px 0; line-height: 1.6;'
    
    for h2 in soup.find_all('h2'):
        h2['style'] = 'font-size: 20px; font-weight: bold; color: #34495e; margin: 18px 0 12px 0; line-height: 1.6;'
    
    for h3 in soup.find_all('h3'):
        h3['style'] = 'font-size: 18px; font-weight: bold; color: #34495e; margin: 16px 0 10px 0; line-height: 1.6;'
    
    # 2. 处理段落样式
    for p in soup.find_all('p'):
        p['style'] = 'font-size: 16px; color: #333333; line-height: 1.75; margin: 12px 0; text-align: justify;'
    
    # 3. 处理列表样式
    for ul in soup.find_all('ul'):
        ul['style'] = 'margin: 12px 0; padding-left: 30px;'
    
    for ol in soup.find_all('ol'):
        ol['style'] = 'margin: 12px 0; padding-left: 30px;'
    
    for li in soup.find_all('li'):
        li['style'] = 'font-size: 16px; color: #333333; line-height: 1.75; margin: 6px 0;'
    
    # 4. 处理代码样式
    for code in soup.find_all('code'):
        if code.parent.name != 'pre':  # 行内代码
            code['style'] = 'background-color: #f5f5f5; color: #e83e8c; padding: 2px 6px; border-radius: 3px; font-family: "Consolas", "Monaco", "Courier New", monospace; font-size: 14px;'
    
    for pre in soup.find_all('pre'):
        pre['style'] = 'background-color: #f5f5f5; border: 1px solid #ddd; border-radius: 5px; padding: 15px; margin: 15px 0; overflow-x: auto;'
        # 为pre内的code设置样式
        for code_in_pre in pre.find_all('code'):
            code_in_pre['style'] = 'color: #333333; font-family: "Consolas", "Monaco", "Courier New", monospace; font-size: 14px; line-height: 1.5;'
    
    # 5. 处理引用样式
    for blockquote in soup.find_all('blockquote'):
        blockquote['style'] = 'border-left: 4px solid #3498db; margin: 15px 0; padding: 10px 15px; background-color: #f8f9fa; color: #555555; font-style: italic;'
    
    # 6. 处理图片样式
    for img in soup.find_all('img'):
        # 保持现有的src属性，添加样式
        existing_style = img.get('style', '')
        img['style'] = f'max-width: 100%; height: auto; display: block; margin: 15px auto; border-radius: 5px; {existing_style}'
    
    # 7. 处理链接样式
    for a in soup.find_all('a'):
        a['style'] = 'color: #3498db; text-decoration: none; border-bottom: 1px solid #3498db;'
    
    # 8. 处理加粗和斜体
    for strong in soup.find_all('strong'):
        strong['style'] = 'font-weight: bold; color: #2c3e50;'
    
    for em in soup.find_all('em'):
        em['style'] = 'font-style: italic; color: #555555;'
    
    # 9. 处理表格样式
    for table in soup.find_all('table'):
        table['style'] = 'width: 100%; border-collapse: collapse; margin: 15px 0;'
    
    for th in soup.find_all('th'):
        th['style'] = 'background-color: #f8f9fa; padding: 10px; border: 1px solid #ddd; text-align: left; font-weight: bold;'
    
    for td in soup.find_all('td'):
        td['style'] = 'padding: 10px; border: 1px solid #ddd;'
    
    # 10. 处理水平分割线
    for hr in soup.find_all('hr'):
        hr['style'] = 'border: none; border-top: 2px solid #e0e0e0; margin: 20px 0;'
    
    return str(soup)


def markdown_to_html(markdown_content: str) -> str:
    """
    将Markdown内容转换为HTML并注入样式
    
    Args:
        markdown_content: Markdown文本内容
    
    Returns:
        str: 注入样式后的HTML内容
    """
    try:
        logger.info("正在将Markdown转换为HTML...")
        
        # 使用markdown库转换为HTML
        # 启用扩展以支持表格、代码高亮等
        html = markdown.markdown(
            markdown_content,
            extensions=['markdown.extensions.tables', 'markdown.extensions.fenced_code']
        )
        
        # 注入内联样式
        styled_html = inject_inline_styles(html)
        
        logger.info("Markdown转换完成")
        return styled_html
        
    except Exception as e:
        logger.error(f"Markdown转换失败: {e}")
        raise

