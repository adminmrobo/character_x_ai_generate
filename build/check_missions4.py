"""생성편 4 연습장 미션 판정 확인 (로컬 서버 8768)."""
from playwright.sync_api import sync_playwright
def setr(loc, v): loc.evaluate("(r,v)=>{r.value=v;r.dispatchEvent(new Event('input'))}", v)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page()
    pg.goto('http://localhost:8768/04_agent/p8.html');pg.wait_for_timeout(6000); wb=pg.locator('.wb')
    for k,v in enumerate(['ad','spot','sil','fix','face','sheet','go']): wb.nth(0).locator('select').nth(k).select_option(v)
    for k,v in enumerate(['rule','face','cond','paint','mem','chk','hum','hum']): wb.nth(1).locator('select').nth(k).select_option(v)
    wb.nth(2).locator('select').select_option('one'); setr(wb.nth(2).locator('input[type=range]'),'12'); pg.wait_for_timeout(2000)
    cb=wb.nth(3).locator('input[type=checkbox]')
    for k in (4,5,6): cb.nth(k).check()
    for k in range(4): print(k, wb.nth(k).locator('.out').inner_text().replace('\n',' ')[:160])
    print('G4', pg.inner_text('#bench-sum')); b.close()
