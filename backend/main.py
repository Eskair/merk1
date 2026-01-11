from urllib.parse import quote 
from selenium import webdriver
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, RedirectResponse




app = FastAPI()

def fix_merck_html(html: str):
    base = "https://www.merckmanuals.com"

    replacements = [
        ('href="/professional', f'href="{base}/professional'),
        ('href="/search', f'href="{base}/search'),
        ('href="/_next', f'href="{base}/_next'),
        ('href="/', f'href="{base}/'),

        ('src="/_next', f'src="{base}/_next'),
        ('src="/professional', f'src="{base}/professional'),
        ('src="/', f'src="{base}/'),

        ('action="/search', f'action="{base}/search'),
    ]

    for old, new in replacements:
        html = html.replace(old, new)

    return html

@app.get("/")
def root():
    return {"status": "ok"}

@app.get("/professional/{path:path}")
def professional_proxy(path: str):
    return RedirectResponse("https://www.merckmanuals.com/professional/" + path)

@app.get("/merck")
def merck(query: str = "Acute coronary syndrome"):
    print(query)
    url = f"https://www.merckmanuals.com/professional/searchresults?query={quote(query)}"
    driver = webdriver.Chrome()
    driver.get(url)
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.CSS_SELECTOR, 'a[href*="/professional"]')))

    print("TITLE:", driver.title)
    html = driver.page_source
    

    #driver.quit()
    #html = html.replace('<head>', '<head><base href="https://www.merckmanuals.com/">')
    #html = html.replace('href="/professional', 'href="https://www.merckmanuals.com/professional')
    #html = html.replace('src="/professional', 'src="https://www.merckmanuals.com/professional')

    #html = html.replace('srcset="/', 'srcset="https://www.merckmanuals.com')
    #html = html.replace("<script", "<!--<script").replace("</script>", "</script>-->")
    
    #html = html.replace('Loading', '')
    #html = html.replace('class="loading"', 'class="loading" style="display:none"')
    #html = html.replace('<div id="__next">', '<div id="__next"><style>div[style*="position: fixed"],div[style*="z-index"],div[class*="load"],div[class*="overlay"]{display:none!important;}</style>')
    #html = html.replace('placeholder="Search"', f'placeholder="Search" value="{query}"')
    #html = html.replace('type="search"', f'type="search" value="{query}"')

    
    #return HTMLResponse(html)
    driver.quit()

    # 1) 给页面加 base，保证相对路径能解析
    html = html.replace('<head>', '<head><base href="https://www.merckmanuals.com/">', 1)

    # 2) 用你写好的统一修复函数（更全、更稳定）
    html = fix_merck_html(html)

    # 3) 继续保留你原来的 srcset 修复
    html = html.replace('srcset="/', 'srcset="https://www.merckmanuals.com')

    # 4) 继续隐藏 loading/overlay（保留你的）
    html = html.replace('Loading', '')
    html = html.replace('class="loading"', 'class="loading" style="display:none"')
    html = html.replace(
        '<div id="__next">',
        '<div id="__next"><style>'
        'div[style*="position: fixed"],div[style*="z-index"],'
        'div[class*="load"],div[class*="overlay"]{display:none!important;}'
        '</style>',
        1
    )

    # 5) 关键：用 JS 强制把搜索框填上 query（顶部+正文的 search 都能填）
    inject = f"""
    <script>
      (function() {{
        var q = {query!r};
        var inputs = document.querySelectorAll('input[type="search"], input[placeholder="Search"], input[aria-label*="Search"]');
        for (var i=0; i<inputs.length; i++) {{
          try {{
            inputs[i].value = q;
            inputs[i].setAttribute('value', q);
          }} catch(e) {{}}
        }}
      }})();
    </script>
    """
    html = html.replace("</body>", inject + "</body>", 1)
    html = fix_merck_html(html)


    # 6) 不要再用 placeholder/value 的 replace 了（不稳定）
    # html = html.replace('placeholder="Search"', f'placeholder="Search" value="{query}"')
    # html = html.replace('type="search"', f'type="search" value="{query}"')

    return HTMLResponse(html)

