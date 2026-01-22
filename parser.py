import requests
from bs4 import BeautifulSoup


class PageParser:
    def __init__(self):
        pass

    def fetch_page(self, url) -> str:
        """
        获取页面内容
        """
        # 获取页面内容
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers)
        response.raise_for_status()
        return response.content

    def parse_page(self, url):
        """
        解析页面内容，提取标题、正文和图片信息
        """
        try:
            content = self.fetch_page(url)
            soup = BeautifulSoup(content, 'html.parser')

            # 提取标题
            title_tag = soup.find('title')
            title = title_tag.get_text().strip() if title_tag else "无标题"

            # 尝试从meta标签中获取描述
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            if meta_desc and meta_desc.get('content'):
                content = meta_desc.get('content')
            else:
                # 提取正文内容
                content = self._extract_content(soup)

            # 提取图片信息
            images = self._extract_images(soup, url)

            return {
                'title': title,
                'content': content,
                'images': images
            }

        except Exception as e:
            print(f"解析页面时出错: {str(e)}")
            return {
                'title': "解析失败",
                'content': f"错误: {str(e)}",
                'images': []
            }

    def _extract_content(self, soup):
        """
        从页面中提取正文内容
        """
        # 查找可能包含正文的标签
        content_selectors = [
            'article', '.content', '#content', '.post-content',
            '.entry-content', 'main', '.main-content', '[role="main"]',
            '.article-body', '.post-body'
        ]
        
        for selector in content_selectors:
            content_elem = soup.select_one(selector)
            if content_elem:
                # 移除脚本和样式标签
                for script in content_elem(["script", "style"]):
                    script.decompose()
                
                paragraphs = content_elem.find_all(['p', 'div', 'span'])
                content_parts = []
                
                for p in paragraphs:
                    text = p.get_text().strip()
                    if len(text) > 20:  # 忽略太短的段落
                        content_parts.append(text)
                
                if content_parts:
                    return "\n".join(content_parts[:5])  # 返回前5个段落
        
        # 如果没有找到特定的内容区域，则从body标签中提取
        body = soup.find('body')
        if body:
            # 移除脚本和样式标签
            for script in body(["script", "style"]):
                script.decompose()
            
            # 提取所有段落
            paragraphs = body.find_all('p')
            content_parts = []
            
            for p in paragraphs:
                text = p.get_text().strip()
                if len(text) > 20:
                    content_parts.append(text)
            
            if content_parts:
                return "\n".join(content_parts[:5])
        
        return "未找到正文内容"

    def _extract_images(self, soup, base_url):
        """
        从页面中提取图片信息
        """
        images = []
        img_tags = soup.find_all('img')
        
        for img in img_tags:
            src = img.get('src') or img.get('data-src')
            if src:
                # 处理相对路径
                if src.startswith('//'):
                    src = 'https:' + src
                elif src.startswith('/'):
                    from urllib.parse import urljoin
                    src = urljoin(base_url, src)
                elif not src.startswith('http'):
                    from urllib.parse import urljoin
                    src = urljoin(base_url, src)
                
                alt = img.get('alt', '')
                caption = self._find_caption(img, alt)
                
                image_data = {
                    'src': src,
                    'alt': alt,
                    'caption': caption
                }
                
                images.append(image_data)
        
        return images[:10]  # 最多返回10张图片

    def _find_caption(self, img_element, alt_text):
        """
        尝试查找图片的说明文字
        """
        # 检查图片周围的元素是否有说明
        parent = img_element.parent
        if parent.name == 'figure':
            figcaption = parent.find('figcaption')
            if figcaption:
                return figcaption.get_text().strip()
        
        # 检查是否在链接内，链接文本可能是说明
        link = img_element.find_parent('a')
        if link:
            link_text = link.get_text().strip()
            if len(link_text) > 0 and link_text != alt_text:
                return link_text
        
        # 检查相邻的p或div标签
        for sibling in img_element.next_siblings:
            if sibling.name in ['p', 'div']:
                text = sibling.get_text().strip()
                if len(text) > 0 and text != alt_text:
                    return text
        
        return alt_text