from PIL import Image, ImageDraw
img=Image.new("RGB",(1080,1920),(13,17,23))
d=ImageDraw.Draw(img)
d.rectangle([60,60,1020,1860],outline=(212,175,55),width=6)
d.text((120,860),"NEXRA V16000",fill=(212,175,55))
d.text((120,930),"HASH: 3bf3d78f52ca",fill=(230,237,243))
img.save("data/render_jobs/card_1.png")
