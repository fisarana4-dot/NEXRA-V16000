from PIL import Image, ImageDraw
img=Image.new("RGB",(1080,1920),(13,17,23))
d=ImageDraw.Draw(img)
b=(56,189,248);d.rectangle([60,60,1020,1860],outline=b,width=6)
d.text((120,840),"SHA-256 VERIFIED",fill=(56,189,248))
d.text((120,910),"8 FILES LOCKED: OK",fill=(230,237,243))
img.save("data/render_jobs/card_2.png")
