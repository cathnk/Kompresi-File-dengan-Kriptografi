from tkinter import *
import tkinter as tk
from PIL import Image, ImageTk
from tkinter import Tk, Frame, Label, Button, PhotoImage, filedialog, messagebox
import json
import os
import csv
from docx import Document
from PyPDF2 import PdfReader
import openpyxl

class Node:
    def __init__(self, char=None, freq=0):
        self.char = char
        self.freq = freq
        self.left = None
        self.right = None

nodes = []

def calculate_frequencies(word):
    global nodes
    nodes = []
    frequencies = {}
    for char in word:
        if char not in frequencies:
            freq = word.count(char)
            frequencies[char] = freq
            nodes.append(Node(char, freq))

def build_huffman_tree():
    while len(nodes) > 1:
        nodes.sort(key=lambda x: x.freq)
        left = nodes.pop(0)
        right = nodes.pop(0)

        merged = Node(freq=left.freq + right.freq)
        merged.left = left
        merged.right = right

        nodes.append(merged)

    return nodes[0]

def generate_huffman_codes(node, current_code, codes):
    if node is None:
        return

    if node.char is not None:
        codes[node.char] = current_code

    generate_huffman_codes(node.left, current_code + '0', codes)
    generate_huffman_codes(node.right, current_code + '1', codes)

def huffman_encoding(word):
    calculate_frequencies(word)
    root = build_huffman_tree()
    codes = {}
    generate_huffman_codes(root, '', codes)
    return codes

def read_text_from_file(file_path):
    if file_path.endswith(".txt"):
        with open(file_path, "r", encoding="utf-8") as file:
            return file.read()
    elif file_path.endswith(".docx"):
        doc = Document(file_path)
        return "\n".join([para.text for para in doc.paragraphs])
    elif file_path.endswith(".pdf"):
        reader = PdfReader(file_path)
        return "\n".join([page.extract_text() for page in reader.pages])
    elif file_path.endswith(".csv"):
        with open(file_path, "r", encoding="utf-8") as file:
            csv_reader = csv.reader(file)
            text = ""
            for row in csv_reader:
                text += " | ".join(row) + "\n"
            return text
    elif file_path.endswith(".json"):
        with open(file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
            return json.dumps(data, indent=4)
    elif file_path.endswith(".xlsx"):
        return read_xlsx(file_path)
    else:
        raise ValueError("Format file tidak didukung.")

def read_xlsx(file_path):
    wb = openpyxl.load_workbook(file_path)
    sheet = wb.active
    text = ""
    for row in sheet.iter_rows(values_only=True):
        text += " | ".join([str(cell) for cell in row]) + "\n"
    return text

def save_compressed_file(encoded_word, output_path):
    padding_length = 8 - (len(encoded_word) % 8)
    if padding_length != 8:
        encoded_word += '0' * padding_length

    with open(output_path, "wb") as file:
        encoded_bytes = int(encoded_word, 2).to_bytes((len(encoded_word) + 7) // 8, byteorder="big")
        file.write(encoded_bytes)

    return padding_length

def compress_and_save(file_path):
    global output_path_en, original_size, compressed_size
    original_text = read_text_from_file(file_path)
    codes = huffman_encoding(original_text)
    encoded_word = ''.join(codes[char] for char in original_text)
    original_size = os.path.getsize(file_path)
    compressed_size = len(encoded_word) // 8

    file_name, _ = os.path.splitext(file_path)
    output_path_en = f"{file_name}_compressed.bin"

    padding_length = save_compressed_file(encoded_word, output_path_en)

    compressed_data = {}
    if os.path.exists("compressed_files.json"):
        with open("compressed_files.json", "r") as f:
            compressed_data = json.load(f)

    compressed_data[encoded_word] = {
        "original_text": original_text,
        "huffman_codes": codes,
        "original_size": original_size,
        "compressed_size": compressed_size,
        "padding_length": padding_length
    }

    with open("compressed_files.json", "w") as f:
        json.dump(compressed_data, f, indent=4)

    print(f"Ukuran asli: {original_size} bytes, Ukuran setelah kompresi: {compressed_size} bytes")
    print(f"File terkompresi berhasil disimpan di {output_path_en}")
    my_gui.hasil_encoding()

def read_compressed_file(input_path):
    with open(input_path, "rb") as file:
        encoded_bytes = file.read()
        encoded_bits = bin(int.from_bytes(encoded_bytes, byteorder="big"))[2:]
        return encoded_bits.zfill(len(encoded_bytes) * 8)

def decompress_compressed_file(input_path):
    encoded_bits = read_compressed_file(input_path)

    try:
        with open("compressed_files.json", "r") as f:
            compressed_data = json.load(f)

        for encoded_data, details in compressed_data.items():
            padding_length = details.get("padding_length", 0)
            encoded_data_trimmed = encoded_data[:-padding_length] if padding_length else encoded_data

            if encoded_bits.startswith(encoded_data_trimmed):  # Matching prefix
                original_text = details["original_text"]
                return original_text

        print("Data encoded tidak ditemukan dalam file 'compressed_files.json'.")

    except FileNotFoundError:
        print("File 'compressed_files.json' tidak ditemukan. Harap lakukan kompresi terlebih dahulu.")
    return None

def save_decompressed_file(original_text, input_path):
    file_name, _ = os.path.splitext(input_path)
    global output_path_dec
    output_path_dec = f"{file_name}_decompressed.txt"
    with open(output_path_dec, "w", encoding="utf-8") as file:
        file.write(original_text)
    print(f"Hasil dekompresi telah disimpan ke {output_path_dec}")
    my_gui.hasil_decoding()

def main():
    my_gui.check_and_go(my_gui.choise)
    selected_mode = my_gui.choise
    
    print(f"Pilihan pengguna adalah: {selected_mode}")
    
    selected_path = my_gui.get_filepath()
    print(f"File yang dipilih: {selected_path}")
    
    if selected_mode == "encoding":
        file_path = selected_path
        compress_and_save(file_path) 

    elif selected_mode == "decoding":
        input_path = selected_path
        original_text = decompress_compressed_file(input_path)  
        if original_text:
            save_decompressed_file(original_text, input_path)          



class MyFirstGUI:
    def __init__(self, root):
        self.root = root
        self.mainframe = Frame(root)
        root.title("Huffencypher")
        root.geometry('1920x1080')
        root.state("normal")  
        
        self.selected_file = None
        self.choise = None

        # Ukuran tetap untuk frame
        frame_width = 1366
        frame_height = 768# Tentukan ukuran jendela sesuai kebutuhan
        self.mainframe = Frame(self.root, bg='#06010a', width=frame_width, height=frame_height)
        self.mainframe.place(relx=0.5, rely=0.5, anchor=CENTER)  # Letakkan frame di tengah
        self.intro()

    def clear_frame(self):
        for widget in self.mainframe.winfo_children():
            widget.destroy()

    def intro(self):
        self.clear_frame()

        new_width = 1366
        new_height = 768   
    
        img1 = Image.open("D:/Projek DAA Baru/assets/introo.png")
        img1 = img1.resize((new_width, new_height))
        self.img1 = ImageTk.PhotoImage(img1)
    
        label = Label(self.mainframe, image=self.img1, bg='white')
        label.pack(anchor="center")
       
        self.frame_button = Frame(self.mainframe, bg='#fef9ef')
        self.frame_button.place(relwidth=0.225, relheight=0.08, relx=0.38, rely=0.82)
        img_logo = Image.open("D:/Projek DAA Baru/assets/Tombol Start.png")
        self.imglogo = ImageTk.PhotoImage(img_logo)
        self.button_right = Button(self.frame_button, image=self.imglogo, border=0, command=self.choose, bg="#fef9ef", cursor="hand2")
        self.button_right.place(relwidth=1, relheight=1, relx=0, rely=0)

    def choose(self):
        self.clear_frame()
        new_width = 1366
        new_height = 768  
    
        img1 = Image.open("D:/Projek DAA Baru/assets/choose12.png")
        img1 = img1.resize((new_width, new_height))
        self.img1 = ImageTk.PhotoImage(img1)
    
        label = Label(self.mainframe, image=self.img1, bg='#06010a')
        label.pack(anchor="center")
            
        self.frameopen = Frame(self.mainframe, bg="#b153f4" )
        self.frameopen.place(relwidth=0.155, relheight=0.090, relx=0.418, rely=0.147)
        self.frmopen = ImageTk.PhotoImage(Image.open("D:/Projek DAA Baru/assets/open2.png"))
        self.decoding = Button(self.frameopen, image=self.frmopen, border=0, command=self.openfile, bg="#b153f4", cursor="hand2", highlightthickness=0,activebackground="#b153f4")
        self.decoding.place(relwidth=1, relheight=1, relx=0, rely=0)

        self.namafile = Text(self.mainframe, font=('Poppins', 15, 'bold'), border=0, bg="#b153f4", fg='white',cursor="arrow", wrap="word")
        self.namafile.place(relwidth=0.5, relheight=0.065, relx=0.25, rely=0.34)
        self.namafile.insert("1.0", "Tidak ada file yang dipilih")
        self.namafile.configure(state="disabled")

        self.frame1 = Frame(self.mainframe, bg='#06010a')
        self.frame1.place(relwidth=0.270, relheight=0.145, relx=0.115, rely=0.62)
        self.frm1 = ImageTk.PhotoImage(Image.open("D:/Projek DAA Baru/assets/buttonencoding.png"))
        self.encoding = Button(self.frame1,image=self.frm1,border=0,command=lambda: self.check_and_go("encoding"),bg="#06010a",cursor="hand2",highlightthickness=0,highlightbackground="#06010a",activebackground="#06010a")  # Prevents color change when clicked
        self.encoding.place(relwidth=1, relheight=1, relx=0, rely=0)

        self.frame2 = Frame(self.mainframe, bg='#06010a' )
        self.frame2.place(relwidth=0.270, relheight=0.145, relx=0.605 , rely=0.62)
        self.frm2 = ImageTk.PhotoImage(Image.open("D:/Projek DAA Baru/assets/buttondecoding.png"))
        self.decoding = Button(self.frame2, image=self.frm2, border=0, command=lambda: self.check_and_go("decoding"), bg="#06010a", cursor="hand2", highlightthickness=0,activebackground='#06010a')
        self.decoding.place(relwidth=1, relheight=1, relx=0, rely=0)

        self.frame3 = Frame(self.mainframe, bg='#06010a' )
        self.frame3.place(relwidth=0.07, relheight=0.15, relx=0.05, rely=0.790)
        self.frm3 = ImageTk.PhotoImage(Image.open("D:/Projek DAA Baru/assets/back.png"))
        self.back1 = Button(self.frame3, image=self.frm3, border=0, command=self.intro, bg="#06010a", cursor="hand2", highlightthickness=0,activebackground='#06010a')
        self.back1.place(relwidth=1, relheight=1, relx=0, rely=0)
    
    def openfile(self):
        global filepath, file
        filepath = filedialog.askopenfilename(title="Pilih file",filetypes=(("Text Files", "*.txt"),("PDF Files", "*.pdf"),("Document Files", "*.docx"),("CSV Files", "*.csv"),
                                                                            ("Spreadsheet Files", "*.xlsx"),("JSON Files", "*.json"),("Binary Files", "*.bin"),("All Files", "*.*")))
        if filepath:
            self.selected_file = filepath
            file = open(filepath, 'r')

            self.namafile.configure(state="normal")
            self.namafile.delete("1.0", "end")
            self.namafile.insert("1.0", filepath)
            self.namafile.configure(state="disabled")

            messagebox.showinfo("File Selected", f"File berhasil dipilih:\n{filepath}")
        
    def get_filepath(self):
        return self.selected_file

    def check_and_go(self, action):
        self.choise = action
        if not self.selected_file:
            messagebox.showwarning("No File Selected", "Harap pilih file terlebih dahulu sebelum melanjutkan!")
        
        file_extension = self.selected_file.split('.')[-1].lower()
        if action == "encoding" and file_extension == "bin":
            messagebox.showerror("Invalid File", "Harap input file sesuai format!")
            return
        elif action == "decoding" and file_extension != "bin":
            messagebox.showerror("Invalid File", "Harap input file sesuai format!")
            return
        else:
            if action == "encoding":
                self.go_to_encoding()
            elif action == "decoding":
                self.go_to_decoding()
    
    def go_to_encoding(self):
        self.clear_frame()
        new_width = 1366
        new_height = 768  
    
        img1 = Image.open("D:/Projek DAA Baru/assets/Inputfile11.png")
        img1 = img1.resize((new_width, new_height))
        self.img1 = ImageTk.PhotoImage(img1)
    
        label = Label(self.mainframe, image=self.img1, bg='#000000')
        label.pack(anchor="center")

        self.textencoding = Text(self.mainframe, wrap="word", bg='white', fg='#59126b', font=('Poppins', 20, 'bold'), border=0)
        self.textencoding.place(relwidth=0.6, relheight=0.49 , relx=0.2 , rely=0.225)
        try:
            with open(self.selected_file, "r", encoding="utf-8") as file:
                self.textencoding.insert("1.0", f"{file.read()}")
        except UnicodeDecodeError:
            with open(self.selected_file, "r", encoding="latin-1") as file:
                self.textencoding.insert("1.0", f"{file.read()}")
        self.textencoding.config(state="disabled")
        
        self.frame4 = Frame(self.mainframe, bg='#12081c')
        self.frame4.place(relwidth=0.07, relheight=0.15, relx=0.05, rely=0.790)
        self.frm4 = ImageTk.PhotoImage(Image.open("D:/Projek DAA Baru/assets/back.png"))
        self.back4 = Button(self.frame4, image=self.frm4, border=0, command=self.choose, bg='#12081c', cursor="hand2", highlightthickness=0, activebackground='#12081c')
        self.back4.place(relwidth=1, relheight=1, relx=0, rely=0)
        
        self.frame5 = Frame(self.mainframe, bg='#12081c')
        self.frame5.place(relwidth=0.170, relheight=0.1, relx=0.400, rely=0.800)
        self.frm5 = ImageTk.PhotoImage(Image.open("D:/Projek DAA Baru/assets/generate.png"))
        self.generate = Button(self.frame5, image=self.frm5, border=0, command=lambda: main(), bg="#12081c", cursor="hand2", highlightthickness=0, activebackground='#12081c')
        self.generate.place(relwidth=1, relheight=1, relx=0, rely=0)
        
    def hasil_encoding(self):
        self.clear_frame()
        new_width = 1366
        new_height = 768
    
        img1 = Image.open("D:/Projek DAA Baru/assets/hasilll.png")
        img1 = img1.resize((new_width, new_height))
        self.img1 = ImageTk.PhotoImage(img1)
    
        label = Label(self.mainframe, image=self.img1, bg='#000000')
        label.pack(anchor="center")
        
        self.saveencoding = Text(self.mainframe, wrap="word", bg='white', fg='black', font=('Poppins', 17, 'bold'), border=0)
        self.saveencoding.place(relwidth=0.48, relheight=0.15 , relx=0.258 , rely=0.376)
        self.saveencoding.insert("1.0", f"File terkompresi berhasil disimpan di {output_path_en}")
        self.saveencoding.config(state="disabled")
        
        self.kompresi = Text(self.mainframe, wrap="word", bg='#8b57e1', fg='white', font=('Poppins', 15, 'bold'), border=0)
        self.kompresi.place(relwidth=0.5, relheight=0.07, relx=0.25, rely=0.64)
        self.kompresi.insert("1.0", f"Ukuran asli: {original_size} bytes, Ukuran setelah kompresi: {compressed_size} bytes")
        self.kompresi.config(state="disabled")
    
        self.frame4 = Frame(self.mainframe, bg='#12081c')
        self.frame4.place(relwidth=0.07, relheight=0.15, relx=0.05, rely=0.790)
        self.frm4 = ImageTk.PhotoImage(Image.open("D:/Projek DAA Baru/assets/home.png"))
        self.back4 = Button(self.frame4, image=self.frm4, border=0, command=self.choose, bg='#12081c', cursor="hand2", highlightthickness=0, activebackground='#12081c')
        self.back4.place(relwidth=1, relheight=1, relx=0, rely=0)

    
    def go_to_decoding(self):
        self.clear_frame()
        new_width = 1366
        new_height = 768   
    
        img1 = Image.open("D:/Projek DAA Baru/assets/Inputfile11.png")
        img1 = img1.resize((new_width, new_height))
        self.img1 = ImageTk.PhotoImage(img1)
    
        label = Label(self.mainframe, image=self.img1, bg='#000000')
        label.pack(anchor="center")
        
        self.textdecoding = Text(self.mainframe, wrap="word", bg='white', fg='#59126b', font=('Poppins', 20, 'bold'), border=0)
        self.textdecoding.place(relwidth=0.6, relheight=0.49 , relx=0.2 , rely=0.225)
        try:
            with open(self.selected_file, "r", encoding="utf-8") as file:
                self.textdecoding.insert("1.0", f"{file.read()}")
        except UnicodeDecodeError:
            with open(self.selected_file, "r", encoding="latin-1") as file:
                self.textdecoding.insert("1.0", f"{file.read()}")
        self.textdecoding.config(state="disabled")
    
        self.frame4 = Frame(self.mainframe, bg='#12081c')
        self.frame4.place(relwidth=0.07, relheight=0.15, relx=0.05, rely=0.790)
        self.frm4 = ImageTk.PhotoImage(Image.open("D:/Projek DAA Baru/assets/back.png"))
        self.back4 = Button(self.frame4, image=self.frm4, border=0, command=self.choose, bg='#12081c', cursor="hand2", highlightthickness=0, activebackground='#12081c')
        self.back4.place(relwidth=1, relheight=1, relx=0, rely=0)
        
        self.frame5 = Frame(self.mainframe, bg='#12081c')
        self.frame5.place(relwidth=0.170, relheight=0.1, relx=0.400, rely=0.800)
        self.frm5 = ImageTk.PhotoImage(Image.open("D:/Projek DAA Baru/assets/generate.png"))
        self.generate = Button(self.frame5, image=self.frm5, border=0, command=lambda: main(), bg="#12081c", cursor="hand2", highlightthickness=0, activebackground='#12081c')
        self.generate.place(relwidth=1, relheight=1, relx=0, rely=0)
        
    def hasil_decoding(self):
        self.clear_frame()
        new_width = 1366
        new_height = 768   
    
        img1 = Image.open("D:/Projek DAA Baru/assets/hasildeco.png")
        img1 = img1.resize((new_width, new_height))
        self.img1 = ImageTk.PhotoImage(img1)
    
        label = Label(self.mainframe, image=self.img1, bg='#000000')
        label.pack(anchor="center")
        
        self.savedecoding = Text(self.mainframe, wrap="word", bg='white', fg='black', font=('Poppins', 17), border=0)
        self.savedecoding.place(relwidth=0.48, relheight=0.15 , relx=0.258 , rely=0.376)
        self.savedecoding.insert("1.0", f"{output_path_dec}")
        self.savedecoding.config(state="disabled")
    
        self.frame4 = Frame(self.mainframe, bg='#12081c')
        self.frame4.place(relwidth=0.07, relheight=0.15, relx=0.05, rely=0.790)
        self.frm4 = ImageTk.PhotoImage(Image.open("D:/Projek DAA Baru/assets/home.png"))
        self.back4 = Button(self.frame4, image=self.frm4, border=0, command=self.choose, bg='#12081c', cursor="hand2", highlightthickness=0, activebackground='#12081c')
        self.back4.place(relwidth=1, relheight=1, relx=0, rely=0)
        
        
   
root = Tk()
my_gui = MyFirstGUI(root)
root.mainloop()
