import json, urllib.request, urllib.parse, io, os, subprocess, textwrap, random, time
from PIL import Image, ImageDraw, ImageFont, ImageChops
KELIMELER = ["airfryer","ampul","ayakkabi","bebek","bisiklet","blender","bot","canta","ceket","cep telefonu","camasir makinesi","caydanlik","cocuk","deterjan","elbise","elektrikli supurge","etek","firin","gomlek","gozluk","hali","havlu","hirdavat","isitici","jean","kahve makinesi","kamp","kamera","kazak","klima","kol saati","koltuk","kozmetik","kulaklik","lamba","laptop","makyaj","masa","mont","mutfak","nevresim","ofis","oyuncak","pantolon","parfum","perde","robot supurge","sandalye","sampuan","scooter","spor ayakkabi","tablet","tencere","termos","tisort","tost makinesi","tv","utu","valiz","yatak","yemek takimi","yorgan","akilli saat","araba aksesuar","banyo","bebek arabasi","bicak","bilgisayar","bornoz","buzdolabi","cadir","cezve","cilt bakim","dekorasyon","el aletleri","erkek giyim","ev tekstili","fener","gardrop","gunes kremi","hamak","hediye","hoparlor","kadin giyim","kahve","kanepe","kask","kedi mamasi","kitap","klavye","kopek mamasi","kupa","kurutma makinesi","mangal","matkap","mikrodalga","mikser","monitor","mouse","musluk","ocak","okul cantasi","pijama","powerbank","priz","raf","ruj","sac kurutma","sandalet","sehpa","serum","sirt cantasi","soba","spor giyim","su aritma","sweatshirt","tabak","tava","telefon kilifi","temizlik","terlik","tesettur","tiras makinesi","triko","usb bellek","vantilator","vitamin","yastik","yazici","yoga","yuz kremi","oyun konsolu","ps5","drone","ssd","ekran karti","sarj aleti","sarj kablosu","adaptor","dik supurge","buharli temizleyici","koltuk yikama makinesi","epilator","elektrikli dis fircasi","bebek bezi","islak mendil","kagit havlu","tuvalet kagidi","ped","deodorant","dis macunu","tras bicagi","zeytinyagi","bal","kuruyemis","cay","protein tozu","sac boyasi","oje","fondoten","maskara","eyeliner","allik","nemlendirici","el kremi","esofman","tayt","sort","corap","ic giyim","mayo","bikini","bere","sapka","kemer","cuzdan","kolye","kupe","bileklik","yuzuk","taki","puset","oto koltugu","emzik","biberon","lego","puzzle","dumbbell","kosu bandi","pilates mati","paten","avize","abajur","led serit","duvar kagidi","boya","avadanlik","kompresor","jenerator","aku","lastik","motor yagi","oto paspas","ruj","lip gloss","pudra","bb krem","cc krem","gunes kremi","tonik","yuz maskesi","peeling","sac maskesi","sac yagi","vucut losyonu","aydinlatici","kas kalemi","goz kalemi","dudak kalemi","makyaj sungeri","makyaj fircasi","roll on","agda","tuy dokucu krem","selulit kremi","akne kremi","goz alti kremi","dudak balmi","cilt bakim serumu","leke cikarici"]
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
for kelime in random.sample(KELIMELER,12):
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
    p = u.get("price") or {}
    yeni = fiyat(p,"discountedPrice","sellingPrice","currentPrice","price")
    eski = fiyat(p,"originalPrice","marketPrice","listPrice","oldPrice")
    if not yeni or not eski or eski <= yeni or yeni>5000:
        continue
    yuzde = round((eski-yeni)*100/eski)
    if yuzde < 40:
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
    if img:
        temiz.append({"ad":ad,"yeni":yeni,"eski":eski,"yuzde":yuzde,"img":img,"link":link})
temiz.sort(key=lambda x:-x["yuzde"])
exec('\nimport urllib.request as _r,re as _re,html as _h\nfor _k in ["indirimvarsa","TAZEFIRSAT","indirimfirsat","kapisfirsat","indirimpaylasim","efsanefiyat"]:\n try:\n  _s=_r.urlopen(_r.Request("https://t.me/s/"+_k,headers={"User-Agent":"Mozilla/5.0"}),timeout=20).read().decode("utf-8","ignore")\n  for _m in _re.findall(r\'tgme_widget_message_wrap.*?(?=tgme_widget_message_wrap|\\Z)\',_s,_re.S)[-20:]:\n   _ls=[_h.unescape(x) for x in _re.findall(r\'href="(https?://[^"]+)"\',_m)]\n   _link=next((x for x in _ls if any(d in x for d in ["hepsiburada.","amazon.","n11.com","sl.n11","ciceksepeti.","ciceksepeti.com","a101.com.tr","bim.com.tr","mediamarkt.com.tr","gratis.com","migros.com.tr","lcwaikiki.com","defacto.com.tr"])),"")\n   _im=_re.search(r"background-image:url\\(\'([^\']+)\'\\)",_m)\n   _tx=_h.unescape(_re.sub("<[^>]+>"," ",_m));_tx=_re.sub(r"\\s+"," ",_tx)\n   _ps=[]\n   for _x in _re.findall(r"([\\d\\.]+(?:,\\d{1,2})?)\\s*TL",_tx):\n    try:_ps.append(float(_x.replace(".","").replace(",",".")))\n    except:pass\n   _ps=sorted(set([x for x in _ps if x>50]),reverse=True)\n   if not _link or not _im or len(_ps)<2 or any(k in _tx.lower() for k in ["kupon","kampanya","sepette","kod ile","hepsiburada çiçeksepeti","kupon haberleri"]):continue\n   _eski,_yeni=_ps[0],_ps[-1];_yz=round((_eski-_yeni)*100/_eski)\n   if _yz<20 or _yeni>2500 or _yz>90:continue\n   _ad=_tx.split("TL")[0].split(chr(10))[-1][-90:].strip(" -|🔥🎯")\n   if _ad and _ad not in gorulen:\n    gorulen.add(_ad);temiz.append({"ad":_ad,"yeni":_yeni,"eski":_eski,"yuzde":_yz,"img":_im.group(1),"link":_link});print("KANAL",_k,_ad,_yeni)\n except Exception as _e:print(_k,"HATA",_e)\n')
temiz.sort(key=lambda x:-x["yuzde"])
print("TOPLAM INDIRIMLI", len(temiz))
if not temiz:
    raise SystemExit("Urun bulunamadi")
exec("try:\n import os as _o,json as _j,urllib.request as _r,urllib.parse as _p\n _t=_o.environ['FB_PAGE_TOKEN'];_ig=_o.environ['IG_USER_ID']\n _u='https://graph.facebook.com/v21.0/'+_ig+'/media?fields=caption&limit=50&access_token='+_p.quote(_t)\n _d=_j.load(_r.urlopen(_u,timeout=25))\n _e=' '.join((x.get('caption') or '') for x in _d.get('data',[]))\n globals()['temiz']=[x for x in temiz if x['ad'] not in _e]\n print('TEKRAR KONTROL',len(temiz))\nexcept Exception as e:\n print('TEKRAR HATA',e)");import random as _rp;_oc=_rp.choice;_rp.choice=lambda s:_oc(s) if s else _oc(temiz)
exec("import random as _rr\n_t=[x for x in temiz if not any(k in x['ad'].lower() for k in ['kampanya','kupon','sepette','kod ile','hepsiburada','çiçeksepeti','ciceksepeti','trendyol','amazon','a101','bim','mediamarkt','gratis','migros','lcwaikiki','defacto','n11']) and x.get('img')]\n_g={}\nfor x in _t:\n _s='Trendyol' if 'trendyol' in x['link'] else 'Hepsiburada' if 'hepsiburada' in x['link'] else 'Amazon' if 'amazon' in x['link'] else 'N11' if 'n11' in x['link'] else 'Diger'\n _g.setdefault(_s,[]).append(x)\nprint('KAYNAKLAR',{k:len(v) for k,v in _g.items()})\n_s=_rr.choice(list(_g));print('SECILEN KAYNAK',_s);globals()['u']=_rr.choice(_g[_s][:40])")

print("SECILEN", u)
W,Hh = 1080,1920
kart = Image.new("RGB",(W,Hh),(255,255,255))
d = ImageDraw.Draw(kart)
def font(s,b=True):
    yol = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(yol,s)
d.rectangle([0,0,W,220],fill=(255,122,0))
d.text((230,125),"INDIRIM AVCISI",fill=(255,255,255),font=font(72));d.text(((1080-d.textlength("Kaydet , kaçırma",font=font(45)))//2,75),"Kaydet , kaçırma",fill=(255,255,255),font=font(45))
try:
    req = urllib.request.Request(u["img"],headers=H)
    foto = Image.open(io.BytesIO(urllib.request.urlopen(req,timeout=25).read())).convert("RGB");foto=foto.crop(ImageChops.difference(foto,Image.new("RGB",foto.size,(255,255,255))).point(lambda p:255 if p>15 else 0).getbbox() or (0,0,foto.width,foto.height));foto.thumbnail((980,980));foto=foto.resize((round(foto.width*max(980/foto.width,980/foto.height)),round(foto.height*max(980/foto.width,980/foto.height))));foto=foto.crop(((foto.width-980)//2,(foto.height-980)//4,(foto.width+980)//2,(foto.height+2940)//4))
    zemin = Image.new("RGB",(980,980),(255,255,255))
    zemin.paste(foto,((980-foto.width)//2,(980-foto.height)//2))
    kart.paste(zemin,(50,220))
except Exception as e:
    print("FOTO HATA",e)
y = 1230
for satir in textwrap.wrap(u["ad"],28)[:2]:
    d.text((50,y),satir,fill=(0,0,0),font=font(52)); y += 68
d.text((50,y+20),f"{u['eski']:,.2f} TL yerine %{u['yuzde']} indirimle",fill=(180,180,180),font=font(44,False))
d.text((50,y+95),f"{u['yeni']:,.2f} TL",fill=(255,122,0),font=font(96))
d.rectangle([0,Hh-320,W,Hh],fill=(255,122,0))
d.text((45,Hh-290),"Link profilde",fill=(255,255,255),font=font(60))
try:
                _f=Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(u["img"],headers=H),timeout=25).read())).convert("RGB"); ImageDraw.Draw(kart).rectangle([0,220,1080,1330],fill=(255,255,255)); _s=min(1080/_f.width,1110/_f.height); _f=_f.resize((int(_f.width*_s),int(_f.height*_s)),Image.LANCZOS); kart.paste(_f,((1080-_f.width)//2,220)); _d=ImageDraw.Draw(kart); _d.ellipse([830,250,1050,470],fill=(220,0,0)); _fb=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",72); _fk=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",36); _t=f"%{int(round((1-u['yeni']/u['eski'])*100)) if u.get('eski') else 0}"; _d.text((940-_d.textlength(_t,font=_fb)//2,300),_t,fill=(255,255,255),font=_fb); _d.text((940-_d.textlength("INDIRIM",font=_fk)//2,385),"INDIRIM",fill=(255,255,255),font=_fk)
except Exception as e: print("YENI FOTO HATA",e)
d=ImageDraw.Draw(kart); d.rectangle([0,1330,1080,1540],fill=(255,255,255))
_oran=int(round((1-u['yeni']/u['eski'])*100)) if u.get('eski') else 0
d.text((65,1355),f"{u['eski']:,.2f} TL yerine %{_oran} indirimle",fill=(160,160,160),font=font(44,False))
_fiyat=f"{u['yeni']:,.2f} TL"; d.text((65,1425),_fiyat,fill=(255,140,0),font=font(78))
d.text((65+d.textlength(_fiyat,font=font(78))+20,1442),"Link profilde",fill=(255,140,0),font=font(62))
d.rectangle([0,1540,1080,1920],fill=(255,140,0))
_satirlar=textwrap.wrap(u["ad"],24)[:2]; _y=1585-(len(_satirlar)-1)*45
for _satir in _satirlar:
    d.text(((1080-d.textlength(_satir,font=font(62)))//2,_y),_satir,fill=(255,255,255),font=font(62)); _y+=75
    kart.save("kart.jpg")
print("KAYDEDILDI")
import random,shutil;shutil.copy(random.choice(["muzik3.wav","muzik5.wav","muzik6.wav"]),"muzik_hos.wav")
import os,subprocess,time,json,urllib.parse
subprocess.run(["ffmpeg","-y","-i","kart.jpg","-i","muzik_hos.wav","-c:a","aac","-shortest","-vf","scale=2160:3840,zoompan=z='min(zoom+0.0015,1.02)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=175:s=1080x1920:fps=25","-c:v","libx264","-pix_fmt","yuv420p","reels.mp4"],check=True)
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
exec("try:\n import uuid\n b=uuid.uuid4().hex\n d=b''\n for k,v in [('description',cap),('access_token',token)]: d+=('--'+b+'\\r\\nContent-Disposition: form-data; name=\"'+k+'\"\\r\\n\\r\\n'+v+'\\r\\n').encode()\n d+=('--'+b+'\\r\\nContent-Disposition: form-data; name=\"source\"; filename=\"reels.mp4\"\\r\\nContent-Type: video/mp4\\r\\n\\r\\n').encode()+open('reels.mp4','rb').read()+('\\r\\n--'+b+'--\\r\\n').encode()\n r=urllib.request.Request('https://graph.facebook.com/v21.0/me/videos',data=d,headers={'Content-Type':'multipart/form-data; boundary='+b})\n print('FB PAYLASILDI',urllib.request.urlopen(r,timeout=120).read()[:200])\nexcept Exception as e:\n print('FB HATA',e.read().decode() if hasattr(e,'read') else e)")
