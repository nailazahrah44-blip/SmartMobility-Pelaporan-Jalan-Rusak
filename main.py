"""Titik masuk aplikasi SMART MOBILITY."""
import tkinter as tk
from PIL import Image, ImageTk
from uploads.ui import SmartMobilityApp

def main():
    root = tk.Tk()
    SmartMobilityApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
