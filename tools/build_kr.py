"""index.html 로 한국어 사이트 kr/index.html 을 만든다.

index.html 을 고친 뒤 이 파일을 다시 실행하면 kr/ 도 같이 바뀜:
    python3 tools/build_kr.py

한국어 사이트는 한국어로 고정, 가격은 원화, 구매는 페이앱 링크로 연결.
"""
from pathlib import Path
import re


PRICE_WON = 30000
PRICE_KRW = f"{PRICE_WON:,}"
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


# 영어 페이지에만 필요한 줄 빼기
rep(f'\n<link rel="canonical" href="{SITE}/">' + HREFLANG, '')  # 영어 페이지용 줄은 빼고 위에서 새로 넣음
rep("  if(start === 'ko'){ location.replace('kr/' + location.hash); return; }  // 한국어는 /kr 사이트로\n", "")
rep("  if(start === 'ja'){ location.replace('ja/' + location.hash); return; }  // 일본어는 /ja 사이트로\n", "")
rep("if(b.dataset.lang === 'ko'){ location.href = 'kr/'; return; } if(b.dataset.lang === 'ja'){ location.href = 'ja/'; return; } setLang(b.dataset.lang);", "setLang(b.dataset.lang);")

# 문서 언어 · 검색엔진용 주소
rep('<html lang="en">', '<html lang="ko">')
rep('<meta name="description" content="Olive Skin Glow Drop — a healing daily care oil with cold-pressed olive and avocado, inspired by Napa Valley.">',
    '<meta name="description" content="올리브 스킨 글로우 드롭 — 콜드프레스 올리브 오일과 아보카도 오일을 담은 네일 & 바디 케어 오일. 나파 밸리의 올리브 숲에서 영감을 받은 한 방울의 힐링.">\n'
    f'<link rel="canonical" href="{SITE}/kr/">' + HREFLANG)

# kr/ 폴더에서 이미지·영상 경로가 맞도록
for attr, n in (("src", 17), ("data-src", 3), ("poster", 1)):
    rep(f' {attr}="images/', f' {attr}="../images/', n)

rep('<script src="analytics.js" defer></script>', '<script src="../analytics.js" defer></script>')
s = re.sub(r'<script src="chat\.js\?v=(\d+)" defer></script>', r'<script src="../chat.js?v=\1" defer></script>', s, count=1)

# 가격 · 구매 — 원화, 페이앱
rep('<p class="price">$30<small>USD</small></p>', f'<p class="price">{PRICE_KRW}<small>원</small></p>')
rep('announce:"전 세계 배송"', 'announce:"국내 배송 · 간편결제"')
rep('<span class="total" id="total">$30.00</span>', f'<span class="total" id="total">{PRICE_KRW}원</span>')
rep("tEl.textContent = '$' + (qty*PRICE).toFixed(2);", "tEl.textContent = (qty*PRICE_WON).toLocaleString('ko-KR') + '원';")
rep('<button type="button" class="pill" id="add-bag" data-i18n="addBag">Add to bag</button>',
    '<button type="button" class="pill" id="add-bag" data-i18n="addBag" style="display:none">Add to bag</button>')
rep("buy.href = 'checkout.html?qty=' + qty + '&lang=' + current;", "buy.href = 'checkout.html?qty=' + qty;")
# 구매 버튼 → 한국어 주문서(kr/checkout.html) → 페이앱 결제
rep('m4:"PayPal · 카드 결제"', 'm4:"페이앱 · 카드 · 계좌이체 · 간편결제"')
# '한국에서 사랑받고 있어요' 문구는 한국어 사이트에는 넣지 않음 (영어·일본어 사이트에만)
rep('        <p class="loved"><span aria-hidden="true">♥</span> <span data-i18n="loved">In Korea, it\'s already loved by everyday customers and nail salon owners alike.</span></p>\n', '')
# 도매는 문의로만 받음 (푸터 · 구매 버튼 아래 링크 → 이메일 보내기 칸)
rep('<a href="checkout.html" data-i18n="checkout">Checkout</a>', '<a href="checkout.html" data-i18n="checkout">Checkout</a>')  # kr/checkout.html (한국어 주문서)
rep("var current = 'en';", f"var current = 'en', PRICE_WON = {PRICE_WON};")

# 언어: 한국어 고정, EN/JA 는 영어 사이트로 이동
rep("document.querySelectorAll('.lang button').forEach(function(b){ b.addEventListener('click', function(){ setLang(b.dataset.lang); }); });",
    "document.querySelectorAll('.lang button').forEach(function(b){ b.addEventListener('click', function(){ if(b.dataset.lang === 'en') location.href = '../?lang=en'; else if(b.dataset.lang === 'ja') location.href = '../ja/'; }); });")
rep("""  var start = 'en';
  try{ start = localStorage.getItem('os-lang') || 'en'; }catch(e){}
  var q = new URLSearchParams(location.search).get('lang');
  if(q) start = q;""", "  var start = 'ko';")

out = root / "kr" / "index.html"
rep("<!DOCTYPE html>\n", "<!DOCTYPE html>\n<!-- 자동 생성 파일: 직접 고치지 말고 index.html 을 고친 뒤 python3 tools/build_kr.py 실행 -->\n")
out.write_text(s, encoding="utf-8")
print("wrote", out.relative_to(root))
