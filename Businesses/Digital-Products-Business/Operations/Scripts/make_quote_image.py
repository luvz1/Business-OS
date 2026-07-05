"""Generate a simple social media quote image."""
from PIL import Image, ImageDraw
import os

OUTPUT = r"C:\Users\tnduk\Business-OS\Businesses\Digital-Products-Business\quote-1.png"

img = Image.new("RGB", (600, 600), color=(10, 14, 26))
draw = ImageDraw.Draw(img)

draw.text((40, 140), "Your anxiety is not a sign", fill=(16, 185, 129), font_size=32)
draw.text((40, 185), "that something is wrong", fill=(16, 185, 129), font_size=32)
draw.text((40, 230), "with you.", fill=(16, 185, 129), font_size=32)

draw.text((40, 310), "Its a sign that your nervous", fill=(255, 255, 255), font_size=24)
draw.text((40, 345), "system has been protecting", fill=(255, 255, 255), font_size=24)
draw.text((40, 380), "you for too long.", fill=(255, 255, 255), font_size=24)

draw.text((40, 460), "You can change it.", fill=(148, 163, 184), font_size=20)
draw.text((40, 490), "Not by fighting it.", fill=(148, 163, 184), font_size=20)
draw.text((40, 520), "By retraining it.", fill=(148, 163, 184), font_size=20)

draw.text((340, 555), "- The Calm Mind Blueprint", fill=(75, 85, 99), font_size=14)

img.save(OUTPUT)
size = os.path.getsize(OUTPUT)
print(f"Saved image: {size} bytes")
