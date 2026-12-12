"""Optional local Playwright regression. Requires installed playwright and Chromium."""
from pathlib import Path
import shutil
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
probe=(ROOT/'scripts/scroll-probe.js').read_text()
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome') or None,headless=True,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='no-preference')
    page.set_content((ROOT/'tests/pinned-scroll.html').read_text())
    for progress in (0,.25,.5,.75,1,.5,0):
        page.evaluate('(y)=>scrollTo(0,y)',900+2700*progress)
        page.wait_for_timeout(100)
        result=page.evaluate(probe,{'selectors':['.chapter','.stage','.strip','.panel','.dots i']})
        assert result['nativeAnimationCount']==0
        row=next(r for r in result['rows'] if r['classes']=='strip')
        assert 'wide-or-overflow-track' in row['reasons']
        pin=next(r for r in result['rows'] if r['classes']=='stage')
        assert abs(pin['rect'][1])<1
        assert abs(row['rect'][0]+4320*progress)<2,(progress,row['rect'])
        assert page.locator('.dots .on').count()==1
        assert page.locator('.dots i').nth(min(3,int(progress*4+.001))).get_attribute('class')=='on'
    page.evaluate('scrollTo(0,4000)');page.wait_for_timeout(100)
    assert page.locator('.stage').bounding_box()['y']<0
    for width,mode in [(390,'no-preference'),(1440,'reduce')]:
        page.set_viewport_size({'width':width,'height':900});page.emulate_media(reduced_motion=mode);page.set_content((ROOT/'tests/pinned-scroll.html').read_text())
        assert page.locator('.stage').evaluate('(e)=>getComputedStyle(e).position')=='relative'
        assert page.locator('.strip').evaluate('(e)=>getComputedStyle(e).transform')=='none'
    browser.close()
print('Pinned scroll regression passed')
