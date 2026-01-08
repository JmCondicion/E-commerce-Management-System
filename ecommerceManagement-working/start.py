import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from gui.login import LoginWindow
from gui.register import RegisterWindow


class StartWindow:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("E-Commerce System - Welcome")
        self.root.geometry("400x300")
        self.root.resizable(False, False)
        
        # Create welcome frame
        self.welcome_frame = ctk.CTkFrame(self.root)
        self.welcome_frame.pack(pady=50, padx=50, fill="both", expand=True)
        
        # Title
        self.label = ctk.CTkLabel(self.welcome_frame, text="Welcome!", 
                                  font=ctk.CTkFont(size=20, weight="bold"))
        self.label.pack(pady=20)
        
        # Subtitle
        subtitle = ctk.CTkLabel(self.welcome_frame, text="Choose an option to continue", 
                               font=ctk.CTkFont(size=14))
        subtitle.pack(pady=10)
        
        # Login button
        self.login_button = ctk.CTkButton(self.welcome_frame, text="Login", 
                                         command=self.show_login, 
                                         fg_color="green", 
                                         hover_color="darkgreen")
        self.login_button.pack(pady=10)
        
        # Register button
        self.register_button = ctk.CTkButton(self.welcome_frame, text="Register", 
                                            command=self.show_register,
                                            fg_color="blue", 
                                            hover_color="darkblue")
        self.register_button.pack(pady=10)
        
        self.root.mainloop()
    
    def show_login(self):
        self.welcome_frame.destroy()
        LoginWindow(self.root)
    
    def show_register(self):
        self.welcome_frame.destroy()
        RegisterWindow(self.root)


if __name__ == "__main__":
    app = StartWindow()