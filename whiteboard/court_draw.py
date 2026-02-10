import cv2
import pandas as pd

court = cv2.imread("../data/bball_topdown_court_view.png")

points = pd.read_json("./line_coordinates.json")

for value in points["line_points"]:
    for point in value:
        x, y = point
        court[abs(y), abs(x)] = [144, 238, 144]
    cv2.imshow("lines", court)
    cv2.waitKey(500)

# cv2.imshow("lines", court)
# cv2.waitKey(0)