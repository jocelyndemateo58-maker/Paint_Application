import tkinter as tk
from tkinter import colorchooser, filedialog, messagebox
from PIL import Image, ImageDraw, ImageTk


PALETTE_BG = "#F6F0FF"       
PALETTE_PANEL = "#E8D8FF"    
PALETTE_BUTTON = "#C8A8F5"   
PALETTE_HOVER = "#B185EB"    
PALETTE_ACTIVE = "#965FE0"   
TEXT_COLOR = "#2D194C"       
FONT_MAIN = ("Segoe UI", 10, "bold")

QUICK_COLORS = [
    ("Black", "black"),
    ("Red", "red"),
    ("Blue", "blue"),
    ("Green", "green"),
    ("Yellow", "yellow"),
    ("Purple", "purple"),
]

MAX_UNDO_STEPS = 40


CANVAS_WIDTH = 900
CANVAS_HEIGHT = 520

root = tk.Tk()
root.title("My Paint Application")
root.geometry("1000x720")
root.configure(bg=PALETTE_BG)


canvas_frame = tk.Frame(root, bg=PALETTE_BUTTON, padx=4, pady=4)
canvas_frame.pack(padx=20, pady=(12, 8))

canvas = tk.Canvas(
    canvas_frame,
    width=CANVAS_WIDTH,
    height=CANVAS_HEIGHT,
    bg="white",
    cursor="cross",
    highlightthickness=0,
)
canvas.pack()


image = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), "white")
draw = ImageDraw.Draw(image)
canvas_image = None


current_color = "black"
brush_size = 5
tool = "brush"
fill_shapes = False
stroke_snapshot_saved = False

start_x = start_y = None
last_x = last_y = None
preview_shape = None
undo_stack = []


def push_undo_snapshot():

    global undo_stack
    undo_stack.append(image.copy())
    if len(undo_stack) > MAX_UNDO_STEPS:
        undo_stack.pop(0)


def undo():
    
    global image, draw, preview_shape
    if not undo_stack:
        messagebox.showinfo("Undo", "Nothing left to undo.")
        return

    image = undo_stack.pop()
    draw = ImageDraw.Draw(image)
    preview_shape = None
    refresh_canvas()



def choose_color():
    
    global current_color, tool
    selected = colorchooser.askcolor(color=current_color, title="Choose a color")
    if selected[1] is not None:
        set_color(selected[1], switch_to_brush=True)


def set_color(color_hex, switch_to_brush=False):
    
    global current_color, tool
    current_color = color_hex
    if switch_to_brush and tool == "eraser":
        tool = "brush"
    
    fg_color = "white" if color_hex.lower() in ("black", "blue", "purple") else "black"
    color_button.config(bg=current_color, fg=fg_color, activebackground=current_color)


def set_tool(selected_tool):
   
    global tool
    tool = selected_tool


def toggle_fill():
    
    global fill_shapes
    fill_shapes = not fill_shapes
    if fill_shapes:
        fill_button.config(text="Fill: ON", bg=PALETTE_ACTIVE)
    else:
        fill_button.config(text="Fill: OFF", bg=PALETTE_BUTTON)


def change_brush_size(value):
    """Update the brush size using the slider (1 to 100)."""
    global brush_size
    brush_size = int(float(value))


def get_triangle_points(x1, y1, x2, y2):
   
    top_x = (x1 + x2) / 2
    top_y = y1
    bottom_left_x = x1
    bottom_right_x = x2
    bottom_y = y2
    return [top_x, top_y, bottom_right_x, bottom_y, bottom_left_x, bottom_y]



def start_drawing(event):
   
    global last_x, last_y, start_x, start_y, stroke_snapshot_saved
    last_x, last_y = event.x, event.y
    start_x, start_y = event.x, event.y
    stroke_snapshot_saved = False

    if tool in ("brush", "eraser"):
        push_undo_snapshot()
        stroke_snapshot_saved = True
        color = "white" if tool == "eraser" else current_color
        radius = brush_size / 2
        canvas.create_oval(
            event.x - radius,
            event.y - radius,
            event.x + radius,
            event.y + radius,
            fill=color,
            outline=color,
        )
        draw.ellipse(
            (event.x - radius, event.y - radius, event.x + radius, event.y + radius),
            fill=color,
            outline=color,
        )


def draw_motion(event):
    
    global last_x, last_y
    color = "white" if tool == "eraser" else current_color
    if tool in ("brush", "eraser"):
        canvas.create_line(
            last_x,
            last_y,
            event.x,
            event.y,
            fill=color,
            width=brush_size,
            capstyle=tk.ROUND,
            smooth=True,
        )
        draw.line(
            (last_x, last_y, event.x, event.y),
            fill=color,
            width=brush_size,
        )
        radius = brush_size / 2
        draw.ellipse(
            (event.x - radius, event.y - radius, event.x + radius, event.y + radius),
            fill=color,
            outline=color,
        )
        last_x, last_y = event.x, event.y
    else:
        preview_shape_drawing(event)



def preview_shape_drawing(event):
  
    global preview_shape
    if preview_shape is not None:
        canvas.delete(preview_shape)

    if tool == "line":
        preview_shape = canvas.create_line(
            start_x, start_y, event.x, event.y,
            fill=current_color, width=brush_size, capstyle=tk.ROUND
        )
    elif tool == "rectangle":
        fill_col = current_color if fill_shapes else ""
        preview_shape = canvas.create_rectangle(
            start_x, start_y, event.x, event.y,
            outline=current_color, fill=fill_col, width=brush_size
        )
    elif tool == "oval":
        fill_col = current_color if fill_shapes else ""
        preview_shape = canvas.create_oval(
            start_x, start_y, event.x, event.y,
            outline=current_color, fill=fill_col, width=brush_size
        )
    elif tool == "triangle":
        fill_col = current_color if fill_shapes else ""
        pts = get_triangle_points(start_x, start_y, event.x, event.y)
        preview_shape = canvas.create_polygon(
            pts, outline=current_color, fill=fill_col, width=brush_size
        )


def finish_drawing(event):
    
    global preview_shape, stroke_snapshot_saved
    if tool in ("line", "rectangle", "oval", "triangle"):
        push_undo_snapshot()
        fill_col = current_color if fill_shapes else None

        if tool == "line":
            draw.line(
                (start_x, start_y, event.x, event.y),
                fill=current_color,
                width=brush_size,
            )
        elif tool == "rectangle":
            draw.rectangle(
                (start_x, start_y, event.x, event.y),
                outline=current_color,
                fill=fill_col,
                width=brush_size,
            )
        elif tool == "oval":
            draw.ellipse(
                (start_x, start_y, event.x, event.y),
                outline=current_color,
                fill=fill_col,
                width=brush_size,
            )
        elif tool == "triangle":
            pts = get_triangle_points(start_x, start_y, event.x, event.y)
            draw.polygon(
                pts,
                outline=current_color,
                fill=fill_col,
                width=brush_size,
            )

        preview_shape = None
        refresh_canvas()

    stroke_snapshot_saved = False



def refresh_canvas():
    
    global canvas_image
    canvas.delete("all")
    canvas_image = ImageTk.PhotoImage(image)
    canvas.create_image(0, 0, anchor="nw", image=canvas_image)


def clear_canvas():
    
    confirm = messagebox.askyesno(
        "Confirm Clear",
        "Are you sure you want to clear the entire canvas?",
    )
    if not confirm:
        return

    global image, draw, preview_shape
    push_undo_snapshot()
    image = Image.new("RGB", (CANVAS_WIDTH, CANVAS_HEIGHT), "white")
    draw = ImageDraw.Draw(image)
    preview_shape = None
    refresh_canvas()



def open_image():
   
    global image, draw
    file_path = filedialog.askopenfilename(
        filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")]
    )
    if file_path:
        try:
            push_undo_snapshot()
            opened_image = Image.open(file_path).convert("RGB")
            opened_image = opened_image.resize((CANVAS_WIDTH, CANVAS_HEIGHT))
            image = opened_image
            draw = ImageDraw.Draw(image)
            refresh_canvas()
        except Exception as error:
            messagebox.showerror("Error", f"Could not open image:\n{error}")


def save_image():
  
    file_path = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[
            ("PNG Image", "*.png"),
            ("JPEG Image", "*.jpg"),
            ("Bitmap Image", "*.bmp"),
        ],
    )
    if file_path:
        try:
            image.save(file_path)
            messagebox.showinfo("Saved", "Your drawing has been saved!")
        except Exception as error:
            messagebox.showerror("Error", f"Could not save image:\n{error}")



def make_button(parent, text, command, bg=PALETTE_BUTTON, fg=TEXT_COLOR, width=None):
  
    btn = tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=PALETTE_HOVER,
        activeforeground=TEXT_COLOR,
        font=FONT_MAIN,
        relief="flat",
        padx=9,
        pady=4,
        cursor="hand2",
    )
    if width is not None:
        btn.config(width=width)
    return btn


toolbar_top = tk.Frame(root, bg=PALETTE_PANEL, padx=10, pady=6)
toolbar_top.pack(pady=(2, 3))

color_button = make_button(toolbar_top, "Choose Color", choose_color)
color_button.pack(side="left", padx=3)

make_button(toolbar_top, "Brush", lambda: set_tool("brush")).pack(side="left", padx=3)
make_button(toolbar_top, "Eraser", lambda: set_tool("eraser")).pack(side="left", padx=3)
make_button(toolbar_top, "Line", lambda: set_tool("line")).pack(side="left", padx=3)
make_button(toolbar_top, "Rectangle", lambda: set_tool("rectangle")).pack(side="left", padx=3)
make_button(toolbar_top, "Oval", lambda: set_tool("oval")).pack(side="left", padx=3)
make_button(toolbar_top, "Triangle", lambda: set_tool("triangle")).pack(side="left", padx=3)

fill_button = make_button(toolbar_top, "Fill: OFF", toggle_fill)
fill_button.pack(side="left", padx=3)

make_button(toolbar_top, "Undo", undo).pack(side="left", padx=3)
make_button(toolbar_top, "Clear", clear_canvas).pack(side="left", padx=3)
make_button(toolbar_top, "Open", open_image).pack(side="left", padx=3)
make_button(toolbar_top, "Save", save_image).pack(side="left", padx=3)

toolbar_bottom = tk.Frame(root, bg=PALETTE_PANEL, padx=10, pady=5)
toolbar_bottom.pack(pady=(0, 6))

tk.Label(
    toolbar_bottom,
    text="Quick Colors:",
    bg=PALETTE_PANEL,
    fg=TEXT_COLOR,
    font=FONT_MAIN,
).pack(side="left", padx=(0, 4))

for label, hex_val in QUICK_COLORS:
    text_fg = "white" if hex_val in ("black", "blue", "purple") else "black"
    swatch = tk.Button(
        toolbar_bottom,
        text=label,
        command=lambda c=hex_val: set_color(c, switch_to_brush=False),
        bg=hex_val,
        fg=text_fg,
        activebackground=hex_val,
        activeforeground=text_fg,
        font=("Segoe UI", 9, "bold"),
        relief="raised",
        bd=1,
        padx=7,
        pady=2,
        cursor="hand2",
    )
    swatch.pack(side="left", padx=2)

tk.Label(
    toolbar_bottom,
    text="Brush Size:",
    bg=PALETTE_PANEL,
    fg=TEXT_COLOR,
    font=FONT_MAIN,
).pack(side="left", padx=(14, 4))

size_slider = tk.Scale(
    toolbar_bottom,
    from_=1,
    to=100,
    orient="horizontal",
    command=change_brush_size,
    length=150,
    bg=PALETTE_PANEL,
    fg=TEXT_COLOR,
    troughcolor=PALETTE_BUTTON,
    highlightthickness=0,
)
size_slider.set(5)
size_slider.pack(side="left", padx=3)


canvas.bind("<Button-1>", start_drawing)
canvas.bind("<B1-Motion>", draw_motion)
canvas.bind("<ButtonRelease-1>", finish_drawing)

root.mainloop()