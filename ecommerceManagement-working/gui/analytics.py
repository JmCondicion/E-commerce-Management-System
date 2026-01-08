import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from dao.order_dao import OrderDAO
from dao.product_dao import ProductDAO


class AnalyticsDashboard:
    def __init__(self, parent, user):
        self.parent = parent
        self.user = user
        self.order_dao = OrderDAO()
        self.product_dao = ProductDAO()

        # Configure parent window
        self.parent.title(f"Analytics Dashboard - {user.name}")
        self.parent.geometry("1100x750")
        self.parent.minsize(1000, 700)

        # Create main frame
        self.main_frame = ctk.CTkFrame(parent, corner_radius=15)
        self.main_frame.pack(pady=15, padx=15, fill="both", expand=True)

        # Create header frame
        self.header_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        self.header_frame.pack(side="top", fill="x", padx=15, pady=(15, 5))

        title_label = ctk.CTkLabel(
            self.header_frame,
            text="📊 Analytics Dashboard",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(side="left", padx=10)

        # Create navigation frame
        self.nav_frame = ctk.CTkFrame(self.main_frame, height=60)
        self.nav_frame.pack(side="top", fill="x", padx=15, pady=10)

        # Navigation buttons
        btn_config = {
            "width": 150,
            "height": 40,
            "font": ctk.CTkFont(size=13, weight="bold"),
            "corner_radius": 8
        }

        self.sales_btn = ctk.CTkButton(
            self.nav_frame,
            text="📈 Sales Overview",
            command=self.show_sales,
            **btn_config
        )
        self.sales_btn.pack(side="left", padx=5, pady=10)

        self.products_btn = ctk.CTkButton(
            self.nav_frame,
            text="🏆 Top Products",
            command=self.show_top_products,
            **btn_config
        )
        self.products_btn.pack(side="left", padx=5, pady=10)

        self.back_btn = ctk.CTkButton(
            self.nav_frame,
            text="🔙 Back to Admin",
            command=self.go_back,
            fg_color="#666666",
            hover_color="#555555",
            **btn_config
        )
        self.back_btn.pack(side="right", padx=5, pady=10)

        # Create content frame
        self.content_frame = ctk.CTkFrame(self.main_frame, corner_radius=10)
        self.content_frame.pack(fill="both", expand=True, padx=15, pady=(5, 15))

        # Show initial view (sales overview)
        self.show_sales()

    # ---------- Helpers ----------
    def highlight_button(self, active_btn):
        buttons = [self.sales_btn, self.products_btn]
        for btn in buttons:
            if btn == active_btn:
                btn.configure(fg_color=("#3B8ED0", "#1F6AA5"))
            else:
                btn.configure(fg_color=("#3a7ebf", "#1f538d"))

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    # ---------- Sales Overview ----------
    def show_sales(self):
        self.clear_content()
        self.highlight_button(self.sales_btn)

        title_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        title_frame.pack(pady=15)

        ctk.CTkLabel(
            title_frame,
            text="📈 Sales Analytics",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack()

        ctk.CTkLabel(
            title_frame,
            text="Overview of sales performance over time",
            font=ctk.CTkFont(size=12),
            text_color="gray60"
        ).pack(pady=(5, 0))

        charts_frame = ctk.CTkFrame(self.content_frame)
        charts_frame.pack(fill="both", expand=True, padx=15, pady=10)

        sales_data = self.order_dao.get_sales_report()

        if not sales_data:
            self._show_no_data(charts_frame, "📊", "No sales data available")
            return

        dates = [row[0] for row in sales_data]
        orders_count = [row[1] for row in sales_data]
        revenue = [float(row[2]) for row in sales_data]

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 8))
        fig.patch.set_facecolor('#2b2b2b')

        # Orders plot
        ax1.plot(dates, orders_count, marker='o', color='#4fc3f7', linewidth=2, markersize=8)
        ax1.set_title('Daily Orders Count', fontsize=14, fontweight='bold', color='white', pad=15)
        ax1.set_xlabel('Date', fontsize=11, color='white')
        ax1.set_ylabel('Number of Orders', fontsize=11, color='white')
        ax1.grid(True, alpha=0.3, linestyle='--')
        ax1.tick_params(axis='x', rotation=45, colors='white')
        ax1.tick_params(axis='y', colors='white')
        ax1.set_facecolor('#1e1e1e')
        for spine in ax1.spines.values():
            spine.set_color('white')

        # Revenue plot
        ax2.plot(dates, revenue, marker='s', color='#66bb6a', linewidth=2, markersize=8)
        ax2.set_title('Daily Revenue', fontsize=14, fontweight='bold', color='white', pad=15)
        ax2.set_xlabel('Date', fontsize=11, color='white')
        ax2.set_ylabel('Revenue (₱)', fontsize=11, color='white')
        ax2.grid(True, alpha=0.3, linestyle='--')
        ax2.tick_params(axis='x', rotation=45, colors='white')
        ax2.tick_params(axis='y', colors='white')
        ax2.set_facecolor('#1e1e1e')
        for spine in ax2.spines.values():
            spine.set_color('white')

        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, charts_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

        self._build_summary_cards(sales_data)

    # ---------- Top Products ----------
    def show_top_products(self):
        self.clear_content()
        self.highlight_button(self.products_btn)

        title_frame = ctk.CTkFrame(self.content_frame, fg_color="transparent")
        title_frame.pack(pady=15)

        ctk.CTkLabel(
            title_frame,
            text="🏆 Top Selling Products",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack()

        ctk.CTkLabel(
            title_frame,
            text="Best performing products by quantity sold",
            font=ctk.CTkFont(size=12),
            text_color="gray60"
        ).pack(pady=(5, 0))

        chart_frame = ctk.CTkFrame(self.content_frame)
        chart_frame.pack(fill="both", expand=True, padx=15, pady=10)

        top_products = self.order_dao.get_top_selling_products()

        if not top_products:
            self._show_no_data(chart_frame, "🏆", "No product sales data available")
            return

        product_names = [row[0] for row in top_products]
        quantities_sold = [int(row[1]) for row in top_products]

        fig, ax = plt.subplots(figsize=(11, 7))
        fig.patch.set_facecolor('#2b2b2b')

        colors = plt.cm.viridis([0.8, 0.6, 0.4, 0.3, 0.2, 0.15, 0.1, 0.05, 0.03, 0.01][:len(product_names)])
        bars = ax.barh(product_names, quantities_sold, color=colors, edgecolor='white', linewidth=1.5)

        ax.set_title('Top Selling Products', fontsize=16, fontweight='bold', color='white', pad=20)
        ax.set_xlabel('Quantity Sold', fontsize=12, color='white', fontweight='bold')
        ax.set_ylabel('Product Name', fontsize=12, color='white', fontweight='bold')
        ax.grid(axis='x', linestyle='--', alpha=0.3)
        ax.set_facecolor('#1e1e1e')
        ax.tick_params(colors='white')
        for spine in ax.spines.values():
            spine.set_color('white')

        # Value labels on bars
        for bar, value in zip(bars, quantities_sold):
            width = bar.get_width()
            ax.text(
                width + float(max(quantities_sold)) * 0.01,
                bar.get_y() + bar.get_height() / 2,
                f'{value}',
                ha='left',
                va='center',
                fontweight='bold',
                color='white',
                fontsize=11
            )

        plt.tight_layout()

        canvas = FigureCanvasTkAgg(fig, chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    # ---------- Utility ----------
    def _show_no_data(self, master, emoji, main_text):
        frame = ctk.CTkFrame(master, fg_color="transparent")
        frame.pack(expand=True, pady=80)

        ctk.CTkLabel(frame, text=emoji, font=ctk.CTkFont(size=60)).pack()
        ctk.CTkLabel(frame, text=main_text, font=ctk.CTkFont(size=16)).pack(pady=10)
        ctk.CTkLabel(
            frame,
            text="Data will appear here once orders are placed",
            font=ctk.CTkFont(size=12),
            text_color="gray60"
        ).pack()

    def _build_summary_cards(self, sales_data):
        orders_count = [row[1] for row in sales_data]
        revenue = [float(row[2]) for row in sales_data]

        total_orders = sum(orders_count)
        total_revenue = sum(revenue)
        avg_order_value = total_revenue / total_orders if total_orders else 0

        summary_frame = ctk.CTkFrame(self.content_frame, corner_radius=10)
        summary_frame.pack(fill="x", padx=15, pady=10)

        container = ctk.CTkFrame(summary_frame, fg_color="transparent")
        container.pack(fill="x", padx=15, pady=15)

        for label, value, color in [
            ("📦 Total Orders", str(total_orders), None),
            ("💰 Total Revenue", f"₱{total_revenue:.2f}", "#66bb6a"),
            ("📊 Avg. Order Value", f"₱{avg_order_value:.2f}", "#4fc3f7")
        ]:
            card = ctk.CTkFrame(container, corner_radius=8)
            card.pack(side="left", fill="x", expand=True, padx=5)
            ctk.CTkLabel(card, text=label.split()[0], font=ctk.CTkFont(size=30)).pack(pady=(10, 5))
            ctk.CTkLabel(card, text=" ".join(label.split()[1:]), font=ctk.CTkFont(size=12), text_color="gray60").pack()
            ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=24, weight="bold"), text_color=color).pack(pady=(5, 10))

    # ---------- Navigation ----------
    def go_back(self):
        from gui.admin_dashboard import AdminDashboard
        self.main_frame.destroy()
        AdminDashboard(self.parent, self.user)