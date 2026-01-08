import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from dao.user_dao import UserDAO
from models.user import User
from utils.validators import validate_email, validate_password, validate_name


class RegisterWindow:
    def __init__(self, parent=None):
        self.user_dao = UserDAO()
        
        # Create window if parent is None
        if parent is None:
            self.root = ctk.CTk()
            self.root.title("Customer Registration")
            self.root.geometry("550x750")
            self.parent = self.root
        else:
            self.parent = parent
            self.root = None
        
        # Create main container
        self.main_container = ctk.CTkFrame(self.parent, corner_radius=20)
        self.main_container.pack(pady=30, padx=40, fill="both", expand=True)
        
        # Create registration frame
        self.register_frame = ctk.CTkFrame(self.main_container, corner_radius=15)
        self.register_frame.pack(pady=30, padx=40, fill="both", expand=True)
        
        # Icon
        icon_label = ctk.CTkLabel(
            self.register_frame,
            text="📝",
            font=ctk.CTkFont(size=60)
        )
        icon_label.pack(pady=(20, 10))
        
        # Title
        self.label = ctk.CTkLabel(
            self.register_frame, 
            text="Create Account", 
            font=ctk.CTkFont(size=24, weight="bold")
        )
        self.label.pack(pady=(0, 5))
        
        subtitle = ctk.CTkLabel(
            self.register_frame,
            text="Join our e-commerce platform",
            font=ctk.CTkFont(size=13),
            text_color="gray60"
        )
        subtitle.pack(pady=(0, 20))
        
        # Name section
        name_frame = ctk.CTkFrame(self.register_frame, fg_color="transparent")
        name_frame.pack(pady=8)
        
        ctk.CTkLabel(
            name_frame,
            text="👤 Full Name",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w"
        ).pack(anchor="w", padx=5, pady=(0, 5))
        
        self.name_entry = ctk.CTkEntry(
            name_frame,
            placeholder_text="Enter your full name",
            width=320,
            height=40,
            font=ctk.CTkFont(size=13)
        )
        self.name_entry.pack()
        
        # Email section
        email_frame = ctk.CTkFrame(self.register_frame, fg_color="transparent")
        email_frame.pack(pady=8)
        
        ctk.CTkLabel(
            email_frame,
            text="📧 Email Address",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w"
        ).pack(anchor="w", padx=5, pady=(0, 5))
        
        self.email_entry = ctk.CTkEntry(
            email_frame,
            placeholder_text="Enter your email",
            width=320,
            height=40,
            font=ctk.CTkFont(size=13)
        )
        self.email_entry.pack()
        
        # Password section
        password_frame = ctk.CTkFrame(self.register_frame, fg_color="transparent")
        password_frame.pack(pady=8)
        
        ctk.CTkLabel(
            password_frame,
            text="🔒 Password",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w"
        ).pack(anchor="w", padx=5, pady=(0, 5))
        
        self.password_entry = ctk.CTkEntry(
            password_frame,
            placeholder_text="Create a password (min 8 characters)",
            show="*",
            width=320,
            height=40,
            font=ctk.CTkFont(size=13)
        )
        self.password_entry.pack()
        
        # Confirm password section
        confirm_frame = ctk.CTkFrame(self.register_frame, fg_color="transparent")
        confirm_frame.pack(pady=8)
        
        ctk.CTkLabel(
            confirm_frame,
            text="🔒 Confirm Password",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w"
        ).pack(anchor="w", padx=5, pady=(0, 5))
        
        self.confirm_password_entry = ctk.CTkEntry(
            confirm_frame,
            placeholder_text="Re-enter your password",
            show="*",
            width=320,
            height=40,
            font=ctk.CTkFont(size=13)
        )
        self.confirm_password_entry.pack()
        
        # Register button
        self.register_button = ctk.CTkButton(
            self.register_frame,
            text="✅ Create Account",
            command=self.register,
            width=320,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#2e7d32",
            hover_color="#1b5e20"
        )
        self.register_button.pack(pady=20)
        
        # Divider
        divider_frame = ctk.CTkFrame(self.register_frame, fg_color="transparent")
        divider_frame.pack(pady=10)
        
        ctk.CTkLabel(
            divider_frame,
            text="Already have an account?",
            font=ctk.CTkFont(size=12),
            text_color="gray60"
        ).pack()
        
        # Back to Login button (more prominent)
        self.login_button = ctk.CTkButton(
            self.register_frame,
            text="🔙 Back to Login",
            command=self.show_login,
            width=320,
            height=42,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#1976d2",
            hover_color="#1565c0"
        )
        self.login_button.pack(pady=(5, 20))
        
        # Bind Enter key to register
        self.parent.bind('<Return>', lambda event: self.register())
        
        # Focus on name entry
        self.name_entry.focus()
        
        if self.root:
            self.root.mainloop()

    def register(self):
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        confirm_password = self.confirm_password_entry.get().strip()
        
        if not name or not email or not password:
            messagebox.showerror("Error", "Please fill in all fields")
            return
        
        # Validate inputs
        if not validate_name(name):
            messagebox.showerror(
                "Invalid Name",
                "Name must be at least 2 characters and contain only letters, spaces, and hyphens"
            )
            return
        
        if not validate_email(email):
            messagebox.showerror("Invalid Email", "Please enter a valid email address")
            return
        
        if not validate_password(password):
            messagebox.showerror(
                "Weak Password",
                "Password must be at least 8 characters long"
            )
            return
        
        if password != confirm_password:
            messagebox.showerror("Password Mismatch", "Passwords do not match")
            return
        
        # Check if user already exists
        existing_user = self.user_dao.get_user_by_email(email)
        if existing_user:
            messagebox.showerror("Email Exists", "User with this email already exists")
            return
        
        # Show loading state
        self.register_button.configure(text="⏳ Creating account...", state="disabled")
        self.parent.update()
        
        # Create new user
        new_user = User(name=name, email=email, password=password, role='customer')
        
        if self.user_dao.create_user(new_user):
            messagebox.showinfo(
                "Success! 🎉",
                "Registration successful! You can now login with your credentials."
            )
            self.show_login()
        else:
            self.register_button.configure(text="✅ Create Account", state="normal")
            messagebox.showerror("Registration Failed", "Registration failed. Please try again.")

    def show_login(self):
        # Destroy register frame and show login
        self.register_frame.destroy()
        self.main_container.destroy()
        
        if self.root:
            self.root.destroy()
        
        # Import and show login window
        from gui.login import LoginWindow
        if self.parent and hasattr(self.parent, 'winfo_exists') and self.parent.winfo_exists():
            # If parent exists, use it
            LoginWindow(self.parent)
        else:
            # Otherwise create new root
            login_root = ctk.CTk()
            login_root.title("E-Commerce Login")
            login_root.geometry("550x600")
            LoginWindow(login_root)
            login_root.mainloop()


if __name__ == "__main__":
    # For testing the registration window independently
    app = RegisterWindow()