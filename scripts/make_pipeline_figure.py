import sys; sys.path.insert(0,"src")
import numpy as np, cv2, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from core import load_image, crop_image, compute_intensity_profile, detect_peaks
p="static/uploads/single_WhatsApp_Image_2025-12-02_at_22.05.59_f5d36f7a.jpg"
img=load_image(p); 
x,y,w,h=1140,640,740,700
crop=crop_image(img,x,y,w,h)
rot=np.rot90(crop)   # stripes run along y in this photo; rotate so the dispersion axis is horizontal
prof=compute_intensity_profile(rot,method="sum",smoothing=2.0)
peaks=detect_peaks(prof,prominence=0.02*float(np.ptp(prof)))
print("peaks",peaks)
pk=peaks[0] if isinstance(peaks,tuple) else peaks
fig,ax=plt.subplots(1,3,figsize=(15,4.6),gridspec_kw={"width_ratios":[1,1.6,2]})
ax[0].imshow(img); ax[0].add_patch(Rectangle((x,y),w,h,fill=False,ec="yellow",lw=2)); ax[0].set_title("1. Input photo + crop region"); ax[0].axis("off")
ax[1].imshow(rot); ax[1].set_title("2. Cropped band, rotated 90°"); ax[1].set_xlabel("Pixel position along dispersion axis")
ax[2].plot(prof,color="k"); ax[2].plot(pk,np.asarray(prof)[pk],"rv"); ax[2].set_title("3. Intensity profile and detected peaks"); ax[2].set_xlabel("Pixel position"); ax[2].set_ylabel("Summed intensity"); ax[2].grid(alpha=.3)
plt.tight_layout(); plt.savefig("docs/images/pipeline_example.png",dpi=130)
