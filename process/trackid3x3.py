import json
import numpy as np
import cv2
from ultralytics import YOLO
from utils.mid_point_rasterize import midPointCircleAlgoDraw

# "C:\Users\korra\Documents\random\yc\playvision\data\trackid3x3_indoor\Indoor\raw\basket_S6T5_post.mp4"
# INPUT_PATH = "../data/trackid3x3_indoor/Indoor/raw/basket_S2T7_pre.mp4"
INPUT_PATH = "../data/trackid3x3_indoor/Indoor/raw/basket_S6T5_post.mp4"
# OUTPUT_PATH = "output.mp4"
OUTPUT_PATH = "s6t5_post.mp4"
CENTER_POS_PATH = "center_pos.json"
OVERLAY_PATH = "../data/bball_topdown_court_view.png"

cap = cv2.VideoCapture(INPUT_PATH)
if not cap.isOpened():
    raise SystemExit(f"ERROR: cannot open video {INPUT_PATH}")

fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
print(f"Input: {INPUT_PATH}  FPS: {fps}  Size: {width}x{height}")

fourcc = cv2.VideoWriter_fourcc(*"mp4v")
writer = cv2.VideoWriter(OUTPUT_PATH, fourcc, float(fps), (width, height))
if not writer.isOpened():
    print("WARNING: VideoWriter failed to open; output may not be saved.")

overlay = cv2.imread(OVERLAY_PATH)
print(f"overlay: {overlay.shape}")
overlay_height, overlay_width = overlay.shape[0], overlay.shape[1]

print(f"wxh for ovleray: {overlay_width}x{overlay_height}")

division_factor = 1.5
overlay_resize_width = int((width-overlay_width)//division_factor)
overlay_resize_height = int((height-overlay_height)//division_factor)

model = YOLO("yolov8n-pose.pt")

all_coords = []
frame_index = 0

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_index += 1

        results = model.predict(frame, save=False)

        coords = []
        try:
            coords = results[0].boxes.xywh.cpu().numpy()
        except Exception:
            coords = np.empty((0, 4))
            print("no coords bru")

        annotated = results[0].plot()

        if annotated.dtype != np.uint8:
            annotated = (annotated * 255).astype(np.uint8)
            print("dtype changed")

        # if annotated.shape[2] == 3:
        #     annotated = cv2.cvtColor(annotated, cv2.COLOR_RGB2BGR)
        #     print("color changed")

        if (annotated.shape[1], annotated.shape[0]) != (width, height):
            annotated = cv2.resize(annotated, (width, height))
            print("shape resized")

        overlay = cv2.resize(overlay, (overlay_resize_width, overlay_resize_height))
        x_offset, y_offset = 0, 0
        roi = annotated[y_offset:overlay_resize_height, x_offset:overlay_resize_width]

        kernel=3
        roi = overlay
        roi = cv2.GaussianBlur(roi, (kernel, kernel), 0)


        if coords.shape[0] > 0:
            for coord in coords:
                x_center, y_center, w_box, h_box = coord
                # from given (x_center, y_center) on (422, 240) => (1280, 720) move coords into their relative position on this map
                new_pix_x = int((overlay_resize_width/width) * x_center)
                new_pix_y = int((overlay_resize_height/height) * y_center)

                points = midPointCircleAlgoDraw(new_pix_x, new_pix_y, 10)
                for point in points:
                    x, y = point
                    print(f"point val type hsityt: {x},{y}")
                    roi[y, x] = [255, 165, 0]

                all_coords.append({
                    "frame": frame_index,
                    "x_center": float(x_center),
                    "y_center": float(y_center),
                    "box_w": float(w_box),
                    "box_h": float(h_box)
                })

        annotated[y_offset:overlay_resize_height, x_offset:overlay_resize_width] = roi
        
        # cv2.imshow("buh", annotated)
        # cv2.waitKey(0)

        if writer.isOpened():
            writer.write(annotated)

finally:
    try:
        with open(CENTER_POS_PATH, "w") as f:
            json.dump(all_coords, f)
        print(f"Saved centers to {CENTER_POS_PATH} ({len(all_coords)} entries)")
    except Exception as e:
        print(f"Failed saving centers: {e}")

    writer.release()
    cap.release()
    cv2.destroyAllWindows()
    print(f"Finished. Output written to {OUTPUT_PATH} (if writer opened).")