import tkinter as tk
import os 
from tkinter import messagebox, filedialog
import customtkinter as ctk
from dao.user_dao import UserDAO
from dao.product_dao import ProductDAO
from dao.category_dao import CategoryDAO
from dao.order_dao import OrderDAO
from gui.analytics import AnalyticsDashboard
from utils.image_utils import ImageUtils
from models.product import Product
from PIL import Image, ImageTk


class AdminDashboard:
    def __init__(self, parent, user):
        self.parent = parent
        self.user = user
        self.user_dao = UserDAO()
        self.product_dao = ProductDAO()
        self.category_dao = CategoryDAO()
        self.order_dao = OrderDAO()

        # ---------- window ----------
        self.parent.title(f"Admin Dashboard – {user.name}")
        self.parent.state('zoomed')          # Windows / Linux
        self.parent.bind('<Escape>', self._toggle_maximize)
        #self.parent.geometry("1000x700")
        #self.parent.minsize(900, 650)

        # ---------- main ----------
        self.main_frame = ctk.CTkFrame(parent, corner_radius=15)
        self.main_frame.pack(pady=15, padx=15, fill="both", expand=True)

        # ---------- header ----------
        header = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        header.pack(side="top", fill="x", padx=15, pady=(15, 5))
        ctk.CTkLabel(header, text=f"Welcome, {user.name} (Admin)",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left", padx=10)
        ctk.CTkButton(header, text="Logout", command=self.logout,
                      width=100, fg_color="#d32f2f", hover_color="#b71c1c").pack(side="right", padx=10)

        # ---------- nav ----------
        nav = ctk.CTkFrame(self.main_frame, height=60)
        nav.pack(side="top", fill="x", padx=15, pady=10)
        btn_cfg = {"width": 140, "height": 40, "font": ctk.CTkFont(size=13, weight="bold"), "corner_radius": 8}

        self.users_btn = ctk.CTkButton(nav, text="👥 Users", command=self.show_users, **btn_cfg)
        self.users_btn.pack(side="left", padx=5)
        self.products_btn = ctk.CTkButton(nav, text="📦 Products", command=self.show_products, **btn_cfg)
        self.products_btn.pack(side="left", padx=5)
        self.categories_btn = ctk.CTkButton(nav, text="🏷️ Categories", command=self.show_categories, **btn_cfg)
        self.categories_btn.pack(side="left", padx=5)
        self.orders_btn = ctk.CTkButton(nav, text="📋 Orders", command=self.show_orders, **btn_cfg)
        self.orders_btn.pack(side="left", padx=5)
        self.analytics_btn = ctk.CTkButton(nav, text="📊 Analytics", command=self.show_analytics,
                                           fg_color="#1976d2", hover_color="#1565c0", **btn_cfg)
        self.analytics_btn.pack(side="left", padx=5)

        # ---------- content ----------
        self.content_frame = ctk.CTkFrame(self.main_frame, corner_radius=10)
        self.content_frame.pack(fill="both", expand=True, padx=15, pady=(5, 15))

        self.show_users()

    def _toggle_maximize(self, _evt=None):
        s = self.parent.wm_state()
        self.parent.wm_state('normal' if s == 'zoomed' else 'zoomed')

    # -------------------- navigation --------------------
    def logout(self):
        if messagebox.askyesno("Confirm Logout", "Are you sure you want to logout?"):
            from gui.login import LoginWindow
            self.main_frame.destroy()
            LoginWindow(self.parent)

    def clear_content(self):
        for w in self.content_frame.winfo_children():
            w.destroy()

    def highlight_button(self, active):
        for b in (self.users_btn, self.products_btn, self.categories_btn, self.orders_btn, self.analytics_btn):
            b.configure(fg_color=("#3B8ED0", "#1F6AA5") if b == active else ("#3a7ebf", "#1f538d"))

    # -------------------- users --------------------
    def show_users(self):
        self.clear_content()
        self.highlight_button(self.users_btn)
        ctk.CTkLabel(self.content_frame, text="👥 User Management",
                     font=ctk.CTkFont(size=20, weight="bold")).pack(pady=15)

        # ---------- form ----------
        self.user_form_frame = ctk.CTkFrame(self.content_frame)
        self.user_form_frame.pack(fill="x", padx=20, pady=10)
        self._build_user_form()
        self._switch_user_to_add_mode()

        # ---------- list ----------
        ctk.CTkLabel(self.content_frame, text="Existing Users (click to edit)",
                     font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(15, 5))

        list_frame = ctk.CTkFrame(self.content_frame)
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)
        scroll = ctk.CTkScrollableFrame(list_frame, height=180)
        scroll.pack(fill="both", expand=True, padx=10, pady=10)

        self.users_lb = tk.Listbox(scroll, font=("Arial", 11), selectmode=tk.SINGLE, height=6)
        self.users_lb.pack(fill="both", expand=True, padx=5, pady=5)
        self.users_lb.bind("<<ListboxSelect>>", self._on_user_select)

        bar = ctk.CTkFrame(list_frame)
        bar.pack(fill="x", padx=10, pady=10)
        ctk.CTkButton(bar, text="🔄 Refresh", command=self.load_users, width=120, height=35).pack(side="left", padx=5)

        self.load_users()

    # ---------- user form construction ----------
    def _build_user_form(self):
        self.user_form_title = ctk.CTkLabel(self.user_form_frame, text="Add New User",
                                            font=ctk.CTkFont(size=14, weight="bold"))
        self.user_form_title.grid(row=0, column=0, columnspan=2, pady=10, sticky="w")

        labels = ["Full Name:", "Email:", "Password:", "Role:"]
        for idx, l in enumerate(labels, 1):
            ctk.CTkLabel(self.user_form_frame, text=l, font=ctk.CTkFont(size=12)) \
                .grid(row=idx, column=0, padx=10, pady=8, sticky="w")

        self.u_name = ctk.CTkEntry(self.user_form_frame, placeholder_text="Enter full name", width=250)
        self.u_name.grid(row=1, column=1, padx=10, pady=8)
        self.u_email = ctk.CTkEntry(self.user_form_frame, placeholder_text="Enter email", width=250)
        self.u_email.grid(row=2, column=1, padx=10, pady=8)
        self.u_pwd = ctk.CTkEntry(self.user_form_frame, placeholder_text="Enter password", show="*", width=250)
        self.u_pwd.grid(row=3, column=1, padx=10, pady=8)
        self.u_role = ctk.StringVar(value="customer")
        self.u_role_combo = ctk.CTkComboBox(self.user_form_frame, values=["admin", "customer"], 
                                           variable=self.u_role, width=250)
        self.u_role_combo.grid(row=4, column=1, padx=10, pady=8)

        self.user_btn_bar = ctk.CTkFrame(self.user_form_frame, fg_color="transparent")
        self.user_btn_bar.grid(row=5, column=0, columnspan=2, pady=20)

    # ---------- user form modes ----------
    def _switch_user_to_add_mode(self):
        self.user_form_title.configure(text="Add New User")
        for w in self.user_btn_bar.winfo_children():
            w.destroy()
        ctk.CTkButton(self.user_btn_bar, text="➕ Add User", command=self.add_user,
                      width=200, height=35, font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color="#2e7d32", hover_color="#1b5e20").pack()
        self._clear_user_form()
        self.editing_user_id = None
        self.u_pwd.configure(placeholder_text="Enter password", state="normal")

    def _switch_user_to_update_mode(self, user):
        self.user_form_title.configure(text=f"Update / Delete User  (ID {user.id})")
        for w in self.user_btn_bar.winfo_children():
            w.destroy()

        ctk.CTkButton(self.user_btn_bar, text="💾 Save Changes", command=self._save_user_update,
                      width=150, height=35, font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color="#ed6c02", hover_color="#e65100").pack(side="left", padx=5)
        ctk.CTkButton(self.user_btn_bar, text="🗑️ Delete", command=self._confirm_user_delete,
                      width=120, height=35, font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color="#d32f2f", hover_color="#b71c1c").pack(side="left", padx=5)
        ctk.CTkButton(self.user_btn_bar, text="❌ Cancel", command=self._switch_user_to_add_mode,
                      width=100, height=35, font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color="#666666", hover_color="#555555").pack(side="left", padx=5)

        # CLEAR FIRST, then fill fields
        self._clear_user_form()
        self.u_name.insert(0, user.name)
        self.u_email.insert(0, user.email)
        self.u_role.set(user.role)
        self.u_pwd.configure(placeholder_text="Leave blank to keep current password", state="normal")
        self.editing_user_id = user.id

    # ---------- user form helpers ----------
    def _clear_user_form(self):
        self.u_name.delete(0, tk.END)
        self.u_email.delete(0, tk.END)
        self.u_pwd.delete(0, tk.END)
        self.u_role.set("customer")

    def _on_user_select(self, _evt):
        sel = self.users_lb.curselection()
        if not sel:
            return
        uid = int(self.users_lb.get(sel[0]).split("ID:")[1].split("|")[0].strip())
        user = self.user_dao.get_user_by_id(uid)
        if user:
            self._switch_user_to_update_mode(user)

    # ---------- user CRUD actions ----------
    def add_user(self):
        name, email, pwd, role = self.u_name.get().strip(), self.u_email.get().strip(), self.u_pwd.get().strip(), self.u_role.get()
        if not all([name, email, pwd]):
            return messagebox.showerror("Error", "All fields are required")
        if self.user_dao.get_user_by_email(email):
            return messagebox.showerror("Error", "Email already exists")
        from models.user import User
        if self.user_dao.create_user(User(name=name, email=email, password=pwd, role=role)):
            messagebox.showinfo("Success", "User added")
            self._clear_user_form()
            self.load_users()

    def _save_user_update(self):
        if self.editing_user_id is None:
            return
        name, email, pwd, role = self.u_name.get().strip(), self.u_email.get().strip(), self.u_pwd.get().strip(), self.u_role.get()
        if not name or not email:
            return messagebox.showerror("Error", "Name and email are required")
        
        # Check email uniqueness (skip current user)
        existing = self.user_dao.get_user_by_email(email)
        if existing and existing.id != self.editing_user_id:
            return messagebox.showerror("Error", "Email already exists")

        # Build update - handle optional password
        from models.user import User
        if pwd:  # New password provided
            from utils.security import hash_password
            user = User(user_id=self.editing_user_id, name=name, email=email, password=hash_password(pwd), role=role)
        else:  # Keep existing password
            user = User(user_id=self.editing_user_id, name=name, email=email, password=None, role=role)
        
        if self.user_dao.update_user(user):
            messagebox.showinfo("Success", "User updated")
            self._switch_user_to_add_mode()
            self.load_users()

    def _confirm_user_delete(self):
        if self.editing_user_id is None:
            return
        if self.editing_user_id == self.user.id:
            return messagebox.showerror("Error", "Cannot delete yourself")
        if messagebox.askyesno("Confirm", "Delete this user permanently?"):
            if self.user_dao.delete_user(self.editing_user_id):
                messagebox.showinfo("Success", "User deleted")
                self._switch_user_to_add_mode()
                self.load_users()

    def load_users(self):
        self.users_lb.delete(0, tk.END)
        for u in self.user_dao.get_all_users():
            icon = "👑" if u.role == "admin" else "👤"
            self.users_lb.insert(tk.END, f"{icon} ID:{u.id} | {u.name} | {u.email} | {u.role.upper()}")

    # -------------------- products --------------------
    def show_products(self):
        self.clear_content()
        self.highlight_button(self.products_btn)
        ctk.CTkLabel(self.content_frame, text="📦 Product Management",
                     font=ctk.CTkFont(size=20, weight="bold")).pack(pady=15)

        # form
        self.form_frame = ctk.CTkFrame(self.content_frame)
        self.form_frame.pack(fill="x", padx=20, pady=10)
        self._build_product_form()
        self._switch_to_add_mode()

        # list
        ctk.CTkLabel(self.content_frame, text="Existing Products (click to edit)",
                     font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(15, 5))
        list_frame = ctk.CTkFrame(self.content_frame)
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)
        scroll = ctk.CTkScrollableFrame(list_frame, height=180)
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        self.products_lb = tk.Listbox(scroll, font=("Arial", 11), selectmode=tk.SINGLE, height=6)
        self.products_lb.pack(fill="both", expand=True, padx=5, pady=5)
        self.products_lb.bind("<<ListboxSelect>>", self._on_product_select)
        self.load_products()

    # ---------- product form ----------
    def _build_product_form(self):
        self.form_title = ctk.CTkLabel(self.form_frame, text="Add New Product",
                                       font=ctk.CTkFont(size=14, weight="bold"))
        self.form_title.grid(row=0, column=0, columnspan=4, pady=10, sticky="w")

        labels = ["Product Name:", "Price (₱):", "Stock Quantity:"]
        for idx, l in enumerate(labels, 1):
            ctk.CTkLabel(self.form_frame, text=l, font=ctk.CTkFont(size=12)) \
                .grid(row=idx, column=0, padx=10, pady=8, sticky="w")

        self.p_name = ctk.CTkEntry(self.form_frame, width=200)
        self.p_price = ctk.CTkEntry(self.form_frame, width=200)
        self.p_stock = ctk.CTkEntry(self.form_frame, width=200)
        for idx, w in enumerate([self.p_name, self.p_price, self.p_stock], 1):
            w.grid(row=idx, column=1, padx=10, pady=8)

        ctk.CTkLabel(self.form_frame, text="Description:", font=ctk.CTkFont(size=12)) \
            .grid(row=1, column=2, padx=10, pady=8, sticky="w")
        self.p_desc = ctk.CTkEntry(self.form_frame, width=200)
        self.p_desc.grid(row=1, column=3, padx=10, pady=8)

        ctk.CTkLabel(self.form_frame, text="Category:", font=ctk.CTkFont(size=12)) \
            .grid(row=2, column=2, padx=10, pady=8, sticky="w")
        cats = self.category_dao.get_all_categories()
        cat_names = [c[1] for c in cats] if cats else ["No categories"]
        self.p_cat = ctk.StringVar(value=cat_names[0] if cat_names else "")
        self.cat_combo = ctk.CTkComboBox(self.form_frame, values=cat_names, variable=self.p_cat, width=200)
        self.cat_combo.grid(row=2, column=3, padx=10, pady=8)

        ctk.CTkLabel(self.form_frame, text="Product Image:", font=ctk.CTkFont(size=12)) \
            .grid(row=3, column=2, padx=10, pady=8, sticky="w")
        img_frm = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        img_frm.grid(row=3, column=3, padx=10, pady=8, sticky="w")
        self.img_lbl = ctk.CTkLabel(img_frm, text="No image selected", width=120)
        self.img_lbl.pack(side="left", padx=5)
        ctk.CTkButton(img_frm, text="Browse", command=self._browse_img, width=70, height=28).pack(side="left", padx=5)

        self.btn_bar = ctk.CTkFrame(self.form_frame, fg_color="transparent")
        self.btn_bar.grid(row=4, column=0, columnspan=4, pady=20)

    # ---------- form modes ----------
    def _switch_to_add_mode(self):
        self.form_title.configure(text="Add New Product")
        for w in self.btn_bar.winfo_children():
            w.destroy()
        ctk.CTkButton(self.btn_bar, text="➕ Add Product", command=self.add_product,
                      width=200, height=35, font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color="#2e7d32", hover_color="#1b5e20").pack()
        self._clear_form_values()
        self.editing_id = None

    def _switch_to_update_mode(self, p: Product):
        self.form_title.configure(text=f"Update / Delete Product  (ID {p.id})")
        for w in self.btn_bar.winfo_children():
            w.destroy()
        ctk.CTkButton(self.btn_bar, text="💾 Save Changes", command=self._save_update,
                      width=150, height=35, font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color="#ed6c02", hover_color="#e65100").pack(side="left", padx=5)
        ctk.CTkButton(self.btn_bar, text="🗑️ Delete", command=self._confirm_delete,
                      width=120, height=35, font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color="#d32f2f", hover_color="#b71c1c").pack(side="left", padx=5)
        ctk.CTkButton(self.btn_bar, text="❌ Cancel", command=self._switch_to_add_mode,
                      width=100, height=35, font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color="#666666", hover_color="#555555").pack(side="left", padx=5)

        # CLEAR FIRST, then fill fields
        self._clear_form_values()
        self.p_name.insert(0, p.name)
        self.p_desc.insert(0, p.description or "")
        self.p_price.insert(0, str(p.price))
        self.p_stock.insert(0, str(p.stock))
        cats = self.category_dao.get_all_categories()
        if cats:
            cur = next((c[1] for c in cats if c[0] == p.category_id), cats[0][1])
            self.p_cat.set(cur)

        # ---------- IMAGE (BLOB) → CTkImage (no warning) ----------
        ctk_img = ImageUtils.blob_to_ctk_image(p.image, (120, 120))
        if ctk_img:
            self.img_lbl.configure(image=ctk_img, text="")
            self.img_lbl.image = ctk_img        # keep reference
        else:
            self.img_lbl.configure(text="No image")
            self.img_lbl.image = None  # Clear the image reference
        # -----------------------------------------------------------

        self.editing_id = p.id
        self.selected_img_path = None

    # ---------- product actions ----------
    def _browse_img(self):
        file = filedialog.askopenfilename(
            title="Select Product Image",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"), ("All files", "*.*")]
        )
        if not file:
            return
        ok, msg = ImageUtils.validate_image(file)
        if not ok:
            return messagebox.showerror("Invalid Image", msg)
        self.selected_img_path = file
        self.img_lbl.configure(text=os.path.basename(file))

    def _clear_form_values(self):
        for w in (self.p_name, self.p_desc, self.p_price, self.p_stock):
            w.delete(0, tk.END)
        self.img_lbl.configure(text="No image selected")
        self.img_lbl.image = None  # Clear the image reference
        self.selected_img_path = None

    def _on_product_select(self, _evt):
        sel = self.products_lb.curselection()
        if not sel:
            return
        pid = int(self.products_lb.get(sel[0]).split("ID:")[1].split("|")[0].strip())
        prod = self.product_dao.get_product_by_id(pid)
        if prod:
            self._switch_to_update_mode(prod)

    def add_product(self):
        name, desc, price, stock = self.p_name.get().strip(), self.p_desc.get().strip(), self.p_price.get().strip(), self.p_stock.get().strip()
        try:
            price, stock = float(price), int(stock)
        except ValueError:
            return messagebox.showerror("Error", "Price & stock must be numbers")
        if not name:
            return messagebox.showerror("Error", "Name required")
        cat_name = self.p_cat.get()
        cats = self.category_dao.get_all_categories()
        cat_id = next((c[0] for c in cats if c[1] == cat_name), None)
        if cat_id is None:
            return messagebox.showerror("Error", "Category not found")

        img_path = getattr(self, 'selected_img_path', None) or None
        new_prod = Product(name=name, description=desc, price=price, stock=stock, category_id=cat_id, image=img_path)
        try:
            if self.product_dao.create_product(new_prod):
                messagebox.showinfo("Success", "Product added")
                self._clear_form_values()
                self.load_products()
        except ValueError as ve:
            messagebox.showerror("Error", str(ve))

    def _save_update(self):
        if self.editing_id is None:
            return
        name, desc, price, stock = self.p_name.get().strip(), self.p_desc.get().strip(), self.p_price.get().strip(), self.p_stock.get().strip()
        try:
            price, stock = float(price), int(stock)
        except ValueError:
            return messagebox.showerror("Error", "Price & stock must be numbers")
        if not name:
            return messagebox.showerror("Error", "Name required")
        cat_name = self.p_cat.get()
        cats = self.category_dao.get_all_categories()
        cat_id = next((c[0] for c in cats if c[1] == cat_name), None)
        if cat_id is None:
            return messagebox.showerror("Error", "Category not found")

        img_path = getattr(self, 'selected_img_path', None)  # may be None → keep old blob
        updated = Product.for_update(product_id=self.editing_id, category_id=cat_id,
                                     name=name, description=desc, price=price, stock=stock, image=img_path)
        try:
            if self.product_dao.update_product(updated):
                messagebox.showinfo("Success", "Product updated")
                self._switch_to_add_mode()
                self.load_products()
        except ValueError as ve:
            messagebox.showerror("Error", str(ve))

    def _confirm_delete(self):
        if self.editing_id is None:
            return
        if messagebox.askyesno("Confirm", "Delete this product permanently?"):
            if self.product_dao.delete_product(self.editing_id):
                messagebox.showinfo("Success", "Product deleted")
                self._switch_to_add_mode()
                self.load_products()

    def load_products(self):
        self.products_lb.delete(0, tk.END)
        for pr in self.product_dao.get_all_products():
            self.products_lb.insert(tk.END, f"ID:{pr.id} | {pr.name} | ₱{pr.price:.2f} | Stock: {pr.stock}")

    # -------------------- categories --------------------
    def show_categories(self):
        self.clear_content()
        self.highlight_button(self.categories_btn)
        ctk.CTkLabel(self.content_frame, text="🏷️ Category Management",
                     font=ctk.CTkFont(size=20, weight="bold")).pack(pady=15)

        # ---------- form ----------
        self.cat_form_frame = ctk.CTkFrame(self.content_frame)
        self.cat_form_frame.pack(fill="x", padx=20, pady=10)
        self._build_category_form()
        self._switch_cat_to_add_mode()

        # ---------- list ----------
        ctk.CTkLabel(self.content_frame, text="Existing Categories (click to edit)",
                     font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(15, 5))

        list_frame = ctk.CTkFrame(self.content_frame)
        list_frame.pack(fill="both", expand=True, padx=20, pady=10)
        scroll = ctk.CTkScrollableFrame(list_frame, height=180)
        scroll.pack(fill="both", expand=True, padx=10, pady=10)

        self.cat_lb = tk.Listbox(scroll, font=("Arial", 11), selectmode=tk.SINGLE, height=6)
        self.cat_lb.pack(fill="both", expand=True, padx=5, pady=5)
        self.cat_lb.bind("<<ListboxSelect>>", self._on_category_select)

        bar = ctk.CTkFrame(list_frame)
        bar.pack(fill="x", padx=10, pady=10)
        ctk.CTkButton(bar, text="🔄 Refresh", command=self.load_cat, width=120, height=35).pack(side="left", padx=5)

        self.load_cat()

    # ---------- category form construction ----------
    def _build_category_form(self):
        self.cat_form_title = ctk.CTkLabel(self.cat_form_frame, text="Add New Category",
                                           font=ctk.CTkFont(size=14, weight="bold"))
        self.cat_form_title.grid(row=0, column=0, columnspan=2, pady=10, sticky="w")

        ctk.CTkLabel(self.cat_form_frame, text="Name:", font=ctk.CTkFont(size=12)) \
            .grid(row=1, column=0, padx=10, pady=8, sticky="w")
        self.cat_name_entry = ctk.CTkEntry(self.cat_form_frame, placeholder_text="Enter category name", width=250)
        self.cat_name_entry.grid(row=1, column=1, padx=10, pady=8)

        ctk.CTkLabel(self.cat_form_frame, text="Description:", font=ctk.CTkFont(size=12)) \
            .grid(row=2, column=0, padx=10, pady=8, sticky="w")
        self.cat_desc_entry = ctk.CTkEntry(self.cat_form_frame, placeholder_text="Enter description (optional)", width=250)
        self.cat_desc_entry.grid(row=2, column=1, padx=10, pady=8)

        self.cat_btn_bar = ctk.CTkFrame(self.cat_form_frame, fg_color="transparent")
        self.cat_btn_bar.grid(row=3, column=0, columnspan=2, pady=20)

    # ---------- category form modes ----------
    def _switch_cat_to_add_mode(self):
        self.cat_form_title.configure(text="Add New Category")
        for w in self.cat_btn_bar.winfo_children():
            w.destroy()
        ctk.CTkButton(self.cat_btn_bar, text="➕ Add Category", command=self.add_cat,
                      width=200, height=35, font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color="#2e7d32", hover_color="#1b5e20").pack()
        self._clear_cat_form()
        self.editing_cat_id = None

    def _switch_cat_to_update_mode(self, cat):
        # cat = tuple (id, name, description)
        self.cat_form_title.configure(text=f"Update / Delete Category  (ID {cat[0]})")
        for w in self.cat_btn_bar.winfo_children():
            w.destroy()

        ctk.CTkButton(self.cat_btn_bar, text="💾 Save Changes", command=self._save_cat_update,
                      width=150, height=35, font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color="#ed6c02", hover_color="#e65100").pack(side="left", padx=5)
        ctk.CTkButton(self.cat_btn_bar, text="🗑️ Delete", command=self._confirm_cat_delete,
                      width=120, height=35, font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color="#d32f2f", hover_color="#b71c1c").pack(side="left", padx=5)
        ctk.CTkButton(self.cat_btn_bar, text="❌ Cancel", command=self._switch_cat_to_add_mode,
                      width=100, height=35, font=ctk.CTkFont(size=13, weight="bold"),
                      fg_color="#666666", hover_color="#555555").pack(side="left", padx=5)

        # CLEAR FIRST, then fill fields
        self._clear_cat_form()
        self.cat_name_entry.insert(0, cat[1])
        self.cat_desc_entry.insert(0, cat[2] or "")
        self.editing_cat_id = cat[0]

    # ---------- category form helpers ----------
    def _clear_cat_form(self):
        self.cat_name_entry.delete(0, tk.END)
        self.cat_desc_entry.delete(0, tk.END)

    def _on_category_select(self, _evt):
        sel = self.cat_lb.curselection()
        if not sel:
            return
        cid = int(self.cat_lb.get(sel[0]).split("ID:")[1].split("|")[0].strip())
        cat = self.category_dao.get_category_by_id(cid)
        if cat:
            self._switch_cat_to_update_mode(cat)

    # ---------- category CRUD actions ----------
    def add_cat(self):
        name, desc = self.cat_name_entry.get().strip(), self.cat_desc_entry.get().strip()
        if not name:
            return messagebox.showerror("Error", "Category name required")
        if self.category_dao.create_category(name, desc or None):
            messagebox.showinfo("Success", "Category added")
            self._clear_cat_form()
            self.load_cat()

    def _save_cat_update(self):
        if self.editing_cat_id is None:
            return
        name, desc = self.cat_name_entry.get().strip(), self.cat_desc_entry.get().strip()
        if not name:
            return messagebox.showerror("Error", "Category name required")
        if self.category_dao.update_category(self.editing_cat_id, name, desc or None):
            messagebox.showinfo("Success", "Category updated")
            self._switch_cat_to_add_mode()
            self.load_cat()

    def _confirm_cat_delete(self):
        if self.editing_cat_id is None:
            return
        if messagebox.askyesno("Confirm", "Delete this category permanently?"):
            if self.category_dao.delete_category(self.editing_cat_id):
                messagebox.showinfo("Success", "Category deleted")
                self._switch_cat_to_add_mode()
                self.load_cat()

    def load_cat(self):
        self.cat_lb.delete(0, tk.END)
        for c in self.category_dao.get_all_categories():
            self.cat_lb.insert(tk.END, f"🏷️ ID:{c[0]} | {c[1]}")

    # -------------------- orders --------------------
    def show_orders(self):
        self.clear_content()
        self.highlight_button(self.orders_btn)
        ctk.CTkLabel(self.content_frame, text="📋 Order Management",
                     font=ctk.CTkFont(size=20, weight="bold")).pack(pady=15)
        frame = ctk.CTkFrame(self.content_frame)
        frame.pack(fill="both", expand=True, padx=20, pady=10)
        scroll = ctk.CTkScrollableFrame(frame, height=300)
        scroll.pack(fill="both", expand=True, padx=10, pady=10)
        self.orders_lb = tk.Listbox(scroll, font=("Arial", 11), selectmode=tk.SINGLE, height=12)
        self.orders_lb.pack(fill="both", expand=True, padx=5, pady=5)
        bar = ctk.CTkFrame(frame)
        bar.pack(fill="x", padx=10, pady=10)
        ctk.CTkButton(bar, text="🔄 Refresh", command=self.load_orders, width=120, height=35).pack(side="left", padx=5)
        ctk.CTkLabel(bar, text="Update Status:", font=ctk.CTkFont(size=12)).pack(side="left", padx=10)
        self.stat_var = ctk.StringVar(value="pending")
        ctk.CTkComboBox(bar, values=["pending", "paid", "shipped", "delivered"], variable=self.stat_var, width=130) \
            .pack(side="left", padx=5)
        ctk.CTkButton(bar, text="✅ Update Status", command=self.update_order_status,
                      width=140, height=35, fg_color="#2e7d32", hover_color="#1b5e20").pack(side="left", padx=5)
        self.load_orders()

    def load_orders(self):
        self.orders_lb.delete(0, tk.END)
        for o in self.order_dao.get_all_orders():
            icon = {"pending": "⏳", "paid": "💳", "shipped": "🚚", "delivered": "✅"}.get(o.status, "📦")
            self.orders_lb.insert(tk.END,
                                  f"{icon} Order #{o.id} | User ID:{o.user_id} | ₱{o.total_amount:.2f} | {o.status.upper()}")

    def update_order_status(self):
        sel = self.orders_lb.curselection()
        if not sel:
            return messagebox.showerror("Error", "Select an order")
        oid = int(self.orders_lb.get(sel[0]).split("Order #")[1].split("|")[0].strip())
        st = self.stat_var.get()
        if self.order_dao.update_order_status(oid, st):
            messagebox.showinfo("Success", "Order status updated")
            self.load_orders()

    # -------------------- analytics --------------------
    def show_analytics(self):
        self.main_frame.destroy()
        AnalyticsDashboard(self.parent, self.user)