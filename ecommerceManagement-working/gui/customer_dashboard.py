import tkinter as tk
from tkinter import messagebox, simpledialog
import customtkinter as ctk
from dao.user_dao import UserDAO
from dao.product_dao import ProductDAO
from dao.category_dao import CategoryDAO
from dao.order_dao import OrderDAO
from gui.cart import CartWindow
from utils.image_utils import ImageUtils
from PIL import Image, ImageTk


class CustomerDashboard:
    def __init__(self, parent, user):
        self.parent = parent
        self.user = user
        self.user_dao = UserDAO()
        self.product_dao = ProductDAO()
        self.category_dao = CategoryDAO()
        self.order_dao = OrderDAO()
        self.cart = []  # cart items

        # ---------- window ----------
        self.parent.title(f"Customer Dashboard – {user.name}")
        self.parent.state('zoomed')          # Windows / Linux
        self.parent.bind('<Escape>', self._toggle_maximize)
        #self.parent.geometry("1100x750")
        #self.parent.minsize(1000, 700)

        # ---------- main ----------
        self.main_frame = ctk.CTkFrame(parent, corner_radius=15)
        self.main_frame.pack(pady=15, padx=15, fill="both", expand=True)

        # ---------- header ----------
        header = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        header.pack(side="top", fill="x", padx=15, pady=(15, 5))
        ctk.CTkLabel(header, text=f"Welcome, {user.name}!",
                     font=ctk.CTkFont(size=18, weight="bold")).pack(side="left", padx=10)
        self.cart_ind = ctk.CTkLabel(header, text="🛒 Cart (0)",
                                     font=ctk.CTkFont(size=14, weight="bold"))
        self.cart_ind.pack(side="left", padx=20)
        ctk.CTkButton(header, text="Logout", command=self.logout,
                      width=100, fg_color="#d32f2f", hover_color="#b71c1c").pack(side="right", padx=10)

        # ---------- nav ----------
        nav = ctk.CTkFrame(self.main_frame, height=60)
        nav.pack(side="top", fill="x", padx=15, pady=10)
        btn_cfg = {"width": 150, "height": 40, "font": ctk.CTkFont(size=13, weight="bold"), "corner_radius": 8}

        self.prod_btn = ctk.CTkButton(nav, text="🛍️ Browse Products", command=self.show_products, **btn_cfg)
        self.prod_btn.pack(side="left", padx=5)
        self.cart_btn = ctk.CTkButton(nav, text="🛒 View Cart", command=self.show_cart,
                                      fg_color="#f57c00", hover_color="#ef6c00", **btn_cfg)
        self.cart_btn.pack(side="left", padx=5)
        self.ord_btn = ctk.CTkButton(nav, text="📦 My Orders", command=self.show_orders, **btn_cfg)
        self.ord_btn.pack(side="left", padx=5)

        # ---------- content ----------
        self.content_frame = ctk.CTkFrame(self.main_frame, corner_radius=10)
        self.content_frame.pack(fill="both", expand=True, padx=15, pady=(5, 15))

        self.show_products()
        self.update_cart_ind()

    def _toggle_maximize(self, _evt=None):
        s = self.parent.wm_state()
        self.parent.wm_state('normal' if s == 'zoomed' else 'zoomed')

    # -------------------- generic helpers --------------------
    def logout(self):
        if messagebox.askyesno("Confirm Logout", "Are you sure you want to logout?"):
            from gui.login import LoginWindow
            self.main_frame.destroy()
            LoginWindow(self.parent)

    def update_cart_ind(self):
        total = sum(it['quantity'] for it in self.cart)
        self.cart_ind.configure(text=f"🛒 Cart ({total})")

    def highlight_button(self, active):
        for b in (self.prod_btn, self.cart_btn, self.ord_btn):
            if b == self.cart_btn:
                b.configure(fg_color=("#f57c00", "#ef6c00") if b == active else ("#f57c00", "#ef6c00"))
            else:
                b.configure(fg_color=("#3B8ED0", "#1F6AA5") if b == active else ("#3a7ebf", "#1f538d"))

    def clear_content(self):
        for w in self.content_frame.winfo_children():
            w.destroy()

    # -------------------- products --------------------
    def show_products(self):
        self.clear_content()
        self.highlight_button(self.prod_btn)

        # title + search/filter
        top = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        top.pack(fill="x", padx=20, pady=(15, 10))
        ctk.CTkLabel(top, text="🛍️ Browse Products", font=ctk.CTkFont(size=20, weight="bold")).pack(side="left")

        filt = ctk.CTkFrame(self.content_frame)
        filt.pack(fill="x", padx=20, pady=10)

        # search
        search_frm = ctk.CTkFrame(filt, fg_color="transparent")
        search_frm.pack(side="left", padx=10, pady=10)
        ctk.CTkLabel(search_frm, text="🔍 Search:", font=ctk.CTkFont(size=12)).pack(side="left", padx=5)
        self.search_ent = ctk.CTkEntry(search_frm, placeholder_text="Search products...", width=250)
        self.search_ent.pack(side="left", padx=5)
        self.search_ent.bind("<Return>", lambda e: self.search_products())
        ctk.CTkButton(search_frm, text="Search", command=self.search_products, width=80, height=32).pack(side="left", padx=5)
        ctk.CTkButton(search_frm, text="Clear", command=self.clear_search, width=70, height=32,
                      fg_color="#666666", hover_color="#555555").pack(side="left", padx=5)

        # category filter
        cat_frm = ctk.CTkFrame(filt, fg_color="transparent")
        cat_frm.pack(side="left", padx=10, pady=10)
        ctk.CTkLabel(cat_frm, text="🏷️ Category:", font=ctk.CTkFont(size=12)).pack(side="left", padx=5)
        cats = self.category_dao.get_all_categories()
        cat_names = ["All"] + [c[1] for c in cats]
        self.cat_var = ctk.StringVar(value="All")
        ctk.CTkComboBox(cat_frm, values=cat_names, variable=self.cat_var,
                        command=lambda x: self.filter_products(), width=180).pack(side="left", padx=5)

        # products grid
        container = ctk.CTkFrame(self.content_frame)
        container.pack(fill="both", expand=True, padx=20, pady=10)
        self.scrollable_frame = ctk.CTkScrollableFrame(container)
        self.scrollable_frame.pack(fill="both", expand=True, padx=5, pady=5)
        self.load_products()

    def clear_search(self):
        self.search_ent.delete(0, tk.END)
        self.cat_var.set("All")
        self.load_products()

    def load_products(self):
        prods = self.product_dao.get_all_products()
        self.display_products(prods)

    def search_products(self):
        term = self.search_ent.get().strip()
        prods = self.product_dao.get_products_by_name(term) if term else self.product_dao.get_all_products()
        self.display_products(prods)

    def filter_products(self):
        sel = self.cat_var.get()
        if sel == "All" or not sel:
            prods = self.product_dao.get_all_products()
        else:
            cats = self.category_dao.get_all_categories()
            cat_id = next((c[0] for c in cats if c[1] == sel), None)
            prods = self.product_dao.get_products_by_category(cat_id) if cat_id else []
        self.display_products(prods)

    def display_products(self, products):
        # clear
        for w in self.scrollable_frame.winfo_children():
            w.destroy()
        if not products:
            ctk.CTkLabel(self.scrollable_frame, text="No products found", font=ctk.CTkFont(size=16)).pack(pady=50)
            return

        # grid 3 columns
        row_frm = None
        col = 0
        for i, p in enumerate(products):
            if col == 0:
                row_frm = ctk.CTkFrame(self.scrollable_frame, fg_color="transparent")
                row_frm.pack(fill="x", padx=5, pady=5)

            card = ctk.CTkFrame(row_frm, corner_radius=10, border_width=2)
            card.pack(side="left", padx=8, pady=8, fill="both", expand=True)

            # ---------- IMAGE (BLOB) → CTkImage (no warning) ----------
            ctk_img = ImageUtils.blob_to_ctk_image(p.image, (120, 120))
            if ctk_img:
                img_lbl = ctk.CTkLabel(card, image=ctk_img, text="")
                img_lbl.image = ctk_img     # keep reference
            else:
                img_lbl = ctk.CTkLabel(card, text="📦", font=ctk.CTkFont(size=60), height=120)
            img_lbl.pack(pady=10)
            # -----------------------------------------------------------

            ctk.CTkLabel(card, text=p.name, font=ctk.CTkFont(size=14, weight="bold"), wraplength=200).pack(pady=(5, 2))
            if p.description:
                ctk.CTkLabel(card, text=p.description[:50] + "..." if len(p.description) > 50 else p.description,
                             wraplength=180, text_color="gray60").pack(pady=2)
            ctk.CTkLabel(card, text=f"₱{p.price:.2f}", font=ctk.CTkFont(size=16, weight="bold"),
                         text_color="#2e7d32").pack(pady=5)
            if p.stock > 0:
                ctk.CTkLabel(card, text=f"✅ In Stock: {p.stock}", text_color="green").pack(pady=2)
                btn = ctk.CTkButton(card, text="🛒 Add to Cart", command=lambda pr=p: self.add_to_cart(pr),
                                    width=160, height=35, font=ctk.CTkFont(size=12, weight="bold"),
                                    fg_color="#2e7d32", hover_color="#1b5e20")
            else:
                ctk.CTkLabel(card, text="❌ Out of Stock", text_color="red").pack(pady=2)
                btn = ctk.CTkButton(card, text="Out of Stock", width=160, height=35,
                                    font=ctk.CTkFont(size=12, weight="bold"), state="disabled")
            btn.pack(pady=10, padx=10)

            col += 1
            if col >= 3:
                col = 0

    def add_to_cart(self, product):
        if product.stock <= 0:
            return messagebox.showerror("Error", f"{product.name} is out of stock!")
        # already in cart?
        for it in self.cart:
            if it['product'].id == product.id:
                max_add = product.stock - it['quantity']
                if max_add <= 0:
                    return messagebox.showwarning("Limit Reached",
                                                  f"You already have the max available quantity of {product.name} in cart!")
                qty = simpledialog.askinteger("Add More",
                                              f"How many more {product.name} would you like to add?\n(Available: {max_add})",
                                              minvalue=1, maxvalue=max_add, parent=self.parent)
                if qty:
                    it['quantity'] += qty
                    self.update_cart_ind()
                    messagebox.showinfo("Success", f"Added {qty} more {product.name} to cart!")
                return
        # new item
        qty = simpledialog.askinteger("Add to Cart",
                                      f"How many {product.name} would you like to add?\n(Available: {product.stock})",
                                      minvalue=1, maxvalue=product.stock, parent=self.parent)
        if qty:
            self.cart.append({"product": product, "quantity": qty})
            self.update_cart_ind()
            messagebox.showinfo("Success", f"Added {qty} {product.name} to cart!")

    # -------------------- cart --------------------
    def show_cart(self):
        if not self.cart:
            messagebox.showinfo("Empty Cart", "Your cart is empty! Browse products to add items.")
            return
        win = ctk.CTkToplevel(self.parent)
        win.title("Shopping Cart")
        win.geometry("700x600")
        win.grab_set()
        CartWindow(win, self.user, self.cart, self.order_dao, self.product_dao, self.cart_updated)

    def cart_updated(self):
        self.update_cart_ind()
        if hasattr(self, 'scrollable_frame') and self.scrollable_frame.winfo_exists():
            self.load_products()

    # -------------------- orders --------------------
    def show_orders(self):
        self.clear_content()
        self.highlight_button(self.ord_btn)
        ctk.CTkLabel(self.content_frame, text="📦 My Order History",
                     font=ctk.CTkFont(size=20, weight="bold")).pack(pady=15)

        split = ctk.CTkFrame(self.content_frame)
        split.pack(fill="both", expand=True, padx=20, pady=10)

        # left – list
        left = ctk.CTkFrame(split)
        left.pack(side="left", fill="both", expand=True, padx=(10, 5), pady=10)
        ctk.CTkLabel(left, text="Your Orders", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=10)
        scroll = ctk.CTkScrollableFrame(left, height=400)
        scroll.pack(fill="both", expand=True, padx=10, pady=5)
        self.orders_lb = tk.Listbox(scroll, font=("Arial", 11), selectmode=tk.SINGLE, height=15)
        self.orders_lb.pack(fill="both", expand=True, padx=5, pady=5)

        # right – details
        right = ctk.CTkFrame(split)
        right.pack(side="right", fill="both", expand=True, padx=(5, 10), pady=10)
        ctk.CTkLabel(right, text="Order Details", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=10)
        det_scroll = ctk.CTkScrollableFrame(right, height=400)
        det_scroll.pack(fill="both", expand=True, padx=10, pady=5)
        self.det_txt = tk.Text(det_scroll, height=20, font=("Arial", 10), wrap=tk.WORD)
        self.det_txt.pack(fill="both", expand=True, padx=5, pady=5)

        # refresh
        bar = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        bar.pack(fill="x", padx=10, pady=10)
        ctk.CTkButton(bar, text="🔄 Refresh Orders", command=self.load_orders, width=150, height=35).pack()

        self.load_orders()

    def load_orders(self):
        self.orders_lb.delete(0, tk.END)
        orders = self.order_dao.get_orders_by_user(self.user.id)
        if not orders:
            self.orders_lb.insert(tk.END, "No orders yet")
            return
        for o in orders:
            icon = {"pending": "⏳", "paid": "💳", "shipped": "🚚", "delivered": "✅"}.get(o.status, "📦")
            self.orders_lb.insert(tk.END, f"{icon} Order #{o.id} | ₱{o.total_amount:.2f} | {o.status.upper()}")
        self.orders_lb.bind("<<ListboxSelect>>", self.show_order_details)

    def show_order_details(self, _evt):
        sel = self.orders_lb.curselection()
        if not sel:
            return
        info = self.orders_lb.get(sel[0])
        if "No orders yet" in info:
            return
        oid = int(info.split("Order #")[1].split("|")[0].strip())
        orders = self.order_dao.get_orders_by_user(self.user.id)
        order = next((o for o in orders if o.id == oid), None)
        if not order:
            return
        items = self.order_dao.get_order_items(oid)

        self.det_txt.delete(1.0, tk.END)
        status_icon = {"pending": "⏳ Pending", "paid": "💳 Paid", "shipped": "🚚 Shipped", "delivered": "✅ Delivered"}.get(order.status, "📦 Unknown")
        txt = f"Order #{oid}\n" + "=" * 40 + f"\n\nStatus: {status_icon}\nOrder Date: {order.order_date}\nTotal Amount: ₱{order.total_amount:.2f}\n\nItems:\n" + "-" * 40
        for it in items:
            pr = self.product_dao.get_product_by_id(it.product_id)
            pn = pr.name if pr else "Unknown Product"
            txt += f"\n• {pn}\n  Quantity: {it.quantity}\n  Price: ₱{it.price:.2f}\n  Subtotal: ₱{it.quantity * it.price:.2f}"
        txt += "\n" + "=" * 40 + f"\nGrand Total: ₱{order.total_amount:.2f}"
        self.det_txt.insert(tk.END, txt)