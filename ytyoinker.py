import customtkinter
import yt_dlp
import io
import urllib.request
from tkinter import filedialog
from PIL import Image


def show_thumb():
    thumbnail_label.grid()
    title_label.grid()
    progressbar.grid()

    app.update()
def hide_thumb():
    thumbnail_label.grid_remove()
    title_label.grid_remove()  
    progressbar.grid_remove() 

def set_feedback(text):
    feedback.configure(state="normal")
    feedback.delete("0.0", "end")
    feedback.insert("0.0", text)
    feedback.configure(state="disabled")


def get_info(url):
    with yt_dlp.YoutubeDL({"quiet": True, "noplaylist": True}) as ydl:
        return ydl.extract_info(url, download=False)

def show_preview(info):
    title_label.configure(text=info.get("title", "Unknown title"))

    thumb_url = info.get("thumbnail")
    if not thumb_url:
        return
    with urllib.request.urlopen(thumb_url) as response:
        data = response.read()

    img = Image.open(io.BytesIO(data))
    img.thumbnail((320, 180))                      # shrink, keeping aspect ratio
    ctk_img = customtkinter.CTkImage(light_image=img, dark_image=img, size=img.size)
    thumbnail_label.configure(image=ctk_img)
    thumbnail_label.image = ctk_img


def downloadmp3_event():
    global folder_path
    if folder_path == None:
        select_folder()
    downloadmp3.configure(state="disabled")
    url = entry.get()
    try:
        info = get_info(url)
        show_preview(info)
        set_feedback("downloading...")
        show_thumb()
        app.update_idletasks()
        download_mp3(url, folder_path)
        set_feedback("downloaded")

    except yt_dlp.utils.DownloadError:
        set_feedback("invalid link")
        hide_thumb()
    downloadmp3.configure(state="normal")


def downloadmp4_event():
    global folder_path
    if folder_path == None:
        select_folder()
    downloadmp4.configure(state="disabled")
    url = entry.get()
    
    try:
        info = get_info(url)
        show_preview(info)
        set_feedback("downloading...")
        show_thumb()
        app.update_idletasks()
        download_mp4(url, folder_path)
        set_feedback("downloaded")

    except yt_dlp.utils.DownloadError:
        set_feedback("invalid link")
        hide_thumb()
    downloadmp4.configure(state="normal")

def select_folder():
    global folder_path
    folder_path = filedialog.askdirectory(title="Select a folder")

def hook(d):
    if d['status'] == 'downloading':
        total = d.get('total_bytes') or d.get('total_bytes_estimate')
        if total:
            percent = d['downloaded_bytes'] / total * 100
            progressbar.set(percent / 100)
    elif d['status'] == 'finished':
        progressbar.set(1)
    app.update()

def download_mp3(url, output_folder):
    global playlist
    options = {
        "format": "bestaudio/best",
        "outtmpl": f"{output_folder}/%(title)s.%(ext)s",
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
        "noplaylist": playlist,
        "progress_hooks": [hook]
    }
    with yt_dlp.YoutubeDL(options) as ydl:
        ydl.download([url])

def download_mp4(url, output_folder):
    global playlist
    options = {
        "format": "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "outtmpl": f"{output_folder}/%(title)s.%(ext)s",
        "merge_output_format": "mp4",
        "noplaylist": playlist,
        "progress_hooks": [hook]
    }
    with yt_dlp.YoutubeDL(options) as ydl:
        ydl.download([url])

def checkbox_event():
    global playlist
    playlist = not playlist
    if playlist:
        print("In playlist")

def file_event():
    select_folder()

folder_path = None
app = customtkinter.CTk()
app.geometry("600x500")
app.title("YTYoinker")

file = customtkinter.CTkButton(app, text="Change folder", command=file_event, width=180, height=40)
file.grid(row=3, column=1, padx=5, pady=10)

downloadmp3 = customtkinter.CTkButton(app, text="Download mp3", command=downloadmp3_event, width=180, height=40)
downloadmp3.grid(row=1, column=1, padx=5, pady=10)

downloadmp4 = customtkinter.CTkButton(app, text="Download mp4", command=downloadmp4_event, width=180, height=40)
downloadmp4.grid(row=2, column=1, padx=5, pady=10)


entry = customtkinter.CTkEntry(app, placeholder_text="Enter your link here...", width=400, height= 40)
entry.grid(row=1, column=0, padx=5, pady=10)

feedback = customtkinter.CTkTextbox(app, width=400, height = 30, state="disabled")
feedback.insert("0.0", "")
feedback.grid(row=2, column=0, padx=5, pady=10)

thumbnail_label = customtkinter.CTkLabel(app, text="", corner_radius=20)
thumbnail_label.grid(row=4, column=0, padx=5, pady=10)

title_label = customtkinter.CTkLabel(app, text="", wraplength=400)
title_label.grid(row=5, column=0, padx=5, pady=10)

playlist = False
check_var = customtkinter.StringVar(value="off")
checkbox = customtkinter.CTkCheckBox(app, text="Download Playlist", command=checkbox_event, variable=check_var, onvalue="on", offvalue="off")
checkbox.grid(row=3, column=0, padx=5, pady=10)

progressbar = customtkinter.CTkProgressBar(app, orientation="horizontal")
progressbar.set(0)
progressbar.grid(row=6, column=0, padx=5, pady=10)
progressbar.grid_remove()

app.mainloop()
