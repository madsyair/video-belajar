import sys, glob
from PIL import Image, ImageDraw, ImageFont
fs = sorted(glob.glob(sys.argv[1] + "/f_*.png")); cols = int(sys.argv[3]) if len(sys.argv) > 3 else 5
w, h = 360, 640; rows = (len(fs) + cols - 1) // cols
sheet = Image.new("RGB", (cols * w, rows * (h + 30)), (60, 60, 60)); d = ImageDraw.Draw(sheet)
f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
for i, p in enumerate(fs):
    im = Image.open(p).resize((w, h)); x, y = (i % cols) * w, (i // cols) * (h + 30)
    sheet.paste(im, (x, y + 30)); d.text((x + 8, y + 4), p.split("f_")[1][:-4] + " s", font=f, fill=(255, 255, 0))
    # garis zona aman
    d.rectangle([x, y + 30 + 250 * h // 1920, x + w * 930 // 1080, y + 30 + 1470 * h // 1920], outline=(255, 0, 0))
sheet.save(sys.argv[2])
