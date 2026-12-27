import os,io,json,time,random,html,textwrap,subprocess,urllib.request,urllib.parse,urllib.error
from PIL import Image,ImageDraw,ImageFont
H={"User-Agent":"Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Mobile Safari/537.36","Accept-Language":"tr-TR,tr;q=0.9"}
def cek(url):
    return urllib.request.urlopen(urllib.request.Request(url,headers=H),timeout=25).read()
# 1) SADECE TRENDYOL - cok kategori tara
ARAMALAR=["airfryer","robot supurge","kablosuz kulaklik","akilli saat","elektrikli supurge","kahve makinesi","sac kurutma makinesi","tencere seti","yorgan","nevresim takimi","spor ayakkabi","sirt cantasi","oyuncak","bebek arabasi","parfum","gunes kremi","matkap","led ampul","powerbank","telefon kilifi","mutfak robotu","blender","utu","klima","monitor","oyuncu koltugu","camasir sepeti","havlu","bornoz","tava"]
urunler={};gorulen=set()
for q in ARAMALAR:
    for sayfa in (1,2):
        url="https://www.trendyol.com/sr?"+urllib.parse.urlencode({"q":q,"pi":sayfa});url="https://apigw.trendyol.com/discovery-web-searchgw-service/v2/api/infinite-scroll/sr?"+urllib.parse.urlencode({"q":q,"pi":sayfa,"culture":"tr-TR","userGenderId":1,"pId":0,"scoringAlgorithmId":2,"categoryRelevancyEnabled":False,"isLegalRequirementConfirmed":False,"searchStrategyType":"DEFAULT","productStampType":"TypeA","fixSlotProductAdsIncluded":True});url="https://api.allorigins.win/raw?url="+urllib.parse.quote(url,safe="")
        try:
            sayfa_html=cek(url).decode("utf-8","ignore");liste=[]
            for anahtar in ('"products":','"productList":'):
                i=sayfa_html.find(anahtar)
                while i>=0 and not liste:
                    try:
                        aday,_=json.JSONDecoder().raw_decode(sayfa_html[i+len(anahtar):].lstrip())
                        if isinstance(aday,list) and aday and isinstance(aday[0],dict):liste=aday
                    except Exception:pass
                    i=sayfa_html.find(anahtar,i+1)
            print("SAYFA",q,sayfa,"URUN",len(liste))
        except Exception as e:
            print("TRENDYOL HATA",q,e);continue
        for p in liste:
            try:
                fiyat=p.get("price") or {}
                yeni=float(fiyat.get("discountedPrice") or fiyat.get("sellingPrice") or 0)
                eski=float(fiyat.get("originalPrice") or fiyat.get("marketPrice") or 0)
                if yeni<=0 or eski<=yeni:continue
                yuzde=int(round((1-yeni/eski)*100))
                if yuzde<25 or yuzde>80:continue
                ad=''.join(c for c in (p.get("name") or "") if ord(c)<10000).strip()
                marka=(p.get("brand") or {}).get("name","") if isinstance(p.get("brand"),dict) else str(p.get("brand") or "")
                if marka and marka.lower() not in ad.lower():ad=marka+" "+ad
                if not ad or any(k in ad.lower() for k in ["kupon","sepette","kod ile","kampanya"]):continue
                resim=p.get("imageUrl") or (p.get("images") or [""])[0]
                if resim and resim.startswith("//"):resim="https:"+resim
                if resim and "cdn.dsmcdn.com" in resim and "/mnresize/" not in resim:
                    resim=resim.replace("cdn.dsmcdn.com/","cdn.dsmcdn.com/mnresize/1200/1200/")
                link=p.get("url") or ""
                if link.startswith("/"):link="https://www.trendyol.com"+link
                anahtar=str(p.get("id") or link or ad.lower()[:60])
                if anahtar in gorulen or not resim or "trendyol.com" not in link:continue
                gorulen.add(anahtar)
                urunler[anahtar]={"ad":ad[:120],"yeni":yeni,"eski":eski,"yuzde":yuzde,"img":resim,"link":link}
            except Exception:
                continue
    print("TARANDI",q,"TOPLAM",len(urunler))
temiz=sorted(urunler.values(),key=lambda x:-x["yuzde"])
print("TOPLAM INDIRIMLI",len(temiz))
if not temiz:raise SystemExit("Trendyol urun bulunamadi")
# 2) TEKRAR KONTROL - son 50 paylasimda varsa ele
token=os.environ["FB_PAGE_TOKEN"];ig=os.environ["IG_USER_ID"]
try:
    u="https://graph.facebook.com/v21.0/"+ig+"/media?fields=caption&limit=50&access_token="+urllib.parse.quote(token)
    eski_cap=" ".join((x.get("caption") or "") for x in json.loads(cek(u)).get("data",[]))
    kalan=[x for x in temiz if x["ad"][:45] not in eski_cap]
    if kalan:temiz=kalan
    print("TEKRAR SONRASI",len(temiz))
except Exception as e:
    print("TEKRAR HATA",e)
u=random.choice(temiz[:40]);print("SECILEN",u)
# 3) KART
W,Hh=1080,1920
kart=Image.new("RGB",(W,Hh),(255,255,255));d=ImageDraw.Draw(kart)
def font(s,b=True):
    yol="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if b else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(yol,s)
d.rectangle([0,0,W,220],fill=(255,122,0))
d.text((230,125),"INDIRIM AVCISI",fill=(255,255,255),font=font(72))
try:
    foto=Image.open(io.BytesIO(cek(u["img"]))).convert("RGB")
    foto.thumbnail((980,980))
    zemin=Image.new("RGB",(980,980),(255,255,255))
    zemin.paste(foto,((980-foto.width)//2,(980-foto.height)//2))
    kart.paste(zemin,(50,220))
except Exception as e:
    print("FOTO HATA",e)
y=1230
for satir in textwrap.wrap(u["ad"],28)[:2]:
    d.text((50,y),satir,fill=(0,0,0),font=font(52));y+=68
d.text((50,y+20),f"{u['eski']:,.2f} TL yerine %{u['yuzde']} indirimle",fill=(180,180,180),font=font(44,False))
d.text((50,y+95),f"{u['yeni']:,.2f} TL",fill=(255,122,0),font=font(96))
d.rectangle([0,Hh-320,W,Hh],fill=(255,122,0))
d.text((45,Hh-290),"Link profilde",fill=(255,255,255),font=font(60))
kart.save("kart.jpg");print("KAYDEDILDI")
# 4) REELS
subprocess.run(["ffmpeg","-y","-i","kart.jpg","-i","muzik_x5f_hos.wav","-c:a","aac","-shortest","-vf","scale=2160:3840,zoompan=z='min(zoom+0.015,1.02)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=175:s=1080x1920:fps=25","-c:v","libx264","-pix_fmt","yuv420p","reels.mp4"],check=True)
print("REELS HAZIR")
# 5) INSTAGRAM
cap=u["ad"]+"\n"+f"{u['eski']:,.2f} TL yerine {u['yeni']:,.2f} TL\n"+"Vitrin: https://indirimavcisi.github.io"+"\n#indirim #firsat #kampanya #trendyol"
def post(yol,veri):
    veri["access_token"]=token
    r=urllib.request.Request("https://graph.facebook.com/v21.0/"+yol,data=urllib.parse.urlencode(veri).encode())
    try:
        return json.load(urllib.request.urlopen(r))
    except urllib.error.HTTPError as e:
        print("IG HATA",e.read().decode());raise
def get(yol):
    r=urllib.request.Request("https://graph.facebook.com/v21.0/"+yol+"?fields=status_code&access_token="+token)
    return json.load(urllib.request.urlopen(r))
c=post(ig+"/media",{"media_type":"REELS","upload_type":"resumable","caption":cap,"share_to_feed":"true"})
print("CONTAINER",c)
v=open("reels.mp4","rb").read()
r=urllib.request.Request(c["uri"],data=v,method="POST",headers={"Authorization":"OAuth "+token,"offset":"0","file_size":str(len(v))})
print("UPLOAD",urllib.request.urlopen(r).read())
for i in range(30):
    time.sleep(10);s=get(c["id"]);print("DURUM",s)
    if s.get("status_code")=="FINISHED":break
p=post(ig+"/media_publish",{"creation_id":c["id"]});print("PAYLASILDI",p)
try:
    print("YORUM",post(p["id"]+"/comments",{"message":"Vitrin: https://indirimavcisi.github.io"}))
except Exception as e:
    print("YORUM HATA",e)
# 6) VITRIN LISTESI
os.makedirs("docs",exist_ok=True)
eski_liste=[]
if os.path.exists("docs/urunler2.json"):
    try:eski_liste=json.load(open("docs/urunler2.json",encoding="utf-8"))
    except Exception:eski_liste=[]
gor=set();liste=[]
for x in [u]+temiz:
    k=x["ad"].lower()[:45]
    if k in gor:continue
    gor.add(k);liste.append(x)
liste=liste[:100]
json.dump(liste,open("docs/urunler2.json","w",encoding="utf-8"),ensure_ascii=False)
print("VITRIN",len(liste))
