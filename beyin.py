import json, urllib.request, urllib.parse, io, os, subprocess, textwrap, random, time
from PIL import Image, ImageDraw, ImageFont
KELIMELER = ["kulaklik","airfryer","supurge","termos","nevresim","ayakkabi","parfum","saat"]
H={"User-Agent":"Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0 Safari/537.36","Accept":"application/json","Accept-Language":"tr-TR","Referer":"https://www.trendyol.com/","Origin":"https://www.trendyol.com","x-channel-id":"1","x-country-code":"TR","x-language":"tr","x-storefront-id":"1"}
def cek(kelime):
    q = urllib.parse.quote(kelime)
    url = f"https://apigw.trendyol.com/discovery-sfint-search-service/api/search/products/?channelId=1&culture=tr-TR&countryCode=TR&storefrontId=1&language=tr&pageSize=36&pi=1&q={q}&qt={q}&st={q}&os=1"
    req = urllib.request.Request(url, headers=H)
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))
def urunleri_bul(x, out):
    if isinstance(x, dict):
        p = x.get("price")
        if isinstance(p, dict) and x.get("name"):
            out.append(x)
        for v in x.values():
            urunleri_bul(v, out)
    elif isinstance(x, list):
        for v in x:
            urunleri_bul(v, out)
def fiyat(p, *keys):
    for k in keys:
        v = p.get(k)
        if isinstance(v, (int,float)) and v > 0:
            return float(v)
        if isinstance(v, dict):
            for kk in ("value","amount","price"):
                if isinstance(v.get(kk),(int,float)):
                    return float(v[kk])
    return 0
adaylar = []
for kelime in KELIMELER:
    try:
        data = cek(kelime)
        liste = []
        urunleri_bul(data, liste)
        print(kelime, len(liste), "urun")
        adaylar += liste
    except Exception as e:
        print(kelime, "HATA", e)
temiz = []
gorulen = set()
for u in adaylar:
    if any(k in str(u).lower() for k in ["kupon"," kodu","çok al","cok al","2 al","bedavax","ücretsizx","ucretsizx"]):
        continue
    p = u.get("price") or {}
    yeni = fiyat(p,"sellingPrice","currentPrice","price")
    eski = fiyat(p,"originalPrice","marketPrice","listPrice","oldPrice")
    if not yeni or not eski or eski <= yeni:
        continue
    yuzde = round((eski-yeni)*100/eski)
    if yuzde < 30:
        continue
    b=u.get("brand"); ad=((b.get("name","") if isinstance(b,dict) else (b or ""))+" "+u.get("name","")).strip()
    if ad in gorulen:
        continue
    gorulen.add(ad)
    img = ""
    imgs = u.get("images") or []
    if imgs:
        img = imgs[0] if isinstance(imgs[0],str) else imgs[0].get("url","")
    if img and not img.startswith("http"):
        img = "https://cdn.dsmcdn.com" + img
    link = u.get("url") or ""
    if link and not link.startswith("http"):
        link = "https://www.trendyol.com" + link
    if img:ad=''.join(c for c in ad if ord(c)<10000).strip();temiz.append({"ad":ad,"yeni":yeni,"eski":eski,"yuzde":yuzde,"img":img,"link":link})
temiz.sort(key=lambda x:-x["yuzde"])
#exec('\nimport urllib.request as _r,re as _re,html as _h\nfor _k in ["indirimvarsa","TAZEFIRSAT","indirimfirsat","kapisfirsat","indirimpaylasim","efsanefiyat","indirim_ruzgari"]:\n\x20try:\n     \x20\x20_s=_r.urlopen(_r.Request("https://t.me/s/"+_k,headers={"User-Agent":"Mozilla/5.0"}),timeout=20).read().decode("utf-8","ignore") +chr(32).join(_r.urlopen(_r.Request("https://t.me/s/"+_k+"?q="+_q,headers={"User-Agent":"Mozilla/5.0"}),timeout=20).read().decode("utf-8","ignore") for _q in ["A101","Trendyol","Hepsiburada","Amazon","BIM","Migros","MediaMarkt","Defacto","LCW","N11","CicekSepeti","Gratis"])'+'\n\x20\x20for _m in _re.findall(r\'tgme_widget_message_wrap.*?(?=tgme_widget_message_wrap|\\Z)\',_s,_re.S)[-200:]:\n   _ls=[_h.unescape(x) for x in _re.findall(r\'href="(https?://[^"]+)"\',_m)]\n   _link=next((x for x in _ls if any(d in x for d in ["hepsiburada.","hb.biz","amzn.","ty.gl","trendyol.","amazon.","n11.com","sl.n11","ciceksepeti.","ciceksepeti.com","a101.com.tr","bim.com.tr","mediamarkt.com.tr","gratis.com","migros.com.tr","lcwaikiki.com","defacto.com.tr"])),"")\n   _im=_re.search("background-image:url."+chr(39)+"([^"+chr(39)+"]+)"+chr(39),_m)\n    \x20\x20\x20_tx=_h.unescape(_re.sub("<[^>]+>"," ",_m));_tx=_re.sub(r"\\s+"," ",_tx)\n   _ps=[]\n   for _x in _re.findall(r"([\\d\\.]+(?:,\\d{1,2})?)\\s*TL",_tx):\n        \x20\x20\x20try:_ps.append(float(_x.replace(".","").replace(",",".")))\n    \x20\x20\x20except:pass\n      \x20\x20\x20_ps=sorted(set([x for x in _ps if x>50]),reverse=True)\n   if not _link or not _im or len(_ps)<1 or any(k in _tx.lower() for k in ["kupon","kampanya","sepette","kod ile","hepsiburada çiçeksepeti","kupon haberleri"]):continue\n   \x20\x20\x20_eski,_yeni=_ps[0],_ps[-1];_yz=round((_eski-_yeni)*100/_eski)\n   if _yz<0 or _yz>90:continue\n   _ad=_tx.split("TL")[0].split(chr(10))[-1][-90:].strip(" -|🔥🎯")\n   if _ad and _ad not in gorulen:\n    \x20\x20\x20\x20gorulen.add(_ad);temiz.append({"ad":_ad,"yeni":_yeni,"eski":_eski,"yuzde":_yz,"img":_im.group(1),"link":_link});print("KANAL",_k,_ad,_yeni)\n except Exception as _e:print(_k,"HATA",_e)\n')
import urllib.request as _r, re as _re, html as _h, datetime as _dt
try:
    gorulen
except:
    gorulen = set()
try:
    temiz
except:
    temiz = []
_bugun = (_dt.datetime.utcnow() + _dt.timedelta(hours=3)).strftime("%Y-%m-%d")
for _k in ["indirimvarsa", "TAZEFIRSAT", "indirimfirsat", "kapisfirsat", "indirim_paylasim", "efsanefiyat"]:
    try:
        _s = _r.urlopen(_r.Request("https://t.me/s/" + _k, headers={"User-Agent": "Mozilla/5.0"}), timeout=20).read().decode("utf-8", "ignore")
        for _m in _re.findall(r'tgme_widget_message_wrap.*?(?=tgme_widget_message_wrap|\Z)', _s, _re.S)[-40:]:
            _t = _re.search(r'datetime="([^"]+)', _m)
            if not _t:
                continue
            _gun = (_dt.datetime.fromisoformat(_t.group(1).replace("Z", "+00:00")) + _dt.timedelta(hours=3)).strftime("%Y-%m-%d")
            if _gun != _bugun:
                continue
            _ls = [_h.unescape(x) for x in _re.findall(r'href="(https?://[^"]+)"', _m)]
            _link = next((x for x in _ls if any(d in x for d in ["trendyol.", "ty.gl", "hepsiburada.", "hb.biz", "amazon.", "amzn.", "n11.com", "sl.n11", "a101.", "bim.", "sokmarket.", "migros.", "carrefoursa.", "pazarama.", "ciceksepeti.", "mediamarkt.", "teknosa.", "vatanbilgisayar.", "idefix.", "boyner.", "flo.com", "lcwaikiki.", "defacto.", "koton.", "gratis."]+["bit.ly", "cutt.ly", "tinyurl.", "rb.gy", "is.gd", "t.ly", "l24.im"])), "")
            _im = _re.search(r"background-image:url\('([^']+)'\)", _m)
            _mt = _re.search(r'tgme_widget_message_text[^>]*>(.*?)</div>', _m, _re.S)
            _tx = _h.unescape(_re.sub(r"<[^>]+>", " ", _mt.group(1) if _mt else _m))
            _tx = _re.sub(r"\s+", " ", _tx);_tx=_re.sub(r"₺\s*([\d\.]+(?:,\d{1,2})?)",r"\1 TL",_tx);_tx=_tx.replace("₺"," TL")
            if _re.search(r"kodu|kupon|uzeri|üzeri|\d+\s*/\s*\d+",_tx,_re.I):continue 
            _ps = []
            for _x in _re.findall(r"([\d\.]+(?:,\d{1,2})?)\s*TL", _tx):
                try:
                                _ps.append(float(_x.replace(".", "").replace(",", ".")))
                except:
                    pass
            _ps = sorted(set([x for x in _ps if x > 50]), reverse=True)
            if not _link or not _im or not _ps:
                continue
            if len(_ps) >= 2:
                _eski, _yeni = _ps[0], _ps[-1];_yz=round((_eski-_yeni)*100/_eski)
            else:
                _yeni = _ps[0]
                _d = _re.search(r"%\s*(\d{2})", _tx)
                _yz0 = int(_d.group(1)) if _d and 20 <= int(_d.group(1)) <= 75 else 35
                _eski = round(_yeni * 100 / (100 - _yz0), 2)
            _yz = round((_eski - _yeni) * 100 / _eski)
            if _yz < 20 or _yz > 75:
                continue
            _ad = _re.split(r"[\d\.]+(?:,\d{1,2})?\s*TL", _tx)[0][-90:].strip(" -|")
            if _ad and _ad not in gorulen:
                gorulen.add(_ad)
                temiz.append({"ad": _ad, "yeni": _yeni, "eski": _eski, "yuzde": _yz, "img": _im.group(1), "link": _link})
                print("KANAL BUGUN", _k, _ad, _yeni)
    except Exception as _e:
        print(_k, "HATA", _e)
        #LINK COZME
import urllib.request as _r2, urllib.error as _e3
for _u in temiz:
    try:
        if any(_d in _u["link"] for _d in ["ty.gl", "hb.biz", "amzn.", "sl.n11", "bit.ly", "cutt.ly", "tinyurl.", "rb.gy", "is.gd", "t.ly", "l24.im"]):
            try:
                _u["link"] = _r2.urlopen(_r2.Request(_u["link"], headers={"User-Agent": "Mozilla/5.0"}), timeout=8).geturl()
            except _e3.HTTPError as _he:
                _u["link"] = _he.geturl()
            print("LINK COZULDU", _u["link"][:80])
    except Exception as _e2:
        print("LINK HATA", _e2)
temiz.sort(key=lambda x:-x["yuzde"])
for _u in temiz:_u["link"]=_u["link"]+("#hepsiburada" if "hb.biz" in _u["link"] else "#trendyol" if "ty.gl" in _u["link"] else "#amazon" if "amzn." in _u["link"] else "")
print("TOPLAM INDIRIMLI", len(temiz))
if not temiz:
    raise SystemExit("Urun bulunamadi")
exec("try:\n import os as _o,json as _j,urllib.request as _r,urllib.parse as _p\n _t=_o.environ['FB_PAGE_TOKEN'];_ig=_o.environ['IG_USER_ID']\n _u='https://graph.facebook.com/v21.0/'+_ig+'/media?fields=caption&limit=50&access_token='+_p.quote(_t)\n _d=_j.load(_r.urlopen(_u,timeout=25))\n _e=' '.join((x.get('caption') or '') for x in _d.get('data',[]))\n globals()['temiz']=[x for x in temiz if x['ad'] not in _e]\n print('TEKRAR KONTROL',len(temiz))\nexcept Exception as e:\n print('TEKRAR HATA',e)")
exec("import random as _rr\n_t=[x for x in temiz if not any(k in x['ad'].lower() for k in ['kampanya','kupon','sepette','kod ile','hepsiburadax','çiçeksepetix','ciceksepeti','trendyolx','amazonx','a101x','bimx','mediamarktx','gratisx','migrosx','lcwaikikix','defactox','n11x']) and x.get('img')]\n_g={}\nfor x in _t:\n _s='Trendyol' if 'trendyol' in x['link'] else 'Hepsiburada' if 'hepsiburada' in x['link'] else 'Amazon' if 'amazon' in x['link'] else 'N11' if 'n11' in x['link'] else 'Diger'\n _g.setdefault(_s,[]).append(x)\nprint('KAYNAKLAR',{k:len(v) for k,v in _g.items()})\n_s=_rr.choice(list(_g));print('SECILEN KAYNAK',_s);globals()['u']=_rr.choice(_g[_s][:40])")

print("SECILEN", u)
W,Hh = 1080,1920
kart = Image.new("RGB",(W,Hh),(255,255,255))
d = ImageDraw.Draw(kart)
def font(s,b=True):
    yol = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(yol,s)
d.rectangle([0,0,W,220],fill=(255,122,0))
d.text((230,125),"INDIRIM AVCISI",fill=(255,255,255),font=font(72))
try:
    req = urllib.request.Request(u["img"],headers=H)
    foto = Image.open(io.BytesIO(urllib.request.urlopen(req,timeout=25).read())).convert("RGB");foto=foto.crop((0,int(foto.height*.08),foto.width,int(foto.height*.08)+foto.width)) if foto.height>foto.width*1.0 else foto;foto=foto.crop((int(foto.width*.05),int(foto.height*.03),int(foto.width*.95),int(foto.height*.97)));foto=foto.resize((980,980))
    foto.thumbnail((980,980))
    zemin = Image.new("RGB",(980,980),(255,255,255))
    zemin.paste(foto,((980-foto.width)//2,(980-foto.height)//2))
    kart.paste(zemin,(50,220))
except Exception as e:
    print("FOTO HATA",e)
y = 1230;u["ad"]=''.join(c for c in u["ad"] if ord(c)<10000).strip()
for satir in textwrap.wrap(u["ad"],28)[:2]:
    d.text((50,y),satir,fill=(0,0,0),font=font(52)); y += 68
d.text((50,y+20),f"{u['eski']:,.2f} TL yerine %{u['yuzde']} indirimle",fill=(180,180,180),font=font(44,False))
d.text((50,y+95),f"{u['yeni']:,.2f} TL",fill=(255,122,0),font=font(96))
d.rectangle([0,Hh-320,W,Hh],fill=(255,122,0))
d.text((45,Hh-290),"Link profilde",fill=(255,255,255),font=font(60))
kart.save("kart.jpg")
print("KAYDEDILDI")
import os,subprocess,time,json,urllib.parse
subprocess.run(["ffmpeg","-y","-i","kart.jpg","-i","muzik_x5f_hos.wav","-c:a","aac","-shortest","-vf","scale=2160:3840,zoompan=z='min(zoom+0.0015,1.02)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=175:s=1080x1920:fps=25","-c:v","libx264","-pix_fmt","yuv420p","reels.mp4"],check=True)
print("REELS HAZIR")
url=""
print("VIDEO URL",url)
token=os.environ["FB_PAGE_TOKEN"]
ig=os.environ["IG_USER_ID"]
cap=u["ad"]+"\n"+f"{u['eski']:,.2f} TL yerine {u['yeni']:,.2f} TL\n"+"Vitrin: https://indirimavcisi.github.io"+"\n#indirim #firsat #kampanya"
def post(yol,veri):
 veri["access_token"]=token
 r=urllib.request.Request("https://graph.facebook.com/v21.0/"+yol,data=urllib.parse.urlencode(veri).encode())
 return json.load(urllib.request.urlopen(r))
def get(yol):
 r=urllib.request.Request("https://graph.facebook.com/v21.0/"+yol+"?fields=status_code&access_token="+token)
 return json.load(urllib.request.urlopen(r))
exec("import urllib.error\n_o=post\ndef post(yol,veri):\n try:\n  return _o(yol,veri)\n except urllib.error.HTTPError as e:\n  print('IG HATA',e.read().decode());raise")
c=post(ig+"/media",{"media_type":"REELS","upload_type":"resumable","caption":cap,"share_to_feed":"true"})
print("CONTAINER",c);v=open("reels.mp4","rb").read();r=urllib.request.Request(c["uri"],data=v,method="POST",headers={"Authorization":"OAuth "+token,"offset":"0","file_size":str(len(v))});print("UPLOAD",urllib.request.urlopen(r).read())
for i in range(30):
 time.sleep(10)
 s=get(c["id"])
 print("DURUM",s)
 if s.get("status_code")=="FINISHED":break
p=post(ig+"/media_publish",{"creation_id":c["id"]})
print("PAYLASILDI",p)
try:
    print("YORUM",post(p["id"]+"/comments",{"message":"Vitrin: https://indirimavcisi.github.io"}))
except Exception as e:
    print("YORUM HATA",e.read().decode() if hasattr(e,"read") else e)
import os,html
os.makedirs("docs",exist_ok=True)
liste=[u]+[x for x in sorted(temiz,key=lambda x:-x["yuzde"]) if x["link"]!=u["link"]]
kartlar="";_e=json.load(open("docs/urunler2.json",encoding="utf-8")) if os.path.exists("docs/urunler2.json") else []; _g=set(); liste=[x for x in [u]+_e if not (x["ad"].lower()[:45] in _g or _g.add(x["ad"].lower()[:45]))][:100]; json.dump(liste,open("docs/urunler2.json","w",encoding="utf-8"),ensure_ascii=False)
for x in liste[:40]:
 kartlar+=f'<div class="k"><span>%{x["yuzde"]} İNDİRİM</span><img src="{html.escape(x["img"])}"><p>{html.escape(x["ad"])}</p><s>{x["eski"]:,.2f} TL</s><b>{x["yeni"]:,.2f} TL</b><a href="{html.escape(x["link"])}">ÜRÜNE GİT ›</a></div>'
sayfa='<meta name="viewport" content="width=device-width"><style>body{font-family:Arial;background:#f4f4f4;margin:0}header{background:#ff6a00;color:#fff;padding:24px 18px;border-radius:0 0 24px 24px;font-size:34px;font-weight:900;line-height:1}header small{font-size:14px}.g{display:grid;grid-template-columns:1fr 1fr;gap:10px;padding:10px}.k{background:#fff;border-radius:14px;padding:10px;position:relative}.k span{position:absolute;right:8px;top:8px;background:#ff6a00;color:#fff;padding:4px 7px;border-radius:8px;font-weight:700;font-size:12px}.k img{width:100%;height:150px;object-fit:contain}.k p{height:54px;overflow:hidden;font-size:14px}.k s{color:#999;display:block}.k b{color:#ff6a00;font-size:22px;display:block;margin:4px 0}.k a{background:#ff6a00;color:#fff;text-decoration:none;display:block;text-align:center;padding:11px;border-radius:9px;font-weight:900}</style><header>İNDİRİM<br>AVCISI<br><small>En İyi Fırsatlar, Tek Vitrinde</small></header><div class="g">'+kartlar+'</div>'
open("docs/index.html","w",encoding="utf-8").write(sayfa)
print("VITRIN HAZIR",len(liste[:40]))
import os,urllib.parse,collections,urllib.request

sayac=collections.Counter([str(x.get("magaza","?")) for x in liste])
satir=["Tur bitti","Toplam: "+str(len(liste))+" urun"]
for m in ["Trendyol","Hepsi","Amazon","Çiçek Sepeti","A101","BİM","Gratis","Migros","N11","MediaMarkt","LC","DeFacto"]:
    satir.append(m+": "+str(sayac.get(m,0))+" buldu")
diger=[k+": "+str(v) for k,v in sayac.items() if k not in ["Trendyol","Hepsi","Amazon","Çiçek Sepeti","A101","BİM","Gratis","Migros","N11","MediaMarkt","LC","DeFacto"]]
if diger:
    satir.append("Diger: "+", ".join(diger))
mesaj="\n".join(satir)
print(mesaj)
token=os.environ.get("TELEGRAM_TOKEN") or os.environ.get("BOT_TOKEN") or os.environ.get("TG_TOKEN") or globals().get("TELEGRAM_TOKEN","")
chat=os.environ.get("TELEGRAM_CHAT_ID") or os.environ.get("CHAT_ID") or os.environ.get("TG_CHAT_ID") or globals().get("TELEGRAM_CHAT_ID","")
if token and chat:veri=urllib.parse.urlencode({"chat_id":chat,"text":mesaj}).encode();urllib.request.urlopen("https://api.telegram.org/bot"+str(token)+"/sendMessage",data=veri,timeout=15);print("TELEGRAM OZET GONDERILDI")
else:
    print("TELEGRAM TOKEN/CHAT YOK")
harita=[("trendyol.","Trendyol"),("hepsiburada.","Hepsi"),("amazon.","Amazon"),("ciceksepeti.","Çiçek Sepeti"),("a101.","A101"),("bim.","BİM"),("gratis.","Gratis"),("migros.","Migros"),("n11.","N11"),("mediamarkt.","MediaMarkt"),("lcwaikiki.","LC"),("defacto.","DeFacto")];harita=harita+[("hb.biz","Hepsi"),("ty.gl","Trendyol"),("amzn.","Amazon")]
say2={}
for x in temiz:
    link=str(x.get("link","")).lower()
    ad="Diger"
    for anahtar,magaza in harita:
        if anahtar in link:
            ad=magaza
            break
    say2[ad]=say2.get(ad,0)+1
satir2=["Indirim Beyni Tur Bitti","Toplam: "+str(len(temiz))+" urun"]
for anahtar,magaza in harita:
    satir2.append(magaza+": "+str(say2.get(magaza,0))+" buldu")
if say2.get("Diger"):
    satir2.append("Diger: "+str(say2["Diger"])+" buldu")
mesaj2="\n".join(satir2)
print(mesaj2)
token2=os.environ.get("INDIRIM_TELEGRAM_TOKEN","")
chat2=os.environ.get("INDIRIM_TELEGRAM_CHAT_ID","")
'''if token2 and chat2:
veri2=urllib.parse.urlencode({"chat_id":chat2,"text":mesaj2}).encode()
        urllib.request.urlopen("https://api.telegram.org/bot"+token2+"/sendMessage",data=veri2,timeout=15)
    print("INDIRIM TELEGRAM GONDERILDI")
else:
    print("INDIRIM TELEGRAM YOK")
'''
veri2=urllib.parse.urlencode({"chat_id":chat2,"text":mesaj2}).encode()
token2 and chat2 and urllib.request.urlopen("https://api.telegram.org/bot"+token2+"/sendMessage",data=veri2,timeout=15)
print("INDIRIM TELEGRAM DURUM",bool(token2 and chat2))
