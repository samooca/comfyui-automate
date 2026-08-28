from __future__ import annotations

import json
import mimetypes
import shutil
import time
import urllib.parse
import urllib.request
import uuid
from pathlib import Path

BASE = "http://127.0.0.1:8000"
ROOT = Path(r"C:\IA-LAB\comfyui-lab\projects\image-edit-studio\jobs\2026-08-26-display-v4-v001")
RUN = ROOT / "runs" / "full-model-suite-2026-08-26"
PROMPT = ("Replace only the large header panel of the retail display with the supplied artwork. "
          "Keep the stand, shelves, framing, camera angle, materials, lighting, and all surrounding pixels unchanged. "
          "Fit the artwork naturally to the panel perspective. Do not create new text, logos, signs, or watermarks.")

def req(path, payload=None, timeout=60):
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {"Content-Type": "application/json"} if data else {}
    r = urllib.request.Request(BASE + path, data=data, headers=headers)
    with urllib.request.urlopen(r, timeout=timeout) as x:
        return json.loads(x.read().decode())

def upload(path: Path, subfolder: str):
    b = "----studio" + uuid.uuid4().hex
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    body = b"".join([
        f"--{b}\r\nContent-Disposition: form-data; name=\"type\"\r\n\r\ninput\r\n".encode(),
        f"--{b}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n".encode(),
        f"--{b}\r\nContent-Disposition: form-data; name=\"subfolder\"\r\n\r\n{subfolder}\r\n".encode(),
        f"--{b}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"{path.name}\"\r\nContent-Type: {mime}\r\n\r\n".encode(),
        path.read_bytes(), f"\r\n--{b}--\r\n".encode()])
    r = urllib.request.Request(BASE + "/upload/image", data=body, headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    with urllib.request.urlopen(r, timeout=120) as x: out = json.loads(x.read().decode())
    return f"{out.get('subfolder','')}/{out['name']}".lstrip("/")

def link(node, slot): return [str(node), slot]

def qwen(model, lora=None):
    w={
      "1":{"class_type":"LoadImage","inputs":{"image":base_name}},
      "2":{"class_type":"LoadImage","inputs":{"image":art_name}},
      "3":{"class_type":"UNETLoader","inputs":{"unet_name":model,"weight_dtype":"default"}},
      "4":{"class_type":"CLIPLoader","inputs":{"clip_name":"qwen_2.5_vl_7b_fp8_scaled.safetensors","type":"qwen_image"}},
      "5":{"class_type":"VAELoader","inputs":{"vae_name":"qwen_image_vae.safetensors"}},
      "6":{"class_type":"ModelSamplingAuraFlow","inputs":{"model":link(3,0),"shift":3.1}},
      "7":{"class_type":"TextEncodeQwenImageEditPlus","inputs":{"clip":link(4,0),"vae":link(5,0),"image1":link(1,0),"image2":link(2,0),"prompt":PROMPT}},
      "8":{"class_type":"TextEncodeQwenImageEditPlus","inputs":{"clip":link(4,0),"vae":link(5,0),"image1":link(1,0),"image2":link(2,0),"prompt":""}},
      "9":{"class_type":"VAEEncode","inputs":{"pixels":link(1,0),"vae":link(5,0)}},
      "10":{"class_type":"KSampler","inputs":{"model":link(6,0),"positive":link(7,0),"negative":link(8,0),"latent_image":link(9,0),"seed":424242,"steps":4 if lora else 20,"cfg":1.0 if lora else 3.0,"sampler_name":"euler","scheduler":"simple","denoise":0.75}},
      "11":{"class_type":"VAEDecode","inputs":{"samples":link(10,0),"vae":link(5,0)}},
      "12":{"class_type":"SaveImage","inputs":{"images":link(11,0),"filename_prefix":"image-edit-studio/full-suite/qwen"}}
    }
    if lora:
      w["6"]={"class_type":"LoraLoaderModelOnly","inputs":{"model":link(3,0),"lora_name":lora,"strength_model":1.0}}
      w["10"]["inputs"]["model"]=link(6,0)
    return w

def flux(model, gguf=False, inpaint=True):
    loader="UnetLoaderGGUF" if gguf else "UNETLoader"
    li={"unet_name":model} if gguf else {"unet_name":model,"weight_dtype":"default"}
    w={
      "1":{"class_type":"LoadImage","inputs":{"image":base_name}},"2":{"class_type":"LoadImage","inputs":{"image":mask_name}},
      "3":{"class_type":loader,"inputs":li},"4":{"class_type":"DualCLIPLoader","inputs":{"clip_name1":"clip_l.safetensors","clip_name2":"t5xxl_fp8_e4m3fn_scaled.safetensors","type":"flux"}},
      "5":{"class_type":"VAELoader","inputs":{"vae_name":"ae.safetensors"}},"6":{"class_type":"CLIPTextEncode","inputs":{"clip":link(4,0),"text":PROMPT}},"7":{"class_type":"CLIPTextEncode","inputs":{"clip":link(4,0),"text":""}},
      "8":{"class_type":"InpaintModelConditioning","inputs":{"positive":link(6,0),"negative":link(7,0),"vae":link(5,0),"pixels":link(1,0),"mask":link(2,1),"noise_mask":True}},
      "9":{"class_type":"KSampler","inputs":{"model":link(3,0),"positive":link(8,0),"negative":link(8,1),"latent_image":link(8,2),"seed":424242,"steps":20,"cfg":1.0,"sampler_name":"euler","scheduler":"simple","denoise":1.0}},
      "10":{"class_type":"VAEDecode","inputs":{"samples":link(9,0),"vae":link(5,0)}},"11":{"class_type":"SaveImage","inputs":{"images":link(10,0),"filename_prefix":"image-edit-studio/full-suite/flux"}}}
    return w

def juggernaut():
    return {"1":{"class_type":"LoadImage","inputs":{"image":base_name}},"2":{"class_type":"LoadImage","inputs":{"image":mask_name}},"3":{"class_type":"CheckpointLoaderSimple","inputs":{"ckpt_name":"juggernautXL_versionXInpaint.safetensors"}},"4":{"class_type":"CLIPTextEncode","inputs":{"clip":link(3,1),"text":PROMPT}},"5":{"class_type":"CLIPTextEncode","inputs":{"clip":link(3,1),"text":""}},"6":{"class_type":"InpaintModelConditioning","inputs":{"positive":link(4,0),"negative":link(5,0),"vae":link(3,2),"pixels":link(1,0),"mask":link(2,1),"noise_mask":True}},"7":{"class_type":"KSampler","inputs":{"model":link(3,0),"positive":link(6,0),"negative":link(6,1),"latent_image":link(6,2),"seed":424242,"steps":20,"cfg":6.0,"sampler_name":"dpmpp_2m","scheduler":"karras","denoise":1.0}},"8":{"class_type":"VAEDecode","inputs":{"samples":link(7,0),"vae":link(3,2)}},"9":{"class_type":"SaveImage","inputs":{"images":link(8,0),"filename_prefix":"image-edit-studio/full-suite/juggernaut"}}}

def upscale(model):
    return {"1":{"class_type":"LoadImage","inputs":{"image":base_name}},"2":{"class_type":"UpscaleModelLoader","inputs":{"model_name":model}},"3":{"class_type":"ImageUpscaleWithModel","inputs":{"upscale_model":link(2,0),"image":link(1,0)}},"4":{"class_type":"SaveImage","inputs":{"images":link(3,0),"filename_prefix":"image-edit-studio/full-suite/upscale"}}}

def run(name, workflow):
    d=RUN/name; d.mkdir(parents=True, exist_ok=True); (d/"workflow-api.json").write_text(json.dumps(workflow,indent=2))
    record={"name":name,"started":time.time(),"status":"unknown"}
    try:
      queued=req("/prompt", {"prompt":workflow,"client_id":str(uuid.uuid4())}, 90); pid=queued["prompt_id"]; record["prompt_id"]=pid
      end=time.time()+1800
      while time.time()<end:
        h=req("/history/"+pid, timeout=60)
        if pid in h:
          record["history"]=h[pid]; break
        time.sleep(2)
      else: raise TimeoutError("timeout 1800s")
      outs=[]
      for node in record["history"].get("outputs",{}).values():
        for im in node.get("images",[]):
          q=urllib.parse.urlencode({"filename":im["filename"],"subfolder":im.get("subfolder",''),"type":im.get("type","output")})
          target=d/im["filename"]; target.write_bytes(urllib.request.urlopen(BASE+"/view?"+q,timeout=120).read()); outs.append(str(target))
      record["outputs"]=outs; record["status"]="success" if outs else "no_output"
      if record["status"]!="success": record["error"]=record["history"].get("status",{})
    except Exception as e: record["status"]="error"; record["error"]=repr(e)
    record["finished"]=time.time(); (d/"execution.json").write_text(json.dumps(record,indent=2,default=str)); return record

RUN.mkdir(parents=True,exist_ok=True)
base_name=upload(ROOT/"input"/"display-base.png", "image-edit-studio/full-suite")
art_name=upload(ROOT/"references"/"artwork-v4.png", "image-edit-studio/full-suite")
mask_name=upload(ROOT/"masks"/"display-panel-mask.png", "image-edit-studio/full-suite")
tests=[("qwen-2511",qwen("qwen_image_edit_2511_int8_convrot.safetensors","Qwen-Image-Edit-2511-Lightning-4steps-V1.0-bf16.safetensors")),("qwen-2509",qwen("qwen_image_edit_2509_fp8_e4m3fn.safetensors","Qwen-Image-Edit-2509-Lightning-4steps-V1.0-fp32.safetensors")),("flux-fill",flux("flux1-fill-dev-Q8_0.gguf",True)),("flux-kontext",flux("flux1-dev-kontext_fp8_scaled.safetensors")),("juggernaut-xl-inpaint",juggernaut()),("upscale-ultrasharp",upscale("4x-UltraSharp.pth")),("upscale-ultrasharp-v2",upscale("4x-UltraSharpV2.safetensors")),("flux2-klein-4b",flux("flux-2-klein-4b-fp8.safetensors")),("flux2-klein-9b",flux("flux-2-klein-9b-fp8.safetensors")),("qwen-controlnet",qwen("qwen_image_edit_2509_fp8_e4m3fn.safetensors"))]
results=[run(n,w) for n,w in tests]
(RUN/"summary.json").write_text(json.dumps(results,indent=2,default=str))
print(json.dumps([{k:r.get(k) for k in ('name','status','prompt_id','outputs','error')} for r in results],indent=2,default=str))
