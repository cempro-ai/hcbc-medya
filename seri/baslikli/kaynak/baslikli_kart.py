# Başlıklı sabit seri kartı (Cem 19.12.2026 onay: "yeni kart dizaynımız böyle olsun, bütün serilerimiz böyle çıksın").
# Düzen A: üstte seri adı (+no) Oswald gri, iri başlık Anton, alt cümle Source Serif 4 italik; bakır #b07a55; kart ölçüsü ve çizim aynı.
# v2 (19.12.2026): sol alt logo/açılım kaldırıldı, slogan "Doğru odaklı destek, sağlıklı yarın." (EN kartta İngilizce: "Support with the right focus, for a healthy tomorrow.").
# Kullanım: python3 baslikli_kart.py <seri: okumalar|vaka|gosterge|yanilgi> <dil: tr|en|ig> "<başlık>" "<alt cümle veya boş>" [no] <çıktı.png>
# Başlık 104px'ten başlar, sığmazsa kendiliğinden küçülür. LinkedIn 1200x628, IG 1200x640.
import sys, re, os, subprocess, tempfile, html
D = os.path.dirname(os.path.abspath(__file__))
KAYNAK = {'okumalar':'seri_okumalar_v2.html','vaka':'seri_vaka_v2.html','gosterge':'seri_gosterge.html','yanilgi':'seri_yanilgi.html'}
AD = {('okumalar','tr'):'Okumalar',('okumalar','en'):'Readings',('vaka','tr'):'BirVakaBirDers',('vaka','en'):'OneCaseOneLesson',
      ('gosterge','tr'):'BirGösterge',('gosterge','en'):'OneMetric',('yanilgi','tr'):'YanlışBilinen',('yanilgi','en'):'ManagementMyths'}
NUMARALI = {'okumalar','vaka'}  # BG/YB dışarıya numarasız (Cem 04.12.2026)
def kur(seri, dil, baslik, alt, no=None):
    t = open(os.path.join(D, 'baslik_ornek_A_v3.html'), encoding='utf-8').read()
    ill = re.search(r'<div class="ill">.*?</svg></div>', open(os.path.join(D, KAYNAK[seri]), encoding='utf-8').read(), re.S).group(0)
    ill = ill.replace('#d9692b', '#b07a55')
    t = re.sub(r'<div class="ill">.*?</svg></div>', lambda m: ill, t, count=1, flags=re.S)
    ad = AD[(seri, 'en' if dil == 'en' else 'tr')]
    ad = ad.upper() if dil == 'en' else ad.replace('i','İ').replace('ı','I').upper()
    ust = ad + (' · #%s' % no if (no and seri in NUMARALI) else '')
    b = html.escape(baslik).replace('\n', '<br>')
    sag = '<div class="sag"><div class="ust">%s</div><h1 id="b" style="font-size:104px;line-height:1.04;margin-top:30px">%s</h1>%s</div>' % (
        html.escape(ust), b, ('<h2 id="a" style="margin-top:22px;font-size:30px">%s</h2>' % html.escape(alt)) if alt else '')
    t = re.sub(r'<div class="sag">.*?</div><div class="bant">', lambda m: sag + '<div class="bant">', t, count=1, flags=re.S)
    # Cem 19.12.2026: sol alt boş (logo ve açılım yok), sağ alt slogan yeni motto
    t = re.sub(r'<div class="bl">.*?</span></div>', '<div class="bl"></div>', t, count=1, flags=re.S)
    t = t.replace('<i>Doğru teşhis, sağlıklı yarın.</i>', '<i>Doğru odaklı destek, sağlıklı yarın.</i>')
    if dil == 'en':
        t = t.replace('<html lang="tr">', '<html lang="en">')
        t = t.replace('<i>Doğru odaklı destek, sağlıklı yarın.</i>', '<i>Support with the right focus, for a healthy tomorrow.</i>')  # Cem 19.12.2026: EN kartta slogan İngilizce (broşür çevirisiyle aynı)
    if dil == 'ig':
        t = t.replace('height:628px', 'height:640px').replace('top:64px', 'top:70px').replace('bottom:36px', 'bottom:42px')
    # sığdırma: başlık ve alt cümle bant çizgisinin 40px üstünde bitsin, sağ kenarı taşmasın
    fit = ('const B=document.getElementById("b"),A=document.getElementById("a"),L=document.querySelector(".bant").getBoundingClientRect().top-40;'
           'let s=104;const r=()=>{const x=(A||B).getBoundingClientRect();return x.bottom>L||B.scrollWidth>B.clientWidth};'
           'while(r()&&s>48){s-=2;B.style.fontSize=s+"px"}document.body.dataset.boyut=s;')
    t = t.replace('document.body.dataset.hazir=1', fit + 'document.body.dataset.hazir=1')
    return t
if __name__ == '__main__':
    a = sys.argv[1:]
    seri, dil, baslik, alt = a[0], a[1], a[2], a[3]
    no, cikti = (a[4], a[5]) if len(a) == 6 else (None, a[4])
    h = os.path.join(D, '_gecici_%s_%s.html' % (seri, dil))
    open(h, 'w', encoding='utf-8').write(kur(seri, dil, baslik, alt, no))
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1200,height:%d}});"
          "await p.goto('file://%s');await p.waitForSelector('body[data-hazir]');await p.waitForTimeout(300);"
          "console.log('baslik px',await p.evaluate(()=>document.body.dataset.boyut));await p.screenshot({path:'%s'});await b.close()})();") % (640 if dil == 'ig' else 628, h, os.path.abspath(cikti))
    subprocess.run(['node', '-e', js], check=True, cwd=D)
    os.remove(h)
