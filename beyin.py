import json, urllib.request, urllib.parse, io, os, subprocess, textwrap
from PIL import Image, ImageDraw, ImageFont

KELIMELER = ["kulaklik","airfryer","supurge","termos","nevresim","ayakkabi","parfum","saat"]
H = {"User-Agent":"Mozilla/5.0","Accept":"application/json"}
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
    p = u.get("price") or {}
    yeni = fiyat(p,"discountedPrice","sellingPrice","currentPrice","price")
    eski = fiyat(p,"originalPrice","marketPrice","listPrice","oldPrice")
    if not yeni or not eski or eski <= yeni:
        continue
    yuzde = round((eski-yeni)*100/eski)
    if yuzde < 30:
        continue
    b=u.get("brand"); ad=((b.get("name","") if isinstance(b,dict) else (b or ""))+" "+u.get("name","")).strip()
    #ad = ((u.get("brand") or {}).get("name","") + " " + u.get("name","")).strip()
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
    temiz.append({"ad":ad,"yeni":yeni,"eski":eski,"yuzde":yuzde,"img":img,"link":link})
temiz.sort(key=lambda x:-x["yuzde"])
print("TOPLAM INDIRIMLI", len(temiz))
for u in temiz[:20]:
    print(u["yuzde"], u["ad"], u["eski"], u["yeni"], u["link"])
if not temiz:
    raise SystemExit("Urun bulunamadi")
u = temiz[0]
json.dump(u, open("urun.json","w"), ensure_ascii=False, indent=2)
W,Hh = 1080,1920
kart = Image.new("RGB",(W,Hh),(0,0,0))
d = ImageDraw.Draw(kart)
def font(s,b=True):
    yol = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(yol,s)
d.rectangle([0,0,W,170],fill=(255,122,0))
d.text((45,45),"INDIRIM AVCISI",fill=(255,255,255),font=font(72))
try:
    req = urllib.request.Request(u["img"],headers=H)
    foto = Image.open(io.BytesIO(urllib.request.urlopen(req,timeout=25).read())).convert("RGB")
    foto.thumbnail((980,980))
    zemin = Image.new("RGB",(980,980),(255,255,255))
    zemin.paste(foto,((980-foto.width)//2,(980-foto.height)//2))
    kart.paste(zemin,(50,220))
except Exception as e:
    print("FOTO HATA",e)
y = 1260
for satir in textwrap.wrap(u["ad"],28)[:2]:
    d.text((50,y),satir,fill=(255,255,255),font=font(52)); y += 68
d.text((50,y+20),f"{u['eski']:,.2f} TL yerine %{u['yuzde']} indirimle",fill=(180,180,180),font=font(44,False))
d.text((50,y+95),f"{u['yeni']:,.2f} TL",fill=(255,122,0),font=font(96))
d.rectangle([0,Hh-120,W,Hh],fill=(255,122,0))
d.text((45,Hh-90),"Link profilde",fill=(255,255,255),font=font(52))
kart.save("kart.jpg",quality=92)
print("KART HAZIR")
subprocess.run(["ffmpeg","-y","-loop","1","-i","kart.jpg","-vf","zoompan=z='min(zoom+0.0015,1.12)':d=175:s=1080x1920:fps=25","-t","7","-c:v","libx264","-pix_fmt","yuv420p","reels.mp4"],check=False)
print("REELS", os.path.exists("reels.mp4"))
import requests
token = os.environ["FB_PAGE_TOKEN"]
ig = os.environ["IG_USER_ID"]
aciklama = f"{u['ad']}\n{u['eski']:,.2f} TL yerine {u['yeni']:,.2f} TL\nLink: {u.get('link','')}\n#indirim #firsat"
r = requests.post("https://graph.facebook.com/v21.0/me/photos", data={"access_token": token, "published": "false"}, files={"source": open("kart.jpg","rb")})
print("FB FOTO", r.text)
foto_id = r.json()["id"]  if "id" in r.json() else "0"
r = requests.get(f"https://graph.facebook.com/v21.0/{foto_id}", params={"fields": "images", "access_token": token})
print("FOTO LINK", r.text)
foto_url = r.json()["images"][0]["source"]  if "images" in r.json() else "" 
foto_url = requests.post("https://0x0.st",files={"file":open("kart.jpg","rb")},headers={"User-Agent":"Mozilla/5.0"}).text.strip()
foto_url = foto_url or requests.post("https://catbox.moe/user/api.php",data={"reqtype":"fileupload"},files={"fileToUpload":open("kart.jpg","rb")}).text.strip()
print("FOTO URL",foto_url) 
foto_url = foto_url if foto_url.startswith("http") else requests.post("https://uguu.se/upload?output=json",files={"files[]":open("kart.jpg","rb")}).json()["files"][0]["url"]
print("YENI FOTO URL",foto_url)
r = requests.post(f"https://graph.facebook.com/v21.0/{ig}/media", data={"image_url": foto_url, "caption": aciklama, "access_token": token})
print("IG KUTU", r.text)
kutu = r.json()["id"]
r = requests.post(f"https://graph.facebook.com/v21.0/{ig}/media_publish", data={"creation_id": kutu, "access_token": token})
print("IG PAYLASILDI", r.text)
