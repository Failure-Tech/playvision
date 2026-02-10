import cv2

INPUT_PATH = "./test.png"
path = "../data/bball_topdown_court_view.png"

frame = cv2.imread(INPUT_PATH)
frame_height, frame_width = frame.shape[:2]
print(f"Origninal sizes: {frame_width}x{frame_height}")

img = cv2.imread(path)

overlay_height, overlay_width = img.shape[:2]

height = int((frame_height - overlay_height)//1.5)
width = int((frame_width-overlay_width)//1.5)
print(f"wxh: {width}x{height}")

img = cv2.resize(img, (width, height))
cv2.imshow("type", img)
cv2.waitKey(0)

# print(f"shape: {img.shape}")
roi = frame[:height, :width]
roi = img
kernel = 3
roi = cv2.GaussianBlur(roi, (kernel, kernel), 0)
frame[0: height, 0: width] = roi
# cv2.imwrite("new_test.png", frame)