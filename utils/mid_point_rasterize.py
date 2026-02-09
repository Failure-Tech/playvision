def midPointCircleAlgoDraw(x_centre: int, y_centre: int, r: int) -> list:
    x = r
    y = 0
    P = 1-r
    arr = []

    print(f"({x+x_centre}), ({y+y_centre})")

    def addPoint(x, y):
        arr.extend([[x + x_centre, y + y_centre], [-x + x_centre, y + y_centre], [x + x_centre, -y + y_centre], [-x + x_centre, -y + y_centre]])
        if x!=y:
            arr.extend([[y + x_centre, x + y_centre], [-y + x_centre, x + y_centre], [y + x_centre, -x + y_centre], [-y + x_centre, -x + y_centre]])

    addPoint(x, y)

    while x>y:
        y += 1

        if P <= 0:
            P = P + 2*y + 1
        else:
            x-=1
            P = P + 2*y - 2*x +1
        
        if (x<y):
            break

        addPoint(x, y)
    
    return arr