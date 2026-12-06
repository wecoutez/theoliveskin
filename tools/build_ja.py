"""index.html 로 일본어 사이트 ja/index.html 을 만든다.

index.html 을 고친 뒤 이 파일을 다시 실행하면 ja/ 도 같이 바뀜:
    python3 tools/build_ja.py

일본어 사이트는 일본어로 시작, 가격·결제는 영어 사이트와 같음 (USD · PayPal).
글자는 index.html 안의 I18N.ja 를 씀 — 일본어 문구는 거기서 고치면 됨.
"""
from pathlib import Path
import re


SITE = "https://www.theoliveskin.com"
HREFLANG = (f'\n<link rel="alternate" hreflang="en" href="{SITE}/">'
            f'\n<link rel="alternate" hreflang="ko" href="{SITE}/kr/">'
            f'\n<link rel="alternate" hreflang="ja" href="{SITE}/ja/">'
            f'\n<link rel="alternate" hreflang="x-default" href="{SITE}/">')


root = Path(__file__).resolve().parent.parent
s = (root / "index.html").read_text(encoding="utf-8")


def rep(old, new, count=1):
    global s
    n = s.count(old)
    if n != count:
        raise SystemExit(f"index.html 에서 {old[:60]!r} 를 {count}번 찾아야 하는데 {n}번 찾음 — 스크립트를 index.html 에 맞게 고쳐 주세요")
    s = s.replace(old, new)


# 문서 언어 · 제목 · 검색엔진용 주소
rep('<html lang="en">', '<html lang="ja">')
rep('<title>Olive Skin Glow Drop</title>', '<title>Olive Skin Glow Drop｜ネイル＆ボディケアオイル</title>')
rep(f'\n<link rel="canonical" href="{SITE}/">' + HREFLANG, '')
rep('<meta name="description" content="Olive Skin Glow Drop — a healing daily care oil with cold-pressed olive and avocado, inspired by Napa Valley.">',
    '<meta name="description" content="オリーブスキン グロウドロップ — コールドプレスのオリーブオイルとアボカドオイルを配合したネイル＆ボディケアオイル。ナパ・ヴァレーのオリーブ畑から生まれた、一滴のヒーリング。">\n'
    f'<link rel="canonical" href="{SITE}/ja/">' + HREFLANG)

# ja/ 폴더에서 이미지·영상·스크립트 경로가 맞도록
for attr, n in (("src", 17), ("data-src", 3), ("poster", 1)):
    rep(f' {attr}="images/', f' {attr}="../images/', n)
rep('<script src="analytics.js" defer></script>', '<script src="../analytics.js" defer></script>')
s, n = re.subn(r'<script src="chat\.js\?v=(\d+)" defer></script>', r'<script src="../chat.js?v=\1" defer></script>', s, count=1)
if n != 1:
    raise SystemExit("index.html 에서 chat.js 스크립트 줄을 못 찾음")

# 구매 · 결제 — 영어 결제 페이지(USD · PayPal)를 일본어로
rep('<a class="pill dark" id="buy-now" href="checkout.html?qty=1"', '<a class="pill dark" id="buy-now" href="../checkout.html?qty=1&amp;lang=ja"')
rep("buy.href = 'checkout.html?qty=' + qty + '&lang=' + current;", "buy.href = '../checkout.html?qty=' + qty + '&lang=ja';")
rep('<a href="checkout.html" data-i18n="checkout">Checkout</a>', '<a href="../checkout.html?lang=ja" data-i18n="checkout">Checkout</a>')

# 언어: 일본어로 시작, EN/KO 는 각 사이트로 이동
rep("if(b.dataset.lang === 'ko'){ location.href = 'kr/'; return; } if(b.dataset.lang === 'ja'){ location.href = 'ja/'; return; } setLang(b.dataset.lang);",
    "if(b.dataset.lang === 'en'){ location.href = '../?lang=en'; return; } if(b.dataset.lang === 'ko'){ location.href = '../kr/'; return; } setLang('ja');")
rep("""  var start = 'en';
  try{ start = localStorage.getItem('os-lang') || 'en'; }catch(e){}
  var q = new URLSearchParams(location.search).get('lang');
  if(q) start = q;
  if(start === 'ko'){ location.replace('kr/' + location.hash); return; }  // 한국어는 /kr 사이트로
  if(start === 'ja'){ location.replace('ja/' + location.hash); return; }  // 일본어는 /ja 사이트로
""", "  var start = 'ja';\n")

rep("<!DOCTYPE html>\n", "<!DOCTYPE html>\n<!-- 자동 생성 파일: 직접 고치지 말고 index.html 을 고친 뒤 python3 tools/build_ja.py 실행 -->\n")
out = root / "ja" / "index.html"
out.parent.mkdir(exist_ok=True)
out.write_text(s, encoding="utf-8")
print("wrote", out.relative_to(root))
