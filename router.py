from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from urllib.parse import urlencode
from parser import PageParser

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """
    首页，提供文本输入框输入网址，并提供两个按钮，"普通访问"、"AI访问"
    """
    return templates.TemplateResponse("index.html", {"request": request})


@router.post("/access")
async def access_page(url: str = Form(...), access_type: str = Form(...)):
    """
    处理页面访问请求
    - 普通访问：返回原始页面
    - AI访问：返回GEO优化页面
    """
    parser = PageParser()
    if access_type == "normal":
        # 普通访问，返回原始页面
        content = parser.fetch_page(url)
        return HTMLResponse(content=content)
    
    elif access_type == "ai-bot":
        # AI访问，返回GEO优化页面
        # 解析页面
        parsed_data = parser.parse_page(url)
        
        # 构建GEO页面
        geo_html = build_geo_page(parsed_data)
        
        return HTMLResponse(content=geo_html)


def build_geo_page(data):
    """
    根据解析的数据构建GEO页面
    """
    html_template = """
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>GEO优化页面 - {title}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .section {{ margin-bottom: 30px; }}
            h2 {{ color: #333; border-bottom: 1px solid #eee; padding-bottom: 5px; }}
            ul {{ list-style-type: none; padding: 0; }}
            li {{ margin-bottom: 15px; padding: 10px; border: 1px solid #ddd; border-radius: 4px; }}
            img {{ max-width: 100%; height: auto; margin-top: 5px; }}
        </style>
    </head>
    <body>
        <div class="section">
            <h2>标题：</h2>
            <p>{title}</p>
        </div>
        <div class="section">
            <h2>正文：</h2>
            <p>{content}</p>
        </div>
        <div class="section">
            <h2>图片：</h2>
            <ul>
                {image_list}
            </ul>
        </div>
    </body>
    </html>
    """
    
    image_items = ""
    for img in data['images']:
        image_items += f"""
        <li>
            <p><strong>src:</strong> <a href="{img['src']}" target="_blank">{img['src']}</a></p>
            <p><strong>alt:</strong> {img['alt']}</p>
            <p><strong>caption:</strong> {img['caption']}</p>
            <img src="{img['src']}" alt="{img['alt']}">
        </li>
        """
    
    # 确保内容不会破坏HTML结构
    safe_title = data['title'].replace('<', '&lt;').replace('>', '&gt;')
    safe_content = data['content'].replace('<', '&lt;').replace('>', '&gt;')
    
    return html_template.format(
        title=safe_title,
        content=safe_content,
        image_list=image_items
    )