import sys
from playwright.sync_api import sync_playwright
port, d, pre = sys.argv[1], sys.argv[2], sys.argv[3]
with sync_playwright() as p:
    b=p.chromium.launch()
    for W in (1280,390):
        pg=b.new_page(viewport={'width':W,'height':900}); errs=[]
        pg.on('console', lambda m: errs.append(m.text) if m.type=='error' else None); pg.on('pageerror', lambda e: errs.append(str(e)))
        over=[]
        for i in ['index']+[f'p{k}' for k in range(1,7)]:
            pg.goto(f'http://localhost:{port}/{d}/{i}.html');pg.wait_for_timeout(600)
            if pg.evaluate('document.documentElement.scrollWidth')>W+1: over.append(i)
            if W==1280 and i!='index': pg.screenshot(path=f'/tmp/{pre}_{i}.png',full_page=True)
        print(W,errs[:5],over)
    b.close()
