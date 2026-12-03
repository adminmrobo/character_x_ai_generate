from playwright.sync_api import sync_playwright
def setr(pg, loc, v):
    loc.evaluate("(r,v)=>{r.value=v;r.dispatchEvent(new Event('input'))}", v)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page()
    pg.goto('http://localhost:8767/00_rule/p7.html');pg.wait_for_timeout(600)
    wb=pg.locator('.wb'); r=wb.nth(0).locator('input[type=range]')
    for k,v in enumerate([0,0.02,0.69,0.02]): setr(pg,r.nth(k),v)
    cb=wb.nth(1).locator('input[type=checkbox]'); cb.nth(0).check(); cb.nth(1).check()
    setr(pg,wb.nth(2).locator('input[type=range]'),3)
    for i,v in enumerate('abcde'): wb.nth(3).locator('select').nth(i).select_option(v)
    print('C0', pg.inner_text('#bench-sum'), [wb.nth(i).locator('.out').inner_text().split('\n')[-1][:30] for i in range(4)])
    pg.goto('http://localhost:8768/00_rule/part2.html');pg.wait_for_timeout(600)
    wb=pg.locator('.wb'); s=wb.nth(0).locator('select'); c=wb.nth(0).locator('input[type=checkbox]')
    for k,(h,e) in enumerate([('pink','blue'),('black','gray'),('beige','amber')]): s.nth(2*k).select_option(h); s.nth(2*k+1).select_option(e)
    c.nth(0).check(); c.nth(1).check(); c.nth(10).check(); c.nth(11).check()
    s=wb.nth(1).locator('select'); vals=[1,1,1,1,1,1]
    for k in range(6): s.nth(k).select_option(index=1)
    setr(pg,wb.nth(2).locator('input[type=range]'),3)
    for i,v in enumerate(['2','0','4','1','3']): wb.nth(3).locator('select').nth(i).select_option(v)
    print('G0', pg.inner_text('#bench-sum'), [wb.nth(i).locator('.out').inner_text().split('\n')[-1][:30] for i in range(4)])
    print(wb.nth(1).locator('.out').inner_text()[:300])
    b.close()
