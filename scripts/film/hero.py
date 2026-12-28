"""Films the opening loop, then encodes it to renders/hero.webp."""
import subprocess
from plate import *
e,az,el=dawn();N=112
f=film(e,az,el,"h",1280,536,.87,.665,2.2,.40,8.,N,0,N)
f.tofile("hero.rgb")
cv2.imwrite("renders/hero-still.jpg",f[0][...,::-1],[1,90])
subprocess.run("ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1280x536 -r 14 -i hero.rgb -c:v libwebp_anim -q:v 68 -compression_level 4 -loop 0 renders/hero.webp".split(),check=True)
os.remove("hero.rgb")
