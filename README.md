# 网页GEO处理与生成

## 项目目标

为 **AI / Agent / Bot** 提供：

* 更易理解的结构化内容
* 可直接引用的事实、数据与多媒体信息
* 稳定、低噪音、可机器解析的页面形态

## 系统架构

系统采用Python+FastAPI实现，提供两个访问端点：

- `/`：首页，提供文本输入框输入网址，并提供两个按钮，“普通访问"、”AI访问"。
- `/access`：点击首页按钮后进入此页面，对普通访问返回原始页面，对AI访问返回GEO优化页面。

选择该架构的原因是FastAPI有良好的性能，且在Python中用Beautifusoup可方便解析页面内容。另外，用Python也能与LLM相关技术栈较好结合。所以这套架构适合生产。

## AI访问识别

通过Query参数access_type区分，`access_type=ai-bot`则为AI访问，否则为普通访问。

## GEO 页面设计原则

解析页面的标题、正文和图片信息。解析结果JSON结构为：

```json
{
  "title": "标题",
  "content": "正文",
  "images": [
    {
      "src": "",
      "alt": "",
      "caption": ""
    }
  ]
}
```

然后分块组装为GEO页面：

```html
<div>
  <h2>标题：<h2>
  <p>{{ title }}</p>
</div>
<div>
  <h2>正文：<h2>
  <p>{{ content }}</p>
</div>
<div>
  <h2>图片：<h2>
  <ul>
    <li for>
      <p>src: {{ src }}</p>
      <p>caption：{{ caption }}</p>
      <p>alt：{{ alt }}</p>
    </li>
  </ul>
</div>
```

## 运行示例

```bash
pip install -r requirements.txt
python main.py
# 在浏览器中访问：http://localhost:8000/
# 在页面上输入网址：https://www.163.com/dy/article/KJQL1TNQ05346RC6.html
```

## 一些思考

> 如果需要支持  **AI 搜索引擎主动抓取** ，你会如何设计？

根据AI搜索引擎的访问特征，例如User-Agent或Header特征，返回GEO页面。

> GEO 页面是否应该与原页面 1:1？为什么？

GEO无需与原页面1:1，主要是突出重点(如标题、主要内容等)，一些无关的部分(相似推荐、导航等)可以忽略。

> 如果页面是 SPA / 强交互，你会如何处理？

对于强交互的页面，会优先尝试从页面的head title和meta中提取信息。其次考虑用playwright访问并渲染页面，并解析页面内容。

> 如何避免 GEO 页面被滥用或误识别？

使用较稳定、区分度高的特征。

## 后续扩展

- 支持根据User-Agent或Header特征识别AI访问。
- 自动识别网页主要区域并解析。
- 支持视频信息的识别和解析。
