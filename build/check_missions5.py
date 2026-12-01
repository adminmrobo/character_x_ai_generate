"""생성편 5 연습장 미션 판정 확인 (로컬 서버 8768)."""
from playwright.sync_api import sync_playwright
def setr(loc, v): loc.evaluate("(r,v)=>{r.value=v;r.dispatchEvent(new Event('input'))}", v)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page()
    pg.goto('http://localhost:8768/05_self_improve/p8.html');pg.wait_for_timeout(4000); wb=pg.locator('.wb')
    wb.nth(0).locator('select').select_option('0.5'); setr(wb.nth(0).locator('input[type=range]'),'4')
    wb.nth(1).locator('select').nth(0).select_option('0.3')
    for k,v in enumerate(['0.1','0.2','0.05']): wb.nth(2).locator('select').nth(k).select_option(v)
    r=wb.nth(3).locator('input[type=range]')
    best=None
    import itertools
    for x,y,z in itertools.product([0.3,0.5,0.8,-0.7,0.2],[-0.8,-0.7,-0.6],[0.3,0.4,0.2,0.0,-0.2]):
        setr(r.nth(0),str(x)); setr(r.nth(1),str(y)); setr(r.nth(2),str(z)); pg.wait_for_timeout(50)
        if '합격' in wb.nth(3).locator('.out').inner_text(): best=(x,y,z); break
    print('spot',best)
    for k in range(4): print(k, wb.nth(k).locator('.out').inner_text().replace('\n',' ')[:220])
    print('G5', pg.inner_text('#bench-sum')); b.close()
