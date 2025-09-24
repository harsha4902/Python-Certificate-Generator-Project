import tkinter as tk
from tkinter import filedialog, colorchooser, messagebox
from PIL import Image, ImageDraw, ImageFont, ImageTk
import pandas as pd
import os
import time

def open_image():
    file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg;*.bmp;*.gif")])
    if file_path:
        global image_path
        image_path = file_path
        certificate_image = Image.open(image_path)
        display_image(certificate_image)

def open_excel():
    file_path = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx;*.xls")])
    if file_path:
        global excel_path, names_df
        excel_path = file_path
        names_df = pd.read_excel(excel_path)
        display_names_list()

def display_names_list():
    names_list.delete(0, tk.END)
    if names_df is not None:
        for index, row in names_df.iterrows():
            names_list.insert(tk.END, f"{row['names']}")

def display_image(image):
    global canvas, img
    img = image.resize((400, 300), Image.LANCZOS)
    photo = ImageTk.PhotoImage(img)
    canvas.create_image(0, 0, anchor=tk.NW, image=photo)
    canvas.image = photo

def add_name_to_certificate(certificate_image, name, x_pos, y_pos, font_style, font_size, name_color):
    draw = ImageDraw.Draw(certificate_image)
    try:
        font = ImageFont.truetype(font_style, font_size)
    except Exception:
        messagebox.showerror("Error", "Invalid font or font size.")
        return

    # Handle Pillow version differences
    if hasattr(font, "getbbox"):  # Pillow ≥10.0
        bbox = font.getbbox(name)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]
    else:  # Pillow <10.0
        text_width, text_height = font.getsize(name)

    x_pos -= text_width // 2
    y_pos -= text_height // 2
    draw.text((x_pos, y_pos), name, fill=name_color, font=font)

def choose_color():
    color_code = colorchooser.askcolor(title="Choose Color")
    if color_code[1] is not None:
        color_var.set(color_code[1])

def preview_certificate():
    if not image_path or not excel_path:
        return

    selected_name = names_list.get(tk.ACTIVE)
    if not selected_name:
        messagebox.showerror("Error", "Please select a name from the list.")
        return

    certificate_image = Image.open(image_path)
    x_pos = int(x_pos_var.get())
    y_pos = int(y_pos_var.get())
    font_size = int(font_size_var.get())
    add_name_to_certificate(certificate_image, selected_name, x_pos, y_pos,
                            font_style_var.get(), font_size, color_var.get())

    display_image(certificate_image)

def print_certificates():
    if not image_path or not excel_path:
        return

    folder_name = os.path.splitext(os.path.basename(excel_path))[0]
    if not os.path.exists(folder_name):
        os.makedirs(folder_name)

    progress_text.delete(1.0, tk.END)
    progress_text.insert(tk.END, "Printing certificates...\n")
    root.update()

    start_time = time.time()
    total_images_saved = 0

    for idx, (_, row) in enumerate(names_df.iterrows(), 1):
        name = row["names"]
        certificate_image = Image.open(image_path)
        add_name_to_certificate(certificate_image, name, int(x_pos_var.get()), int(y_pos_var.get()), 
                                font_style_var.get(), int(font_size_var.get()), color_var.get())

        save_path = os.path.join(folder_name, f"certificate_{idx}.png")
        certificate_image.save(save_path)
        total_images_saved += 1

        progress_text.insert(tk.END, f"Certificate {idx}/{len(names_df)} saved.\n")
        progress_text.see(tk.END)
        root.update()

    end_time = time.time()
    time_taken = round(end_time - start_time, 2)
    message = f"Certificates saved: {total_images_saved}\nTime taken: {time_taken} seconds."
    messagebox.showinfo("Print Complete", message)

def clear_progress():
    progress_text.delete(1.0, tk.END)

if __name__ == "__main__":
    image_path = None
    excel_path = None
    names_df = None

    root = tk.Tk()
    root.title("Certificate Editor")
    root.geometry("800x650")

    canvas = tk.Canvas(root, width=400, height=300)
    canvas.pack(side=tk.LEFT, padx=20, pady=10)

    open_button = tk.Button(root, text="Open Certificate Image", command=open_image)
    open_button.pack(pady=5)

    names_list = tk.Listbox(root, selectmode=tk.SINGLE, width=30, height=15)
    names_list.pack()

    open_excel_button = tk.Button(root, text="Open Excel", command=open_excel)
    open_excel_button.pack(pady=5)

    font_style_label = tk.Label(root, text="Font Style:")
    font_style_label.pack()

    font_style_var = tk.StringVar(value="arial.ttf")
    font_style_entry = tk.Entry(root, textvariable=font_style_var)
    font_style_entry.pack()

    font_size_label = tk.Label(root, text="Font Size:")
    font_size_label.pack()

    font_size_var = tk.StringVar(value="120")
    font_size_entry = tk.Entry(root, textvariable=font_size_var)
    font_size_entry.pack()

    x_pos_label = tk.Label(root, text="X Position:")
    x_pos_label.pack()

    x_pos_var = tk.StringVar(value="200")
    x_pos_entry = tk.Entry(root, textvariable=x_pos_var)
    x_pos_entry.pack()

    y_pos_label = tk.Label(root, text="Y Position:")
    y_pos_label.pack()

    y_pos_var = tk.StringVar(value="150")
    y_pos_entry = tk.Entry(root, textvariable=y_pos_var)
    y_pos_entry.pack()

    color_label = tk.Label(root, text="Name Color:")
    color_label.pack()

    color_var = tk.StringVar(value="black")
    color_button = tk.Button(root, text="Select Color", command=choose_color)
    color_button.pack()

    preview_button = tk.Button(root, text="Preview", command=preview_certificate)
    preview_button.pack(pady=10)

    print_button = tk.Button(root, text="Print", command=print_certificates)
    print_button.pack(pady=10)

    progress_text = tk.Text(root, height=10, wrap=tk.WORD)
    progress_text.pack(pady=10)

    clear_button = tk.Button(root, text="Clear Progress", command=clear_progress)
    clear_button.pack()

    root.mainloop()
