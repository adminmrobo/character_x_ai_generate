"""생성편 3 연습장 미션 판정 확인 (로컬 서버 8768)."""
from playwright.sync_api import sync_playwright
def setr(loc, v): loc.evaluate("(r,v)=>{r.value=v;r.dispatchEvent(new Event('input'))}", v)
def score(wb): return float(wb.locator('.out').inner_text().split('여유 ')[1].split(' ')[0])
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page()
    pg.goto('http://localhost:8768/03_reinforcement/p8.html');pg.wait_for_timeout(4000); wb=pg.locator('.wb'); A=wb.nth(0)
    sel=A.locator('select'); seq=[]
    for step in range(5):
        best=None
        for j in range(8):
            for sg in ('+ 한 걸음','− 한 걸음'):
                A.locator('text=처음부터').click()
                for (jj,ss) in seq: sel.select_option(str(jj)); A.locator(f'text={ss}').click()
                sel.select_option(str(j)); A.locator(f'text={sg}').click(); s=score(A)
                if best is None or s>best[0]: best=(s,j,sg)
        seq.append((best[1],best[2])); print('step',step+1,best)
        A.locator('text=처음부터').click()
        for (jj,ss) in seq: sel.select_option(str(jj)); A.locator(f'text={ss}').click()
        print(A.locator('.out').inner_text().replace(chr(10),' '))
        if '합격' in A.locator('.out').inner_text(): break
    A.locator('text=처음부터').click()
    for (jj,ss) in seq: sel.select_option(str(jj)); A.locator(f'text={ss}').click()
    setr(wb.nth(1).locator('input[type=range]'),'0')
    setr(wb.nth(2).locator('input[type=range]'),'0.5')
    cb=wb.nth(3).locator('input[type=checkbox]')
    for k in (0,2,4): cb.nth(k).check()
    print('G3', pg.inner_text('#bench-sum')); b.close()
