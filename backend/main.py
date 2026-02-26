from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import cv2
import numpy as np
import base64
import os
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models
from torchvision import transforms
from PIL import Image
import io

app = FastAPI(title="PALMO Local Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── MobileNetV2 + UNet Model ─────────────────────────────────────────────────
class MobileNetV2_UNet(nn.Module):
    def __init__(self, num_classes=1):
        super(MobileNetV2_UNet, self).__init__()
        mobilenet = models.mobilenet_v2(weights=None)
        features = mobilenet.features
        self.enc0 = features[0:2]
        self.enc1 = features[2:4]
        self.enc2 = features[4:7]
        self.enc3 = features[7:14]
        self.enc4 = features[14:]

        self.up4 = nn.ConvTranspose2d(1280, 96, kernel_size=4, stride=2, padding=1)
        self.dec4 = self._block(96 * 2, 96)
        self.up3 = nn.ConvTranspose2d(96, 32, kernel_size=4, stride=2, padding=1)
        self.dec3 = self._block(32 * 2, 32)
        self.up2 = nn.ConvTranspose2d(32, 24, kernel_size=4, stride=2, padding=1)
        self.dec2 = self._block(24 * 2, 24)
        self.up1 = nn.ConvTranspose2d(24, 16, kernel_size=4, stride=2, padding=1)
        self.dec1 = self._block(16 * 2, 16)
        self.up0 = nn.ConvTranspose2d(16, 16, kernel_size=4, stride=2, padding=1)
        self.final = nn.Conv2d(16, num_classes, kernel_size=1)

    def _block(self, in_channels, out_channels):
        return nn.Sequential(
            nn.Conv2d(in_channels, out_channels, kernel_size=3, padding=1),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_channels, out_channels, kernel_size=3, padding=1),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True)
        )

    def forward(self, x):
        x0 = self.enc0(x)
        x1 = self.enc1(x0)
        x2 = self.enc2(x1)
        x3 = self.enc3(x2)
        x4 = self.enc4(x3)

        d4 = self.up4(x4)
        d4 = F.pad(d4, [0, x3.size(3) - d4.size(3), 0, x3.size(2) - d4.size(2)])
        d4 = self.dec4(torch.cat([d4, x3], dim=1))

        d3 = self.up3(d4)
        d3 = F.pad(d3, [0, x2.size(3) - d3.size(3), 0, x2.size(2) - d3.size(2)])
        d3 = self.dec3(torch.cat([d3, x2], dim=1))

        d2 = self.up2(d3)
        d2 = F.pad(d2, [0, x1.size(3) - d2.size(3), 0, x1.size(2) - d2.size(2)])
        d2 = self.dec2(torch.cat([d2, x1], dim=1))

        d1 = self.up1(d2)
        d1 = F.pad(d1, [0, x0.size(3) - d1.size(3), 0, x0.size(2) - d1.size(2)])
        d1 = self.dec1(torch.cat([d1, x0], dim=1))

        d0 = self.up0(d1)
        return torch.sigmoid(self.final(d0))

# ─── Load model at startup ────────────────────────────────────────────────────
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
MODEL = None
MODEL_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
    'models', 'mobilenetv2_unet.pth'
)

def load_model():
    global MODEL
    if os.path.exists(MODEL_PATH):
        MODEL = MobileNetV2_UNet().to(DEVICE)
        MODEL.load_state_dict(torch.load(MODEL_PATH, map_location=DEVICE))
        MODEL.eval()
        print(f"[PALMO] Model loaded from {MODEL_PATH}")
    else:
        print(f"[PALMO] WARNING: No model weights found at {MODEL_PATH}. Using OpenCV fallback.")

load_model()

TRANSFORM = transforms.Compose([
    transforms.Resize((256, 256)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# ─── API Endpoints ─────────────────────────────────────────────────────────────
@app.get("/")
def read_root():
    model_status = "ML model loaded" if MODEL is not None else "OpenCV fallback mode"
    return {"status": "PALMO Backend API is running", "model": model_status}


def run_ml_segmentation(pil_img: Image.Image, original_bgr: np.ndarray) -> tuple:
    """Run MobileNetV2 UNet segmentation.
    Output: black background with bright green (#00FF00) filled blobs
    matching the ground-truth mask style."""
    orig_h, orig_w = original_bgr.shape[:2]

    tensor = TRANSFORM(pil_img).unsqueeze(0).to(DEVICE)
    with torch.no_grad():
        output = MODEL(tensor)

    # Raw probability map → binary mask → resize to original resolution
    mask = output.squeeze().cpu().numpy()
    mask_binary = (mask > 0.5).astype(np.uint8)
    mask_resized = cv2.resize(mask_binary, (orig_w, orig_h), interpolation=cv2.INTER_NEAREST)

    # ── Ground-truth style output: black canvas + bright green blobs ──────────
    seg_canvas = np.zeros((orig_h, orig_w, 3), dtype=np.uint8)  # pure black
    seg_canvas[mask_resized == 1] = [0, 255, 0]                 # bright green (BGR)

    # Find contours and fill each segmented region solidly
    contours, _ = cv2.findContours(mask_resized, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(seg_canvas, contours, -1, (0, 255, 0), thickness=cv2.FILLED)

    # Collect detections metadata
    detections = []
    for cnt in contours:
        area = cv2.contourArea(cnt)
        if area < 20:
            continue
        M = cv2.moments(cnt)
        if M['m00'] != 0:
            cx, cy = int(M['m10'] / M['m00']), int(M['m01'] / M['m00'])
            label = "Boulder" if area < 800 else "Feature"
            detections.append({"type": label.lower(), "x": cx, "y": cy, "area": int(area)})

    _, buffer = cv2.imencode('.png', seg_canvas)
    encoded = base64.b64encode(buffer).decode('utf-8')

    n = len(detections)
    boulders = sum(1 for d in detections if d["type"] == "boulder")
    features  = sum(1 for d in detections if d["type"] == "feature")
    summary = (
        f"[MobileNetV2-UNet Segmentation]\n"
        f"Model: MobileNetV2 encoder + UNet decoder\n"
        f"Segmented {n} region(s)  ·  Boulders: {boulders}  ·  Larger Features: {features}\n"
        f"Output: binary mask  (black background, bright-green detected regions)"
    )

    return f"data:image/png;base64,{encoded}", summary, detections


def run_opencv_fallback(img_bgr: np.ndarray) -> tuple[str, str, list]:
    """Fallback: OpenCV crater + landslide detection when no model is loaded."""
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    detections = []

    circles = cv2.HoughCircles(gray, cv2.HOUGH_GRADIENT, dp=1.2, minDist=30,
                                param1=50, param2=30, minRadius=5, maxRadius=100)
    if circles is not None:
        circles = np.round(circles[0, :]).astype("int")
        for (x, y, r) in circles:
            detections.append({"type": "crater", "x": int(x), "y": int(y), "radius": int(r)})
            cv2.circle(img_bgr, (x, y), r, (0, 255, 0), 2)

    _, buffer = cv2.imencode('.jpg', img_bgr)
    encoded = base64.b64encode(buffer).decode('utf-8')
    summary = f"[OpenCV Fallback] Detected {len(detections)} craters via HoughCircles."
    return f"data:image/jpeg;base64,{encoded}", summary, detections


@app.post("/analyze")
async def analyze_image(file: UploadFile = File(...)):
    contents = await file.read()
    pil_img = Image.open(io.BytesIO(contents)).convert("RGB")
    nparr = np.frombuffer(contents, np.uint8)
    img_bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if img_bgr is None:
        return {"error": "Invalid image data"}

    if MODEL is not None:
        annotated_image, ai_summary, detections = run_ml_segmentation(pil_img, img_bgr)
    else:
        annotated_image, ai_summary, detections = run_opencv_fallback(img_bgr)

    return {
        "status": "success",
        "detections": detections,
        "ai_summary": ai_summary,
        "annotated_image": annotated_image
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
