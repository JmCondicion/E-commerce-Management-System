import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from dao.order_dao import OrderDAO
from dao.product_dao import ProductDAO


class CartWindow:
    def __init__(self, parent, user, cart, order_dao, product_dao, callback):
        self.parent = parent
        self.user = user
        self.cart = cart
        self.order_dao = order_dao
        self.product_dao = product_dao
        self.callback = callback
        
        # Configure parent window
        self.parent.title("🛒 Shopping Cart")
        self.parent.geometry("750x650")
        self.parent.minsize(700, 600)
        
        # Create main frame
        self.main_frame = ctk.CTkFrame(parent, corner_radius=15)
        self.main_frame.pack(pady=20, padx=20, fill="both", expand=True)
        
        # Title with icon
        title_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        title_frame.pack(pady=15)
        
        title = ctk.CTkLabel(
            title_frame, 
            text="🛒 Your Shopping Cart", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title.pack()
        
        subtitle = ctk.CTkLabel(
            title_frame,
            text=f"Customer: {user.name}",
            font=ctk.CTkFont(size=12),
            text_color="gray60"
        )
        subtitle.pack(pady=(5, 0))
        
        # Cart items section
        items_label = ctk.CTkLabel(
            self.main_frame,
            text="Cart Items",
            font=ctk.CTkFont(size=14, weight="bold")
        )
        items_label.pack(pady=(10, 5))
        
        cart_frame = ctk.CTkFrame(self.main_frame)
        cart_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        # Scrollable frame for cart items
        self.scrollable_frame = ctk.CTkScrollableFrame(cart_frame)
        self.scrollable_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Summary section
        summary_frame = ctk.CTkFrame(self.main_frame, corner_radius=10, border_width=2)
        summary_frame.pack(fill="x", padx=15, pady=10)
        
        # Item count
        self.items_count_label = ctk.CTkLabel(
            summary_frame,
            text="Total Items: 0",
            font=ctk.CTkFont(size=13)
        )
        self.items_count_label.pack(side="left", padx=15, pady=10)
        
        # Total amount
        self.total_label = ctk.CTkLabel(
            summary_frame, 
            text="Total: ₱0.00", 
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#2e7d32"
        )
        self.total_label.pack(side="left", padx=15, pady=10)
        
        # Action buttons
        buttons_frame = ctk.CTkFrame(summary_frame, fg_color="transparent")
        buttons_frame.pack(side="right", padx=15, pady=10)
        
        clear_cart_btn = ctk.CTkButton(
            buttons_frame,
            text="🗑️ Clear Cart",
            command=self.clear_cart,
            width=120,
            height=35,
            fg_color="#666666",
            hover_color="#555555"
        )
        clear_cart_btn.pack(side="left", padx=5)
        
        checkout_btn = ctk.CTkButton(
            buttons_frame, 
            text="💳 Checkout", 
            command=self.checkout,
            width=120,
            height=35,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#2e7d32",
            hover_color="#1b5e20"
        )
        checkout_btn.pack(side="left", padx=5)
        
        close_btn = ctk.CTkButton(
            buttons_frame,
            text="❌ Close",
            command=self.close_window,
            width=100,
            height=35,
            fg_color="#d32f2f",
            hover_color="#b71c1c"
        )
        close_btn.pack(side="left", padx=5)
        
        # Load cart items
        self.load_cart_items()

    def close_window(self):
        """Close the cart window"""
        self.parent.destroy()

    def clear_cart(self):
        """Clear all items from cart"""
        if not self.cart:
            messagebox.showinfo("Empty Cart", "Your cart is already empty!")
            return
        
        if messagebox.askyesno("Confirm", "Are you sure you want to clear all items from your cart?"):
            self.cart.clear()
            self.load_cart_items()
            messagebox.showinfo("Success", "Cart cleared!")

    def load_cart_items(self):
        """Load and display cart items"""
        # Clear existing widgets
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        
        if not self.cart:
            empty_frame = ctk.CTkFrame(self.scrollable_frame, fg_color="transparent")
            empty_frame.pack(expand=True, pady=80)
            
            empty_icon = ctk.CTkLabel(
                empty_frame,
                text="🛒",
                font=ctk.CTkFont(size=60)
            )
            empty_icon.pack()
            
            empty_label = ctk.CTkLabel(
                empty_frame,
                text="Your cart is empty!",
                font=ctk.CTkFont(size=16)
            )
            empty_label.pack(pady=10)
            
            empty_hint = ctk.CTkLabel(
                empty_frame,
                text="Browse products and add items to your cart",
                font=ctk.CTkFont(size=12),
                text_color="gray60"
            )
            empty_hint.pack()
            
            # Update summary
            self.items_count_label.configure(text="Total Items: 0")
            self.total_label.configure(text="Total: ₱0.00")
            return
        
        total = 0.0
        total_items = 0
        
        for i, item in enumerate(self.cart):
            product = item['product']
            quantity = item['quantity']
            item_total = float(product.price * quantity)
            total += item_total
            total_items += quantity
            
            # Create item card
            item_card = ctk.CTkFrame(self.scrollable_frame, corner_radius=10, border_width=2)
            item_card.pack(fill="x", padx=5, pady=8)
            
            # Main content frame
            content_frame = ctk.CTkFrame(item_card, fg_color="transparent")
            content_frame.pack(fill="x", padx=15, pady=15)
            
            # Left side - Product info
            info_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
            info_frame.pack(side="left", fill="x", expand=True)
            
            # Product name with icon
            name_label = ctk.CTkLabel(
                info_frame, 
                text=f"📦 {product.name}", 
                font=ctk.CTkFont(size=14, weight="bold"),
                anchor="w"
            )
            name_label.pack(anchor="w", pady=(0, 5))
            
            # Price info
            price_frame = ctk.CTkFrame(info_frame, fg_color="transparent")
            price_frame.pack(anchor="w")
            
            price_label = ctk.CTkLabel(
                price_frame,
                text=f"₱{float(product.price):.2f} × {quantity} = ₱{item_total:.2f}",
                font=ctk.CTkFont(size=13),
                text_color="#2e7d32"
            )
            price_label.pack(side="left")
            
            # Stock info
            stock_label = ctk.CTkLabel(
                info_frame,
                text=f"Available stock: {product.stock}",
                font=ctk.CTkFont(size=11),
                text_color="gray60"
            )
            stock_label.pack(anchor="w", pady=(5, 0))
            
            # Right side - Quantity controls and remove button
            controls_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
            controls_frame.pack(side="right")
            
            # Quantity controls
            qty_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
            qty_frame.pack(pady=(0, 10))
            
            ctk.CTkLabel(
                qty_frame, 
                text="Quantity:",
                font=ctk.CTkFont(size=12)
            ).pack(side="left", padx=(0, 10))
            
            # Decrease button
            decrease_btn = ctk.CTkButton(
                qty_frame,
                text="−",
                command=lambda idx=i: self.decrease_quantity(idx),
                width=35,
                height=35,
                font=ctk.CTkFont(size=16, weight="bold"),
                fg_color="#666666",
                hover_color="#555555"
            )
            decrease_btn.pack(side="left", padx=2)
            
            # Quantity display
            quantity_label = ctk.CTkLabel(
                qty_frame,
                text=str(quantity),
                font=ctk.CTkFont(size=14, weight="bold"),
                width=40
            )
            quantity_label.pack(side="left", padx=5)
            
            # Increase button
            increase_btn = ctk.CTkButton(
                qty_frame,
                text="+",
                command=lambda idx=i: self.increase_quantity(idx),
                width=35,
                height=35,
                font=ctk.CTkFont(size=16, weight="bold"),
                fg_color="#2e7d32",
                hover_color="#1b5e20"
            )
            increase_btn.pack(side="left", padx=2)
            
            # Remove button
            remove_btn = ctk.CTkButton(
                controls_frame, 
                text="🗑️ Remove", 
                command=lambda idx=i: self.remove_from_cart(idx),
                width=120,
                height=35,
                fg_color="#d32f2f",
                hover_color="#b71c1c"
            )
            remove_btn.pack()
        
        # Update summary
        self.items_count_label.configure(text=f"Total Items: {total_items}")
        self.total_label.configure(text=f"Total: ₱{total:.2f}")

    def increase_quantity(self, index):
        """Increase quantity of an item"""
        if index >= len(self.cart):
            return
        
        product = self.cart[index]['product']
        current_qty = self.cart[index]['quantity']
        
        if current_qty >= product.stock:
            messagebox.showwarning(
                "Stock Limit", 
                f"Cannot add more. Only {product.stock} {product.name} available in stock!"
            )
            return
        
        self.cart[index]['quantity'] += 1
        self.load_cart_items()

    def decrease_quantity(self, index):
        """Decrease quantity of an item"""
        if index >= len(self.cart):
            return
        
        if self.cart[index]['quantity'] > 1:
            self.cart[index]['quantity'] -= 1
            self.load_cart_items()
        else:
            # If quantity is 1, ask if they want to remove it
            if messagebox.askyesno("Remove Item", "Quantity is 1. Remove this item from cart?"):
                self.remove_from_cart(index)

    def update_quantity(self, index, quantity_var):
        """Update the quantity of an item in the cart"""
        try:
            new_quantity = int(quantity_var.get())
            if new_quantity <= 0:
                messagebox.showerror("Error", "Quantity must be greater than 0")
                return
            
            product = self.cart[index]['product']
            if new_quantity > product.stock:
                messagebox.showerror("Error", f"Only {product.stock} {product.name} in stock!")
                return
            
            self.cart[index]['quantity'] = new_quantity
            self.load_cart_items()
        except ValueError:
            messagebox.showerror("Error", "Please enter a valid number")

    def remove_from_cart(self, index):
        """Remove an item from the cart"""
        if index >= len(self.cart):
            return
        
        product_name = self.cart[index]['product'].name
        if messagebox.askyesno("Confirm Remove", f"Remove {product_name} from cart?"):
            del self.cart[index]
            self.load_cart_items()
            messagebox.showinfo("Removed", f"{product_name} removed from cart")

    def checkout(self):
        """Process the checkout"""
        if not self.cart:
            messagebox.showerror("Error", "Your cart is empty!")
            return
        
        # Check if all items have sufficient stock
        for item in self.cart:
            product = item['product']
            # Refresh product to get latest stock
            fresh_product = self.product_dao.get_product_by_id(product.id)
            if fresh_product and item['quantity'] > fresh_product.stock:
                messagebox.showerror(
                    "Insufficient Stock", 
                    f"Sorry, only {fresh_product.stock} {product.name} available. Please update your cart."
                )
                # Update the cart with fresh stock info
                item['product'] = fresh_product
                self.load_cart_items()
                return
        
        # Calculate total
        total = sum(float(item['product'].price * item['quantity']) for item in self.cart)
        
        # Show confirmation dialog
        item_list = "\n".join([
            f"• {item['product'].name} x{item['quantity']} = ₱{float(item['product'].price * item['quantity']):.2f}"
            for item in self.cart
        ])
        
        confirm_message = f"Confirm your order:\n\n{item_list}\n\nTotal: ₱{total:.2f}\n\nProceed with checkout?"
        
        if not messagebox.askyesno("Confirm Order", confirm_message):
            return
        
        # Prepare order items
        order_items = []
        for item in self.cart:
            order_items.append({
                'product_id': item['product'].id,
                'quantity': item['quantity'],
                'price': float(item['product'].price)
            })
        
        # Create order
        order_id = self.order_dao.create_order(self.user.id, total, order_items)
        
        if order_id:
            messagebox.showinfo(
                "Order Successful! 🎉", 
                f"Order #{order_id} placed successfully!\n\nTotal: ₱{total:.2f}\n\nThank you for your order!"
            )
            self.cart.clear()
            self.parent.destroy()
            if self.callback:
                self.callback()
        else:
            messagebox.showerror("Error", "Failed to place order. Please try again.")
