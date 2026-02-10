import tkinter as tk
import json

canvas_width, canvas_height = 200, 200

root = tk.Tk()
canvas = tk.Canvas(root, width=canvas_width, height=canvas_height, background="white")
root.title("Testing DRwaing")
canvas.pack(expand = True, fill = "both")

global_line = []
line_points = []
line_id = None
global_line_id = 0

def draw_line(event: tk.EventType):
    global line_id
    line_points.extend([[event.x, event.y]])
    # global_line.append(line_points)
    # print(f"LINE POINTS: {line_points}")
    if line_id is not None:
        # print(f"Line_id: {line_id}")
        canvas.delete(line_id)
    line_id = canvas.create_line(line_points)

def set_start(event: tk.EventType):
    # print(f"EVENTS: {event.x}, {event.y}")
    line_points.extend([[event.x, event.y]])

def end_line(event: tk.EventType):
    global line_id
    global global_line_id

    global_line_id += 1
    print(f"Line ended")
    print(f"LIne pionts: {line_points}")

    appended = line_points.copy()
    global_line.append({
        "line_id": global_line_id,
        "line_points": appended
    })
    

    # global_line.append(appended)
    del(appended)

    line_points.clear()
    line_id = None

def pixel(event: tk.EventType):
    x1, y1 = (event.x-1), (event.y-1)
    x2, y2 = (event.x+1), (event.y+1)

    canvas.create_line(x1, y1, x2, y2, fill="#476042")
    print(event.x, event.y)

canvas.bind('<Button-1>', set_start)
canvas.bind('<B1-Motion>', draw_line)
# canvas.bind("<B1-Motion>", pixel)
canvas.bind('<ButtonRelease-1>', end_line)

# canvas.bind("<B1-Motion>", pixel)
message = tk.Label(root, text="Press and Drag Mouse")
# message = tk.Label("Press and Drag Mouse")
message.pack(side="top")

root.mainloop()
with open("line_coordinates.json", "w", encoding="utf-8") as file:
    json.dump(global_line, file, ensure_ascii=False, indent=4)

# 1280x720 (draw coordinates on ts)