from fastapi import APIRouter, UploadFile, File, Form, HTTPException
import requests
from tempfile import NamedTemporaryFile
from pathlib import Path
import colorsys
from PIL import Image, ImageFilter
from ..config import settings
from ..services.coreapi import call_core_photo2photo

router = APIRouter(prefix="/api/v1", tags=["photo"])

@router.post("/remove-background", include_in_schema=False)
def remove_background(
    image: UploadFile = File(...),
    prompt: str = Form(default=settings.prompt_default),
    userId: str = Form(default=settings.default_user_id),
    appId: str = Form(default=settings.default_app_id),
):
    try:
        with NamedTemporaryFile(delete=False) as tmp:
            tmp.write(image.file.read())
            tmp_path = tmp.name
        result = call_core_photo2photo(
            image_path=tmp_path,
            prompt=prompt,
            user_id=userId,
            app_id=appId,
            username=settings.coreapi_username,
            password=settings.coreapi_password,
            source_name=image.filename,
        )
        Path(tmp_path).unlink(missing_ok=True)
        url = result.get("url") or result.get("media_url")
        if not url:
            raise HTTPException(status_code=422, detail={"msg": "no result url", "raw": result})
        return {"detail": "success", "status": 200, "url": url}
    except requests.HTTPError as e:
        raise HTTPException(status_code=e.response.status_code, detail=e.response.text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def _sample_bg_color(im):
    w, h = im.size
    px = im.convert("RGB").load()
    s = 10
    acc = [0, 0, 0]
    cnt = 0
    for xs, ys in [(0,0),(w-s,0),(0,h-s),(w-s,h-s)]:
        for y in range(ys, ys+s):
            for x in range(xs, xs+s):
                r,g,b = px[x,y]
                acc[0]+=r; acc[1]+=g; acc[2]+=b; cnt+=1
    return (acc[0]//cnt, acc[1]//cnt, acc[2]//cnt)

def _mask_chroma(im, d_thresh, s_thresh=35, v_thresh=200):
    w,h = im.size
    bg_r,bg_g,bg_b = _sample_bg_color(im)
    rgb = im.convert("RGB").load()
    mask = Image.new("L", (w,h), 255)
    mpx = mask.load()
    for y in range(h):
        for x in range(w):
            r,g,b = rgb[x,y]
            dr = r-bg_r; dg = g-bg_g; db = b-bg_b
            dist = (dr*dr + dg*dg + db*db) ** 0.5
            h_, s_, v_ = colorsys.rgb_to_hsv(r/255.0, g/255.0, b/255.0)
            s_v = int(s_*255)
            v_v = int(v_*255)
            if dist <= d_thresh or (s_v <= s_thresh and v_v >= v_thresh):
                mpx[x,y] = 0
    mask = mask.filter(ImageFilter.MedianFilter(size=3)).filter(ImageFilter.GaussianBlur(radius=1.0))
    return mask

def _is_bg_green(r, g, b, ratio, tol):
    m = max(r, b)
    return g >= int(m * ratio) and (g - m) >= tol and g > 60

def _mask_green(im, ratio=1.2, tol=30):
    w,h = im.size
    rgba = im.convert("RGBA").load()
    mask = Image.new("L", (w,h), 255)
    mpx = mask.load()
    for y in range(h):
        for x in range(w):
            r,g,b,a = rgba[x,y]
            if _is_bg_green(r,g,b,ratio,tol):
                mpx[x,y] = 0
    mask = mask.filter(ImageFilter.MedianFilter(size=3)).filter(ImageFilter.GaussianBlur(radius=1.0))
    return mask

def _apply_mask_save(im, mask, out_path):
    im = im.convert("RGBA")
    im.putalpha(mask)
    im.save(out_path, format="PNG")
    return out_path

@router.post("/remove-background-pipeline", summary="Photo2Photo → green bg → local remove", description="Calls external Qwen photo2photo with fixed user/app to set solid green background, downloads result and removes green locally. Returns final PNG URL.")
def remove_background_pipeline(
    image: UploadFile = File(...),
    prompt: str = Form(default=settings.prompt_default),
):
    try:
        with NamedTemporaryFile(delete=False) as tmp:
            tmp.write(image.file.read())
            tmp_path = tmp.name
        result = call_core_photo2photo(
            image_path=tmp_path,
            prompt=prompt,
            user_id=settings.default_user_id,
            app_id=settings.default_app_id,
            username=settings.coreapi_username,
            password=settings.coreapi_password,
            source_name=image.filename,
        )
        Path(tmp_path).unlink(missing_ok=True)
        url = result.get("url") or result.get("media_url")
        if not url:
            raise HTTPException(status_code=422, detail={"msg": "no result url", "raw": result})
        r = requests.get(url, timeout=120)
        if r.status_code != 200:
            raise HTTPException(status_code=r.status_code, detail="download failed")
        with NamedTemporaryFile(delete=False, suffix=".png") as api_img:
            api_img.write(r.content)
            api_img_path = api_img.name
        im = Image.open(api_img_path)
        mask = _mask_green(im, ratio=1.2, tol=25)
        out_dir = Path(__file__).resolve().parents[2] / "static" / "results"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_name = f"final_{Path(image.filename).stem}.png"
        out_path = out_dir / out_name
        _apply_mask_save(im, mask, str(out_path))
        Path(api_img_path).unlink(missing_ok=True)
        return {"detail": "success", "status": 200, "url": f"/static/results/{out_name}"}
    except requests.HTTPError as e:
        raise HTTPException(status_code=e.response.status_code, detail=e.response.text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
