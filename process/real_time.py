from ultralytics import YOLO
import json
import numpy as np
import cv2
import sys
sys.path.append("../")
from utils.mid_point_rasterize import midPointCircleAlgoDraw


cap = cv2.VideoCapture(0)
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = cap.get(cv2.CAP_PROP_FPS) or 30.0
print(f"cam dims: {width}x{height}")

fourcc = cv2.VideoWriter_fourcc(*"mp4v")
test_vid_writer = cv2.VideoWriter("live_stream_test.mp4", fourcc, fps,(width, height))

# testing overlay
OVERLAY_PATH = "../data/bball_topdown_court_view.png"
overlay = cv2.imread(OVERLAY_PATH)
overlay_height, overlay_width = overlay.shape[0], overlay.shape[1]
print(f"overlay sizes: {overlay_width}x{overlay_height}")

division_factor = 2
# overlay_resize_width = int(abs(width-overlay_width)//division_factor)
# overlay_resize_height = int(abs(height-overlay_height)//division_factor)
overlay_resize_width = int(overlay_width//division_factor)
overlay_resize_height = int(overlay_height//division_factor)

print(f"overlay resizes: {overlay_resize_width}x{overlay_resize_height}")
overlay = cv2.resize(overlay, (overlay_resize_width, overlay_resize_height))


if not cap.isOpened():
    print("failed open camera")
    exit()
else:
    print("open camera successful")

model = YOLO("yolov8n-pose.pt")
objs = []
frame_idx = 0

while cap.isOpened():
    ret, new_frame = cap.read()
    if not ret:
        break
    new_frame = model.predict(new_frame)
    new_frame = new_frame[0].plot()
    roi = new_frame[0:overlay_resize_height, 0:overlay_resize_width]
    roi = overlay

    try:
        coords = new_frame[0].boxes.xywh.cpu().numpy()
        print(f"successful cords")
    except Exception:
        coords = np.empty((0, 4))
        print(f"no cords")

    if coords.shape[0] > 0:
        for coord in coords:
            x_center, y_center, w, h = coord
            new_pix_x = int((overlay_resize_width/width) * x_center)
            new_pix_y = int((overlay_resize_height/height) * y_center)

            points = midPointCircleAlgoDraw(new_pix_x, new_pix_y, 15)
            for point in points:
                x, y = point
                roi[y, x] = [255, 165, 0]
            
    new_frame[0:overlay_resize_height, 0:overlay_resize_width] = roi

    test_vid_writer.write(new_frame)
    cv2.imshow("Live record", new_frame)
    if cv2.waitKey(1) == ord('q'):
        break

    # for result in res:
    #     frame_idx+=1
    #     try:
    #         xywh = result.boxes.xywh.cpu().numpy()
    #         for coord in xywh:
    #             x, y, w, h = coord
    #             objs.append(
    #                 {
    #                     "frame_index":frame_idx,
    #                     "boxes_array": coord
    #                 }
    #         )
                
    #         print(f"res shape: {result.orig_shape}")
    #         print(f"potential coords?: {x}, {y}")

    #     except Exception:
    #         xywh = np.empty((0, 4))

    #     result[0:y, 0:x] = 0
    #     test_vid_writer.write(result)

        # result[0:xywh[0], 0:xywh[1]] = 0
        # result.show()
        # print(f"Detected {result.boxes.cpu().numpy()}")
# with open("test_real_time.json", "w") as file:
#     json.dumps(objs)

cap.release()
test_vid_writer.release()
cv2.destroyAllWindows()