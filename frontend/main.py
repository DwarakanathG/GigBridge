
import customtkinter as ctk
from tkinter import messagebox, filedialog
from PIL import Image
import io
from concurrent.futures import ThreadPoolExecutor
from tkinter import TclError

from api_client import (
    get_gigs, create_gig, update_gig, delete_gig, create_order,
    get_buyer_orders, get_seller_orders, update_order_status,
    create_seller_profile, get_seller_profile,
    add_seller_skill, get_seller_skills,
    add_portfolio_item, get_portfolio_items,
    upload_portfolio_media, get_portfolio_media
)
from login import login, register


# =========================================================
# GIGBRIDGE - PREMIUM DESIGN SYSTEM
# =========================================================

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")

BG = "#F3F7F4"
WHITE = "#FFFFFF"
GREEN = "#16734A"
GREEN_DARK = "#105C3A"
GREEN_HOVER = "#21865B"
GREEN_LIGHT = "#E5F2E9"
SAGE = "#DCEADF"
TEXT = "#20372A"
MUTED = "#7C8D81"
BORDER = "#E2EAE4"
CARD = "#FFFFFF"
PRICE = "#168451"
RED = "#C84E58"


class GigBridgeApp(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("GigBridge | Freelance Marketplace")
        self.geometry("1250x780")
        self.minsize(1000, 650)
        self.configure(fg_color=BG)

        self.current_user = None
        self.gig_load_job = None
        self._scroll_frames = []
        self._scroll_deltas = {}
        self._api_executor = ThreadPoolExecutor(
            max_workers=4,
            thread_name_prefix="gigbridge-api"
        )
        self._closed = False
        self.protocol("WM_DELETE_WINDOW", self._close_app)

        # Bind one wheel sequence. Shift is read from event.state so a shifted
        # wheel gesture cannot invoke this handler twice.
        self.bind_all("<MouseWheel>", self._on_global_mousewheel, add="+")

        # Linux scrolling support
        self.bind_all("<Button-4>", self._on_linux_mousewheel, add="+")
        self.bind_all("<Button-5>", self._on_linux_mousewheel, add="+")

        self.show_auth_screen()

    # =====================================================
    # SMALL REUSABLE UI HELPERS
    # =====================================================

    def make_label(self, parent, text, size=14,
                   color=TEXT, weight="normal", **kwargs):

        return ctk.CTkLabel(
            parent,
            text=text,
            font=("Segoe UI", size, weight),
            text_color=color,
            **kwargs
        )

    
    
    def make_button(self, parent, text, command,
                    height=44, width=None, **kwargs):

        button_options = {
            "text": text,
            "command": command,
            "height": height,
            "fg_color": GREEN,
            "hover_color": GREEN_DARK,
            "text_color": WHITE,
            "corner_radius": 10,
            "font": ("Segoe UI", 14, "bold")
        }

        if width is not None:
            button_options["width"] = width

        # Allow individual buttons (for example, Delete Gig) to override
        # the reusable default styling.
        button_options.update(kwargs)

        return ctk.CTkButton(parent, **button_options)



    def make_entry(self, parent, placeholder, show=None):

        return ctk.CTkEntry(
            parent,
            placeholder_text=placeholder,
            placeholder_text_color="#98A79C",
            height=48,
            fg_color="#F8FAF8",
            text_color=TEXT,
            border_width=1,
            border_color=BORDER,
            corner_radius=10,
            font=("Segoe UI", 14),
            show=show
        )

    # =====================================================
    # TOUCHPAD / MOUSE WHEEL SCROLLING
    # =====================================================

    def _close_app(self):
        self._closed = True
        self._api_executor.shutdown(wait=False, cancel_futures=True)
        self.destroy()

    def run_api_call(self, operation, on_success, on_error=None):
        """Run network work off-thread and deliver callbacks on Tk's thread."""
        future = self._api_executor.submit(operation)

        def poll_result():
            if self._closed:
                return
            try:
                if not self.winfo_exists():
                    return
            except TclError:
                return

            if not future.done():
                self.after(40, poll_result)
                return

            try:
                result = future.result()
            except Exception as error:
                if on_error:
                    on_error(error)
            else:
                on_success(result)

        self.after(40, poll_result)

    @staticmethod
    def _widget_exists(widget):
        try:
            return widget is not None and bool(widget.winfo_exists())
        except (TclError, AttributeError):
            return False

    def register_scroll_frame(self, scroll_frame):
        """Register a CTkScrollableFrame for Windows touchpad/mouse scrolling."""
        if scroll_frame not in self._scroll_frames:
            self._scroll_frames.append(scroll_frame)
        self._scroll_deltas.setdefault(scroll_frame, 0.0)
        scroll_frame.bind("<Destroy>", self._on_scroll_frame_destroy, add="+")

    def _on_scroll_frame_destroy(self, event):
        self._unregister_scroll_frame(event.widget)

    def _unregister_scroll_frame(self, frame):
        if frame in self._scroll_frames:
            self._scroll_frames.remove(frame)
        self._scroll_deltas.pop(frame, None)

    def _scroll_frame_for_widget(self, widget):
        """Prefer Tk's event target ancestry, including nested scroll areas."""
        for frame in reversed(self._scroll_frames):
            if not self._widget_exists(frame):
                self._unregister_scroll_frame(frame)
                continue

            current = widget
            while current is not None:
                try:
                    if current is frame._parent_canvas:
                        return frame
                    current = current.master
                except (TclError, AttributeError):
                    break
        return None

    def _get_scroll_frame_at_pointer(self, x_root, y_root):
        """
        Find the scrollable frame whose actual canvas is under the pointer.

        CTkScrollableFrame's content widgets are children of its internal
        _parent_frame, not direct children of the CTkScrollableFrame object.
        Therefore walking the widget.master chain is unreliable.
        """
        for scroll_frame in reversed(tuple(self._scroll_frames)):
            try:
                if not scroll_frame.winfo_exists():
                    self._scroll_frames.remove(scroll_frame)
                    self._scroll_deltas.pop(scroll_frame, None)
                    continue

                canvas = scroll_frame._parent_canvas
                if not canvas.winfo_exists():
                    continue

                left = canvas.winfo_rootx()
                top = canvas.winfo_rooty()
                right = left + canvas.winfo_width()
                bottom = top + canvas.winfo_height()

                if left <= x_root <= right and top <= y_root <= bottom:
                    return scroll_frame
            except Exception:
                continue

        return None

    def _on_global_mousewheel(self, event):
        """Route each Windows wheel/touchpad event to the frame under it."""
        delta = getattr(event, "delta", 0)
        target_frame = self._scroll_frame_for_widget(
            getattr(event, "widget", None)
        )
        if target_frame is None:
            target_frame = self._get_scroll_frame_at_pointer(
                getattr(event, "x_root", -1), getattr(event, "y_root", -1)
            )

        if target_frame is None:
            return

        if not delta:
            return "break"

        canvas = target_frame._parent_canvas

        # Preserve fractional deltas. Precision touchpads often emit
        # smaller deltas than a traditional mouse wheel.
        accumulated = self._scroll_deltas.get(target_frame, 0.0)
        accumulated += float(delta)

        # Windows mouse wheel convention: positive delta scrolls up.
        # Keep the remainder so repeated small touchpad deltas add up.
        units = int(accumulated / 30.0)

        if units:
            self._scroll_deltas[target_frame] = accumulated - (units * 30.0)
            try:
                shift_pressed = bool(getattr(event, "state", 0) & 0x0001)
                if shift_pressed and canvas.xview() != (0.0, 1.0):
                    canvas.xview_scroll(-units, "units")
                else:
                    canvas.yview_scroll(-units, "units")
            except TclError:
                self._scroll_deltas.pop(target_frame, None)
        else:
            self._scroll_deltas[target_frame] = accumulated

        return "break"

    def _on_linux_mousewheel(self, event):
        """Support Button-4 / Button-5 on Linux systems."""
        target_frame = self._get_scroll_frame_at_pointer(
            event.x_root, event.y_root
        )

        if target_frame is not None:
            units = -3 if event.num == 4 else 3
            try:
                target_frame._parent_canvas.yview_scroll(units, "units")
            except Exception:
                pass
            return "break"

    # =====================================================
    # AUTHENTICATION SCREEN
    # =====================================================

    def show_auth_screen(self):

        for widget in self.winfo_children():
            widget.destroy()

        self.configure(fg_color="#EFF5F0")

        # Decorative left-side branding panel
        self.auth_side = ctk.CTkFrame(
            self,
            fg_color=GREEN_DARK,
            corner_radius=0
        )
        self.auth_side.place(
            relx=0,
            rely=0,
            relwidth=0.48,
            relheight=1
        )

        self.make_label(
            self.auth_side,
            "GigBridge.",
            42,
            WHITE,
            "bold"
        ).place(relx=0.12, rely=0.12)

        self.make_label(
            self.auth_side,
            "WORK SMART.\nGROW FURTHER.",
            34,
            WHITE,
            "bold",
            justify="left"
        ).place(relx=0.12, rely=0.36)

        self.make_label(
            self.auth_side,
            "A marketplace built for independent talent\n"
            "and people looking for great work.",
            15,
            "#D6EADF",
            justify="left"
        ).place(relx=0.12, rely=0.54)

        self.make_label(
            self.auth_side,
            "DISCOVER  •  CREATE  •  CONNECT",
            11,
            "#B7D8C3",
            "bold"
        ).place(relx=0.12, rely=0.88)

        # Right-side authentication area
        self.auth_area = ctk.CTkFrame(
            self,
            fg_color="#EFF5F0",
            corner_radius=0
        )
        self.auth_area.place(
            relx=0.48,
            rely=0,
            relwidth=0.52,
            relheight=1
        )

        self.auth_frame = ctk.CTkFrame(
            self.auth_area,
            width=440,
            fg_color=WHITE,
            corner_radius=20,
            border_width=1,
            border_color=BORDER
        )
        self.auth_frame.place(
            relx=0.5,
            rely=0.53,
            anchor="center"
        )

        self.auth_mode = ctk.CTkSegmentedButton(
            self.auth_frame,
            values=["Login", "Register"],
            command=self.build_auth_form,
            height=43,
            selected_color=GREEN,
            selected_hover_color=GREEN_DARK,
            unselected_color=GREEN_LIGHT,
            unselected_hover_color=SAGE,
            text_color=TEXT,
            font=("Segoe UI", 14, "bold")
        )
        self.auth_mode.pack(
            fill="x",
            padx=35,
            pady=(30, 20)
        )
        self.auth_mode.set("Login")

        self.auth_form = ctk.CTkFrame(
            self.auth_frame,
            fg_color="transparent"
        )
        self.auth_form.pack(
            fill="x",
            padx=35,
            pady=(0, 30)
        )

        self.build_auth_form("Login")

        # Subtle slide-up entrance animation
        self.animate_auth_card()

    def animate_auth_card(self, step=0):

        positions = [
            0.57, 0.565, 0.56, 0.555,
            0.55, 0.545, 0.54, 0.535, 0.53
        ]

        if step < len(positions):
            self.auth_frame.place_configure(
                rely=positions[step]
            )

            self.after(
                22,
                lambda: self.animate_auth_card(step + 1)
            )

    def build_auth_form(self, mode):

        for widget in self.auth_form.winfo_children():
            widget.destroy()

        self.auth_fields = {}

        if mode == "Login":
            heading = "Welcome back!"
            subtitle = "Sign in to continue your journey."
        else:
            heading = "Create your account"
            subtitle = "Join GigBridge and start growing."

        self.make_label(
            self.auth_form,
            heading,
            25,
            TEXT,
            "bold"
        ).pack(anchor="w", pady=(0, 5))

        self.make_label(
            self.auth_form,
            subtitle,
            13,
            MUTED
        ).pack(anchor="w", pady=(0, 20))

        if mode == "Register":

            self.add_auth_field(
                "name",
                "Full Name",
                "Enter your full name"
            )

        self.add_auth_field(
            "email",
            "Email Address",
            "you@example.com"
        )

        self.add_auth_field(
            "password",
            "Password",
            "Enter your password",
            show="*"
        )

        if mode == "Register":

            self.make_label(
                self.auth_form,
                "Account Type",
                13,
                TEXT,
                "bold"
            ).pack(anchor="w", pady=(12, 7))

            self.auth_role = ctk.CTkOptionMenu(
                self.auth_form,
                values=["BUYER", "SELLER"],
                height=46,
                fg_color=GREEN,
                button_color=GREEN_DARK,
                button_hover_color=GREEN_HOVER,
                dropdown_fg_color=WHITE,
                dropdown_text_color=TEXT,
                font=("Segoe UI", 14)
            )
            self.auth_role.pack(fill="x")
            self.auth_role.set("SELLER")

        button_text = (
            "Sign In  →"
            if mode == "Login"
            else "Create Account  →"
        )

        self.auth_submit_button = self.make_button(
            self.auth_form,
            button_text,
            lambda: self.handle_auth(mode),
            height=50
        )
        self.auth_submit_button.pack(fill="x", pady=(23, 14))

        self.make_label(
            self.auth_form,
            "Your freelance workspace starts here.",
            11,
            MUTED
        ).pack()

    def add_auth_field(self, key, label, placeholder, show=None):

        self.make_label(
            self.auth_form,
            label,
            13,
            TEXT,
            "bold"
        ).pack(anchor="w", pady=(10, 7))

        field = self.make_entry(
            self.auth_form,
            placeholder,
            show
        )
        field.pack(fill="x")

        self.auth_fields[key] = field

    def handle_auth(self, mode):
        email = self.auth_fields["email"].get().strip()
        password = self.auth_fields["password"].get()

        if not email or not password:
            messagebox.showerror(
                "Missing Details", "Please enter your email and password."
            )
            return

        if mode == "Register":
            name = self.auth_fields["name"].get().strip()
            role = self.auth_role.get()
            if not name:
                messagebox.showerror("Missing Details", "Please enter your full name.")
                return
            if len(password) < 8:
                messagebox.showerror(
                    "Invalid Password", "Password must contain at least 8 characters."
                )
                return
            operation = lambda: register(name, email, password, role)
        else:
            operation = lambda: login(email, password)

        button = self.auth_submit_button
        button.configure(state="disabled", text="Connecting...")

        def on_success(user):
            self.current_user = user
            self.show_marketplace()

        def on_error(error):
            if self._widget_exists(button):
                button.configure(state="normal", text=(
                    "Sign In  →" if mode == "Login" else "Create Account  →"
                ))
            messagebox.showerror("Authentication Failed", str(error))

        self.run_api_call(operation, on_success, on_error)

    def logout(self):

        self.current_user = None
        self.show_auth_screen()

    # =====================================================
    # MAIN MARKETPLACE
    # =====================================================

    def show_marketplace(self):

        for widget in self.winfo_children():
            widget.destroy()

        self.configure(fg_color=BG)

        self.create_sidebar()
        self.create_main_area()
        self.load_gigs()

    def create_sidebar(self):

        sidebar = ctk.CTkFrame(
            self,
            width=245,
            fg_color=WHITE,
            corner_radius=0,
            border_width=1,
            border_color=BORDER
        )
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        self.make_label(
            sidebar,
            "GigBridge.",
            29,
            GREEN,
            "bold"
        ).pack(anchor="w", padx=25, pady=(35, 4))

        self.make_label(
            sidebar,
            "FREELANCE MARKETPLACE",
            10,
            MUTED,
            "bold"
        ).pack(anchor="w", padx=27, pady=(0, 35))

        self.make_label(
            sidebar,
            "WORKSPACE",
            11,
            MUTED,
            "bold"
        ).pack(anchor="w", padx=25, pady=(0, 12))

        items = [
            ("⌂   Marketplace", self.show_marketplace),
            ("▤   My Gigs", self.show_marketplace),
            ("▣   My Orders", self.show_orders)
        ]

        if self.current_user.role == "SELLER":
            items.append(("◉   My Profile", self.show_seller_profile))

        for name, command in items:

            ctk.CTkButton(
                sidebar,
                text=name,
                anchor="w",
                height=46,
                fg_color="transparent",
                hover_color=GREEN_LIGHT,
                text_color=TEXT,
                corner_radius=9,
                font=("Segoe UI", 14),
                command=command
            ).pack(fill="x", padx=15, pady=4)

        # User profile section
        profile = ctk.CTkFrame(
            sidebar,
            fg_color="#F5F8F5",
            corner_radius=12
        )
        profile.pack(
            side="bottom",
            fill="x",
            padx=15,
            pady=(10, 20)
        )

        self.make_label(
            profile,
            self.current_user.name,
            14,
            TEXT,
            "bold"
        ).pack(anchor="w", padx=13, pady=(12, 2))

        self.make_label(
            profile,
            self.current_user.role,
            11,
            GREEN,
            "bold"
        ).pack(anchor="w", padx=13, pady=(0, 10))

        ctk.CTkButton(
            profile,
            text="Log out",
            height=35,
            fg_color="#FCEBEC",
            hover_color="#F5D9DC",
            text_color=RED,
            corner_radius=8,
            font=("Segoe UI", 12, "bold"),
            command=self.logout
        ).pack(fill="x", padx=10, pady=(0, 10))

    def create_main_area(self):

        self.main = ctk.CTkFrame(
            self,
            fg_color=BG,
            corner_radius=0
        )
        self.main.pack(
            side="left",
            fill="both",
            expand=True,
            padx=35,
            pady=28
        )

        # Header
        header = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )
        header.pack(fill="x", pady=(0, 25))

        header_left = ctk.CTkFrame(
            header,
            fg_color="transparent"
        )
        header_left.pack(side="left")

        self.make_label(
            header_left,
            "Explore Services",
            29,
            TEXT,
            "bold"
        ).pack(anchor="w")

        self.make_label(
            header_left,
            "Find the right talent for your next project.",
            13,
            MUTED
        ).pack(anchor="w", pady=(4, 0))

        if self.current_user.role == "SELLER":

            self.make_button(
                header,
                "+  Create a Gig",
                self.open_create_gig,
                height=45,
                width=165
            ).pack(side="right", pady=5)

        # Search section
        search_frame = ctk.CTkFrame(
            self.main,
            fg_color=WHITE,
            corner_radius=12,
            border_width=1,
            border_color=BORDER
        )
        search_frame.pack(fill="x", pady=(0, 23))

        self.search = ctk.CTkEntry(
            search_frame,
            placeholder_text="Search services, categories or keywords...",
            placeholder_text_color="#98A79C",
            height=48,
            fg_color=WHITE,
            text_color=TEXT,
            border_width=0,
            font=("Segoe UI", 14)
        )
        self.search.pack(
            side="left",
            fill="x",
            expand=True,
            padx=15,
            pady=4
        )

        ctk.CTkButton(
            search_frame,
            text="Search",
            width=105,
            height=40,
            fg_color=GREEN,
            hover_color=GREEN_DARK,
            corner_radius=9,
            font=("Segoe UI", 13, "bold"),
            command=self.load_gigs
        ).pack(side="right", padx=8, pady=8)

        # Marketplace status
        status_frame = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )
        status_frame.pack(fill="x", pady=(0, 12))

        self.make_label(
            status_frame,
            "Available Services",
            18,
            TEXT,
            "bold"
        ).pack(side="left")

        self.status = self.make_label(
            status_frame,
            "Loading...",
            12,
            MUTED
        )
        self.status.pack(side="right")

        self.gig_area = ctk.CTkScrollableFrame(
            self.main,
            fg_color="transparent",
            scrollbar_button_color="#B8CDBD",
            scrollbar_button_hover_color=GREEN
        )
        self.register_scroll_frame(self.gig_area)
        self.gig_area.pack(fill="both", expand=True)

    # =====================================================
    # GIG LOADING AND SEARCH
    # =====================================================

    def load_gigs(self):

        area = getattr(self, "gig_area", None)
        if not self._widget_exists(area):
            return

        if self.gig_load_job is not None:
            try:
                self.after_cancel(self.gig_load_job)
            except Exception:
                pass
            self.gig_load_job = None

        for widget in area.winfo_children():
            widget.destroy()

        self.status.configure(text="Loading services...")
        search_text = self.search.get().strip().lower()
        self._gig_request_id = getattr(self, "_gig_request_id", 0) + 1
        request_id = self._gig_request_id

        self.run_api_call(
            get_gigs,
            lambda gigs: self._show_gigs(area, request_id, search_text, gigs),
            lambda error: self._show_gig_load_error(area, request_id, error)
        )

    def _show_gigs(self, area, request_id, search_text, gigs):
        if (request_id != getattr(self, "_gig_request_id", None)
                or area is not getattr(self, "gig_area", None)
                or not self._widget_exists(area)):
            return

        if search_text:
            gigs = [
                gig for gig in gigs
                if search_text in str(gig.get("title", "")).lower()
                or search_text in str(gig.get("category", "")).lower()
                or search_text in str(gig.get("description", "")).lower()
            ]

        self.status.configure(text=f"{len(gigs)} services available")

        if not gigs:
            self.make_label(
                area, "No services found", 22, TEXT, "bold"
            ).pack(pady=(75, 8))
            self.make_label(
                area,
                "Try another search or publish your first gig.",
                13,
                MUTED
            ).pack()
            return

        self.gig_animation_index = 0
        self.gig_animation_data = gigs
        self._gig_animation_area = area
        self.animate_gig_cards()

    def _show_gig_load_error(self, area, request_id, error):
        if (request_id != getattr(self, "_gig_request_id", None)
                or area is not getattr(self, "gig_area", None)
                or not self._widget_exists(area)):
            return

        self.status.configure(text="Could not load services")
        self.make_label(
            area, "Couldn't connect to GigBridge.", 18, TEXT, "bold"
        ).pack(pady=(75, 8))
        self.make_label(
            area, "Check that the backend is running, then refresh.",
            13, MUTED
        ).pack()

    def animate_gig_cards(self):

        area = getattr(self, "_gig_animation_area", None)
        if area is not getattr(self, "gig_area", None) or not self._widget_exists(area):
            self.gig_load_job = None
            return

        if self.gig_animation_index >= len(self.gig_animation_data):
            return

        gig = self.gig_animation_data[
            self.gig_animation_index
        ]

        self.create_gig_card(gig)

        self.gig_animation_index += 1

        if self.gig_animation_index < len(self.gig_animation_data):
            self.gig_load_job = self.after(
                65,
                self.animate_gig_cards
            )
        else:
            self.gig_load_job = None

    # =====================================================
    # GIG CARD
    # =====================================================

    def create_gig_card(self, gig):

        card = ctk.CTkFrame(
            self.gig_area,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=BORDER
        )
        card.pack(fill="x", padx=3, pady=7)

        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=22, pady=20)

        left = ctk.CTkFrame(content, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True)

        self.make_label(
            left,
            gig.get("title", "Untitled Gig"),
            18,
            TEXT,
            "bold",
            anchor="w"
        ).pack(anchor="w")

        category = ctk.CTkLabel(
            left,
            text=gig.get("category", "General"),
            font=("Segoe UI", 11, "bold"),
            text_color=GREEN,
            fg_color=GREEN_LIGHT,
            corner_radius=6,
            padx=10,
            pady=5
        )
        category.pack(anchor="w", pady=(9, 8))

        self.make_label(
            left,
            gig.get("description", ""),
            13,
            MUTED,
            anchor="w",
            wraplength=650,
            justify="left"
        ).pack(anchor="w", pady=(0, 5))

        right = ctk.CTkFrame(
            content,
            fg_color="#F5F9F5",
            corner_radius=11
        )
        right.pack(side="right", padx=(18, 0), fill="y")

        self.make_label(
            right, "STARTING AT", 10, MUTED, "bold"
        ).pack(padx=18, pady=(13, 3))

        self.make_label(
            right,
            f"₹ {gig.get('price', '0')}",
            21,
            PRICE,
            "bold"
        ).pack(padx=18, pady=(0, 5))

        self.make_label(
            right,
            f"Seller #{gig.get('sellerId', '')}",
            11,
            MUTED
        ).pack(padx=18, pady=(0, 9))

        if self.current_user.role == "BUYER":
            self.make_button(
                right,
                "Place Order",
                lambda gid=gig.get("id"): self.place_gig_order(gid),
                height=36,
                width=130
            ).pack(padx=10, pady=(0, 7))

        if (
            self.current_user.role == "SELLER"
            and int(gig.get("sellerId", -1)) == int(self.current_user.id)
        ):
            self.make_button(
                right,
                "Edit Gig",
                lambda selected_gig=gig: self.open_edit_gig(selected_gig),
                height=34,
                width=130
            ).pack(padx=10, pady=(0, 7))

            self.make_button(
                right,
                "Delete Gig",
                lambda gid=gig.get("id"): self.confirm_delete_gig(gid),
                height=34,
                width=130,
                fg_color="#FCEBEC",
                hover_color="#F5D5D8",
                text_color=RED
            ).pack(padx=10, pady=(0, 7))

        self.make_button(
            right,
            "View Details",
            lambda selected_gig=gig: self.show_gig_details(selected_gig),
            height=36,
            width=130
        ).pack(padx=10, pady=(0, 11))

    def show_gig_details(self, gig):

        # Clear the existing main content, but preserve the sidebar.
        for widget in self.main.winfo_children():
            widget.destroy()

        header = ctk.CTkFrame(
            self.main,
            fg_color="transparent"
        )
        header.pack(fill="x", pady=(0, 20))

        self.make_button(
            header,
            "← Back to Marketplace",
            self.show_marketplace,
            height=40,
            width=190
        ).pack(side="left")

        details = ctk.CTkScrollableFrame(
            self.main,
            fg_color="transparent"
        )
        self.register_scroll_frame(details)
        details.pack(fill="both", expand=True)

        self.make_label(
            details,
            gig.get("title", "Untitled Gig"),
            28,
            TEXT,
            "bold"
        ).pack(anchor="w", pady=(10, 15))

        self.make_label(
            details,
            gig.get("category", "General"),
            13,
            GREEN,
            "bold"
        ).pack(anchor="w", pady=(0, 15))

        self.make_label(
            details,
            "About This Service",
            20,
            TEXT,
            "bold"
        ).pack(anchor="w", pady=(10, 8))

        self.make_label(
            details,
            gig.get("description", "No description available."),
            14,
            MUTED,
            anchor="w",
            justify="left",
            wraplength=850
        ).pack(anchor="w", pady=(0, 25))

        self.make_label(
            details,
            "Seller Information",
            20,
            TEXT,
            "bold"
        ).pack(anchor="w", pady=(0, 10))

        self.make_label(
            details,
            f"Seller #{gig.get('sellerId', 'Unknown')}",
            14,
            MUTED
        ).pack(anchor="w", pady=(0, 20))

        self.make_label(
            details,
            "Starting Price",
            18,
            TEXT,
            "bold"
        ).pack(anchor="w")

        self.make_label(
            details,
            f"₹ {gig.get('price', '0')}",
            26,
            PRICE,
            "bold"
        ).pack(anchor="w", pady=(5, 20))

        if self.current_user.role == "BUYER":
            self.make_button(
                details,
                "Place Order",
                lambda gid=gig.get("id"): self.place_gig_order(gid),
                height=45,
                width=180
            ).pack(anchor="w", pady=15)


    def place_gig_order(self, gig_id):

        if self.current_user.role != "BUYER":
            messagebox.showerror(
                "Access Denied",
                "Only buyer accounts can place orders."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Order",
            f"Place an order for Gig #{gig_id}?"
        )
        if not confirm:
            return

        try:
            order = create_order(gig_id, self.current_user.id)

            messagebox.showinfo(
                "Order Placed",
                f"Your order #{order.get('id')} has been placed successfully."
            )
            self.show_orders()

        except (ValueError, ConnectionError) as error:
            messagebox.showerror("Could Not Place Order", str(error))

        except Exception as error:
            messagebox.showerror("Unexpected Error", str(error))


    # =====================================================
    # CREATE GIG
    # =====================================================

    def open_create_gig(self):

        if self.current_user.role != "SELLER":

            messagebox.showerror(
                "Access Denied",
                "Only sellers can publish gigs."
            )
            return

        window = ctk.CTkToplevel(self)
        window.title("Create a Gig | GigBridge")
        window.geometry("500x650")
        window.resizable(False, False)
        window.configure(fg_color=BG)
        window.grab_set()

        ctk.CTkLabel(
            window,
            text="Create Your Gig",
            font=("Segoe UI", 27, "bold"),
            text_color=TEXT
        ).pack(pady=(30, 5))

        ctk.CTkLabel(
            window,
            text="Show buyers what you can offer.",
            font=("Segoe UI", 13),
            text_color=MUTED
        ).pack(pady=(0, 20))

        form = ctk.CTkFrame(
            window,
            fg_color=WHITE,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )
        form.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 25)
        )

        title = self.create_gig_field(
            form,
            "Gig Title",
            "Example: Professional Video Editing"
        )

        category = self.create_gig_field(
            form,
            "Category",
            "Example: Video Editing"
        )

        ctk.CTkLabel(
            form,
            text="Description",
            font=("Segoe UI", 13, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=25, pady=(13, 7))

        description = ctk.CTkTextbox(
            form,
            height=120,
            fg_color="#F8FAF8",
            text_color=TEXT,
            border_color=BORDER,
            border_width=1,
            corner_radius=9,
            font=("Segoe UI", 13)
        )
        description.pack(fill="x", padx=25)

        price = self.create_gig_field(
            form,
            "Price (INR)",
            "Enter your price"
        )

        def publish():

            try:

                title_value = title.get().strip()
                category_value = category.get().strip()
                description_value = description.get(
                    "1.0", "end"
                ).strip()

                if not all([
                    title_value,
                    category_value,
                    description_value
                ]):

                    messagebox.showerror(
                        "Missing Details",
                        "Please complete all gig details."
                    )
                    return

                gig_data = {
                    "sellerId": self.current_user.id,
                    "title": title_value,
                    "description": description_value,
                    "category": category_value,
                    "price": float(price.get())
                }

                if gig_data["price"] <= 0:
                    messagebox.showerror(
                        "Invalid Price",
                        "Price must be greater than zero."
                    )
                    return

                result = create_gig(gig_data)

                if result:

                    messagebox.showinfo(
                        "Published",
                        "Your gig has been published successfully!"
                    )

                    window.destroy()
                    self.load_gigs()

                else:

                    messagebox.showerror(
                        "Error",
                        "Could not publish your gig."
                    )

            except ValueError:

                messagebox.showerror(
                    "Invalid Input",
                    "Please enter a valid price."
                )

        self.make_button(
            form,
            "Publish Gig  →",
            publish,
            height=48
        ).pack(fill="x", padx=25, pady=22)

    def create_gig_field(self, parent, label, placeholder):

        ctk.CTkLabel(
            parent,
            text=label,
            font=("Segoe UI", 13, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=25, pady=(13, 7))

        field = self.make_entry(
            parent,
            placeholder
        )
        field.pack(fill="x", padx=25)

        return field


    def open_edit_gig(self, gig):

        # Frontend ownership check for the current desktop session.
        if (
            self.current_user.role != "SELLER"
            or int(gig.get("sellerId", -1)) != int(self.current_user.id)
        ):
            messagebox.showerror(
                "Access Denied",
                "You can only edit your own gigs."
            )
            return

        window = ctk.CTkToplevel(self)
        window.title("Edit Gig | GigBridge")
        window.geometry("500x650")
        window.resizable(False, False)
        window.configure(fg_color=BG)
        window.grab_set()

        ctk.CTkLabel(
            window,
            text="Edit Your Gig",
            font=("Segoe UI", 27, "bold"),
            text_color=TEXT
        ).pack(pady=(30, 5))

        ctk.CTkLabel(
            window,
            text="Update your service details.",
            font=("Segoe UI", 13),
            text_color=MUTED
        ).pack(pady=(0, 20))

        form = ctk.CTkFrame(
            window,
            fg_color=WHITE,
            corner_radius=15,
            border_width=1,
            border_color=BORDER
        )
        form.pack(fill="both", expand=True, padx=25, pady=(0, 25))

        title = self.create_gig_field(form, "Gig Title", "Enter gig title")
        title.insert(0, gig.get("title", ""))

        category = self.create_gig_field(form, "Category", "Enter category")
        category.insert(0, gig.get("category", ""))

        ctk.CTkLabel(
            form,
            text="Description",
            font=("Segoe UI", 13, "bold"),
            text_color=TEXT
        ).pack(anchor="w", padx=25, pady=(13, 7))

        description = ctk.CTkTextbox(
            form,
            height=120,
            fg_color="#F8FAF8",
            text_color=TEXT,
            border_color=BORDER,
            border_width=1,
            corner_radius=9,
            font=("Segoe UI", 13)
        )
        description.pack(fill="x", padx=25)
        description.insert("1.0", gig.get("description", ""))

        price = self.create_gig_field(form, "Price (INR)", "Enter price")
        price.insert(0, str(gig.get("price", "")))

        def save_changes():
            try:
                title_value = title.get().strip()
                category_value = category.get().strip()
                description_value = description.get("1.0", "end").strip()

                if not all([title_value, category_value, description_value]):
                    messagebox.showerror(
                        "Missing Details",
                        "Please complete all gig details.",
                        parent=window
                    )
                    return

                price_value = float(price.get())
                if price_value <= 0:
                    messagebox.showerror(
                        "Invalid Price",
                        "Price must be greater than zero.",
                        parent=window
                    )
                    return

                gig_data = {
                    "title": title_value,
                    "category": category_value,
                    "description": description_value,
                    "price": price_value
                }

                result = update_gig(gig["id"], gig_data)
                if result:
                    messagebox.showinfo(
                        "Gig Updated",
                        "Your gig has been updated successfully!",
                        parent=window
                    )
                    window.destroy()
                    self.load_gigs()

            except ValueError as error:
                messagebox.showerror(
                    "Invalid Input",
                    str(error) or "Please enter a valid price.",
                    parent=window
                )
            except ConnectionError as error:
                messagebox.showerror(
                    "Connection Error", str(error), parent=window
                )
            except Exception as error:
                messagebox.showerror(
                    "Unexpected Error", str(error), parent=window
                )

        self.make_button(
            form,
            "Save Changes  →",
            save_changes,
            height=48
        ).pack(fill="x", padx=25, pady=22)


    def confirm_delete_gig(self, gig_id):

        if self.current_user.role != "SELLER":
            messagebox.showerror(
                "Access Denied",
                "Only sellers can delete gigs."
            )
            return

        confirm = messagebox.askyesno(
            "Delete Gig",
            "Are you sure you want to delete this gig?\n\n"
            "This action cannot be undone."
        )
        if not confirm:
            return

        try:
            result = delete_gig(gig_id)
            if result:
                messagebox.showinfo(
                    "Gig Deleted",
                    "Your gig has been deleted successfully!"
                )
                self.load_gigs()

        except ValueError as error:
            messagebox.showerror("Could Not Delete Gig", str(error))
        except ConnectionError as error:
            messagebox.showerror("Connection Error", str(error))
        except Exception as error:
            messagebox.showerror("Unexpected Error", str(error))


    # =====================================================
    # SELLER PROFILE AND PORTFOLIO
    # =====================================================

    def show_seller_profile(self):
        if self.current_user.role != "SELLER":
            messagebox.showinfo(
                "Seller Profile",
                "A seller profile is available to seller accounts."
            )
            return

        for widget in self.main.winfo_children():
            widget.destroy()

        header = ctk.CTkFrame(self.main, fg_color="transparent")
        header.pack(fill="x", pady=(0, 18))

        self.make_label(
            header, "My Seller Profile", 28, TEXT, "bold"
        ).pack(anchor="w")

        self.make_label(
            header,
            "Build your professional identity and showcase your work.",
            13, MUTED
        ).pack(anchor="w", pady=(4, 0))

        self.profile_area = ctk.CTkScrollableFrame(
            self.main,
            fg_color="transparent",
            scrollbar_button_color="#B8CDBD",
            scrollbar_button_hover_color=GREEN
        )
        self.register_scroll_frame(self.profile_area)
        self.profile_area.pack(fill="both", expand=True)
        loading = self.make_label(
            self.profile_area, "Loading your profile...", 14, MUTED
        )
        loading.pack(anchor="w", padx=8, pady=20)
        area = self.profile_area

        def on_profile_loaded(profile):
            if not self._widget_exists(area) or area is not self.profile_area:
                return
            loading.destroy()
            if not profile:
                self.show_profile_setup_form()
                return
            self.current_seller_profile = profile
            self.render_seller_profile(profile)

        def on_profile_error(error):
            if not self._widget_exists(area) or area is not self.profile_area:
                return
            loading.configure(text="Could not load your profile. Please try again.")

        user_id = self.current_user.id
        self.run_api_call(
            lambda: get_seller_profile(user_id),
            on_profile_loaded,
            on_profile_error
        )

    def show_profile_setup_form(self):
        card = ctk.CTkFrame(
            self.profile_area,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=BORDER
        )
        card.pack(fill="x", padx=3, pady=8)

        self.make_label(
            card, "Create your seller profile", 21, TEXT, "bold"
        ).pack(anchor="w", padx=22, pady=(22, 5))

        self.make_label(
            card,
            "Tell buyers what you do and what makes your work valuable.",
            13, MUTED
        ).pack(anchor="w", padx=22, pady=(0, 14))

        title = self.create_gig_field(
            card, "Professional Title", "e.g. Professional Video Editor"
        )
        country = self.create_gig_field(
            card, "Country", "e.g. India"
        )

        self.make_label(
            card, "Experience Level", 13, TEXT, "bold"
        ).pack(anchor="w", padx=25, pady=(13, 7))

        experience = ctk.CTkOptionMenu(
            card,
            values=["Beginner", "Intermediate", "Expert"],
            fg_color=GREEN,
            button_color=GREEN_DARK,
            button_hover_color=GREEN_HOVER,
            height=42
        )
        experience.pack(fill="x", padx=25)
        experience.set("Intermediate")

        self.make_label(
            card, "About You", 13, TEXT, "bold"
        ).pack(anchor="w", padx=25, pady=(13, 7))

        description = ctk.CTkTextbox(
            card, height=115, fg_color="#F8FAF8",
            text_color=TEXT, border_color=BORDER,
            border_width=1, corner_radius=9,
            font=("Segoe UI", 13)
        )
        description.pack(fill="x", padx=25)

        def save_profile():
            payload = {
                "professionalTitle": title.get().strip(),
                "country": country.get().strip(),
                "experienceLevel": experience.get(),
                "description": description.get("1.0", "end").strip()
            }

            if not all(payload.values()):
                messagebox.showerror(
                    "Missing Details", "Please complete all profile fields."
                )
                return

            try:
                saved = create_seller_profile(
                    self.current_user.id, payload
                )
                if saved:
                    messagebox.showinfo(
                        "Profile Created", "Your seller profile has been saved."
                    )
                    self.show_seller_profile()
                else:
                    messagebox.showerror(
                        "Profile", "Could not save your profile."
                    )
            except (ValueError, ConnectionError) as error:
                messagebox.showerror("Could Not Save Profile", str(error))

        self.make_button(
            card, "Save Seller Profile  →", save_profile, height=47
        ).pack(fill="x", padx=25, pady=22)

    def render_seller_profile(self, profile):
        overview = ctk.CTkFrame(
            self.profile_area, fg_color=WHITE,
            corner_radius=14, border_width=1, border_color=BORDER
        )
        overview.pack(fill="x", padx=3, pady=(4, 12))

        self.make_label(
            overview,
            profile.get("professionalTitle", "Seller"),
            23, TEXT, "bold"
        ).pack(anchor="w", padx=22, pady=(20, 5))

        self.make_label(
            overview,
            f'{self.current_user.name}  •  '
            f'{profile.get("country", "Location not set")}  •  '
            f'{profile.get("experienceLevel", "Experience not set")}',
            12, GREEN, "bold"
        ).pack(anchor="w", padx=22, pady=(0, 12))

        self.make_label(
            overview,
            profile.get("description", "No profile description yet."),
            13, MUTED, anchor="w", justify="left",
            wraplength=800
        ).pack(anchor="w", padx=22, pady=(0, 20))

        section_header = ctk.CTkFrame(
            self.profile_area, fg_color="transparent"
        )
        section_header.pack(fill="x", padx=3, pady=(12, 7))

        self.make_label(
            section_header, "Skills", 20, TEXT, "bold"
        ).pack(side="left")

        self.make_button(
            section_header, "+ Add Skill",
            self.open_add_skill_dialog, height=36, width=115
        ).pack(side="right")

        skills_card = ctk.CTkFrame(
            self.profile_area, fg_color=WHITE,
            corner_radius=12, border_width=1, border_color=BORDER
        )
        skills_card.pack(fill="x", padx=3, pady=(0, 12))

        self.make_label(
            skills_card, "Loading skills...", 13, MUTED
        ).pack(anchor="w", padx=18, pady=16)
        self.run_api_call(
            lambda: get_seller_skills(profile.get("id")),
            lambda skills: self._render_skills(skills_card, skills),
            lambda error: self._render_section_error(skills_card, "Could not load skills.")
        )

        portfolio_header = ctk.CTkFrame(
            self.profile_area, fg_color="transparent"
        )
        portfolio_header.pack(fill="x", padx=3, pady=(12, 7))

        self.make_label(
            portfolio_header, "Portfolio", 20, TEXT, "bold"
        ).pack(side="left")

        self.make_button(
            portfolio_header, "+ Add Project",
            self.open_add_portfolio_dialog, height=36, width=125
        ).pack(side="right")

        self.portfolio_area = ctk.CTkFrame(
            self.profile_area, fg_color="transparent"
        )
        self.portfolio_area.pack(fill="x", padx=3, pady=(0, 18))

        self.profile_image_refs = []
        portfolio_area = self.portfolio_area
        loading = self.make_label(
            portfolio_area, "Loading portfolio...", 13, MUTED
        )
        loading.pack(anchor="w", padx=18, pady=16)
        self.run_api_call(
            lambda: get_portfolio_items(profile.get("id")),
            lambda items: self._render_portfolio_items(
                profile, portfolio_area, loading, items
            ),
            lambda error: self._render_section_error(
                portfolio_area, "Could not load portfolio projects."
            )
        )

    def _render_skills(self, container, skills):
        if not self._widget_exists(container):
            return
        for child in container.winfo_children():
            child.destroy()
        if not skills:
            self.make_label(
                container, "No skills added yet.", 13, MUTED
            ).pack(anchor="w", padx=18, pady=16)
            return

        chips = ctk.CTkFrame(container, fg_color="transparent")
        chips.pack(fill="x", padx=15, pady=15)
        for skill in skills:
            chip = ctk.CTkFrame(chips, fg_color=GREEN_LIGHT, corner_radius=8)
            chip.pack(side="left", padx=5, pady=5)
            self.make_label(
                chip,
                f'{skill.get("skillName", "Skill")}  ·  '
                f'{skill.get("proficiencyLevel", "")}',
                12, GREEN, "bold"
            ).pack(padx=11, pady=8)

    def _render_section_error(self, container, message):
        if not self._widget_exists(container):
            return
        for child in container.winfo_children():
            child.destroy()
        self.make_label(container, message, 13, RED).pack(
            anchor="w", padx=18, pady=16
        )

    def _render_portfolio_items(self, profile, area, loading, portfolio_items):
        if (not self._widget_exists(area)
                or area is not getattr(self, "portfolio_area", None)):
            return
        loading.destroy()
        if not portfolio_items:
            empty = ctk.CTkFrame(
                area, fg_color=WHITE,
                corner_radius=12, border_width=1, border_color=BORDER
            )
            empty.pack(fill="x")
            self.make_label(
                empty,
                "Your portfolio is waiting for its first project.",
                13, MUTED
            ).pack(padx=20, pady=24)
        else:
            for item in portfolio_items:
                self.create_portfolio_card(profile, item)

    def open_add_skill_dialog(self):
        profile = getattr(self, "current_seller_profile", None)
        if not profile:
            return

        window = ctk.CTkToplevel(self)
        window.title("Add Skill")
        window.geometry("420x330")
        window.resizable(False, False)
        window.configure(fg_color=BG)
        window.grab_set()

        self.make_label(
            window, "Add a Skill", 23, TEXT, "bold"
        ).pack(anchor="w", padx=25, pady=(25, 15))

        skill_name = self.make_entry(
            window, "e.g. Video Editing"
        )
        skill_name.pack(fill="x", padx=25, pady=8)

        level = ctk.CTkOptionMenu(
            window,
            values=["Beginner", "Intermediate", "Advanced", "Expert"],
            fg_color=GREEN,
            button_color=GREEN_DARK,
            button_hover_color=GREEN_HOVER,
            height=42
        )
        level.pack(fill="x", padx=25, pady=8)
        level.set("Intermediate")

        def save_skill():
            name = skill_name.get().strip()
            if not name:
                messagebox.showerror("Missing Skill", "Enter a skill name.")
                return
            try:
                add_seller_skill(profile.get("id"), name, level.get())
                window.destroy()
                self.show_seller_profile()
            except (ValueError, ConnectionError) as error:
                messagebox.showerror("Could Not Add Skill", str(error))

        self.make_button(
            window, "Save Skill", save_skill, height=45
        ).pack(fill="x", padx=25, pady=18)

    def open_add_portfolio_dialog(self):
        profile = getattr(self, "current_seller_profile", None)
        if not profile:
            return

        window = ctk.CTkToplevel(self)
        window.title("Add Portfolio Project")
        window.geometry("520x650")
        window.configure(fg_color=BG)
        window.grab_set()

        self.make_label(
            window, "Add Portfolio Project", 23, TEXT, "bold"
        ).pack(anchor="w", padx=25, pady=(22, 12))

        title = self.create_gig_field(
            window, "Project Title", "e.g. SaaS Product Animation"
        )
        category = self.create_gig_field(
            window, "Category", "e.g. Motion Graphics"
        )

        self.make_label(
            window, "Description", 13, TEXT, "bold"
        ).pack(anchor="w", padx=25, pady=(13, 7))

        description = ctk.CTkTextbox(
            window, height=105, fg_color="#F8FAF8",
            text_color=TEXT, border_color=BORDER,
            border_width=1, corner_radius=9
        )
        description.pack(fill="x", padx=25)

        project_url = self.create_gig_field(
            window, "Project URL (optional)", "https://..."
        )

        selected_file = {"path": None}
        file_label = self.make_label(
            window, "No image or video selected", 11, MUTED
        )
        file_label.pack(anchor="w", padx=25, pady=(12, 5))

        def choose_media():
            path = filedialog.askopenfilename(
                title="Choose portfolio image or video",
                filetypes=[
                    ("Images and videos", "*.png *.jpg *.jpeg *.webp *.mp4 *.webm *.mov"),
                    ("Images", "*.png *.jpg *.jpeg *.webp"),
                    ("Videos", "*.mp4 *.webm *.mov")
                ]
            )
            if path:
                selected_file["path"] = path
                file_label.configure(text=path.split("/")[-1])

        self.make_button(
            window, "Choose Image / Video", choose_media,
            height=38
        ).pack(fill="x", padx=25, pady=5)

        def save_project():
            values = {
                "title": title.get().strip(),
                "category": category.get().strip(),
                "description": description.get("1.0", "end").strip(),
                "projectUrl": project_url.get().strip(),
                "mediaPath": ""
            }

            if not values["title"] or not values["category"] or not values["description"]:
                messagebox.showerror(
                    "Missing Details",
                    "Enter the project title, category and description."
                )
                return

            try:
                created = add_portfolio_item(profile.get("id"), values)
                if selected_file["path"]:
                    upload_portfolio_media(
                        profile.get("id"),
                        created.get("id"),
                        selected_file["path"]
                    )
                window.destroy()
                messagebox.showinfo(
                    "Portfolio Updated", "Your project has been added."
                )
                self.show_seller_profile()
            except (ValueError, ConnectionError, OSError) as error:
                messagebox.showerror("Could Not Add Project", str(error))

        self.make_button(
            window, "Save Portfolio Project", save_project, height=46
        ).pack(fill="x", padx=25, pady=18)

    def create_portfolio_card(self, profile, item):
        card = ctk.CTkFrame(
            self.portfolio_area,
            fg_color=WHITE,
            corner_radius=13,
            border_width=1,
            border_color=BORDER
        )
        card.pack(fill="x", pady=7)

        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=15, pady=15)

        media_frame = ctk.CTkFrame(
            content, fg_color="#F0F5F1",
            corner_radius=9, width=180, height=125
        )
        media_frame.pack(side="left", padx=(0, 17))
        media_frame.pack_propagate(False)

        preview_label = self.make_label(
            media_frame, "Loading preview...", 12, MUTED
        )
        preview_label.pack(expand=True)
        profile_id = profile.get("id")
        item_id = item.get("id")

        def load_preview():
            media = get_portfolio_media(profile_id, item_id)
            image = None
            if media and media["content_type"].startswith("image/"):
                try:
                    image = Image.open(io.BytesIO(media["content"])).convert("RGB")
                    image.thumbnail((170, 115))
                except Exception:
                    image = None
            return media, image

        def show_preview(result):
            if not self._widget_exists(card):
                return
            media, image = result
            preview_label.destroy()
            if image is not None:
                photo = ctk.CTkImage(
                    light_image=image, dark_image=image, size=image.size
                )
                self.profile_image_refs.append(photo)
                ctk.CTkLabel(media_frame, text="", image=photo).pack(expand=True)
            else:
                label = (
                    "VIDEO" if media and media["content_type"].startswith("video/")
                    else "No Preview"
                )
                self.make_label(media_frame, label, 13, GREEN, "bold").pack(expand=True)

        def preview_error(error):
            if self._widget_exists(card):
                preview_label.configure(text="Preview unavailable", text_color=MUTED)

        self.run_api_call(load_preview, show_preview, preview_error)

        details = ctk.CTkFrame(content, fg_color="transparent")
        details.pack(side="left", fill="both", expand=True)

        self.make_label(
            details, item.get("title", "Untitled Project"),
            17, TEXT, "bold"
        ).pack(anchor="w")

        self.make_label(
            details, item.get("category", "Portfolio"),
            11, GREEN, "bold"
        ).pack(anchor="w", pady=(4, 6))

        self.make_label(
            details, item.get("description", ""),
            12, MUTED, anchor="w", justify="left",
            wraplength=550
        ).pack(anchor="w")

        if item.get("projectUrl"):
            self.make_label(
                details, item.get("projectUrl"),
                11, GREEN
            ).pack(anchor="w", pady=(7, 0))

    # =====================================================
    # ORDERS
    # =====================================================

    def show_orders(self):

        # Replace only the content area; keep the sidebar and logged-in session.
        for widget in self.main.winfo_children():
            widget.destroy()

        role = self.current_user.role

        header = ctk.CTkFrame(self.main, fg_color="transparent")
        header.pack(fill="x", pady=(0, 22))

        self.make_label(
            header,
            "My Orders",
            29,
            TEXT,
            "bold"
        ).pack(anchor="w")

        subtitle = (
            "Track the services you have ordered."
            if role == "BUYER"
            else "Manage orders received for your gigs."
        )
        self.make_label(
            header,
            subtitle,
            13,
            MUTED
        ).pack(anchor="w", pady=(4, 0))

        refresh_button = self.make_button(
            header,
            "Refresh",
            self.show_orders,
            height=40,
            width=110
        )
        refresh_button.pack(side="right", pady=4)

        self.order_area = ctk.CTkScrollableFrame(
            self.main,
            fg_color="transparent",
            scrollbar_button_color="#B8CDBD",
            scrollbar_button_hover_color=GREEN
        )
        self.register_scroll_frame(self.order_area)
        self.order_area.pack(fill="both", expand=True)
        area = self.order_area
        loading = self.make_label(
            area, "Loading your orders...", 14, MUTED
        )
        loading.pack(anchor="w", padx=12, pady=25)
        user_id = self.current_user.id
        fetch_orders = (
            lambda: get_buyer_orders(user_id)
            if role == "BUYER"
            else get_seller_orders(user_id)
        )
        self.run_api_call(
            fetch_orders,
            lambda orders: self._render_orders(area, role, loading, orders),
            lambda error: self._render_orders_error(area, loading)
        )

    def _render_orders(self, area, role, loading, orders):
        if area is not getattr(self, "order_area", None) or not self._widget_exists(area):
            return
        loading.destroy()
        if not orders:
            self.make_label(
                area,
                "No orders yet",
                22,
                TEXT,
                "bold"
            ).pack(pady=(75, 8))

            self.make_label(
                area,
                "Your orders will appear here when activity starts.",
                13,
                MUTED
            ).pack()
            return

        for order in orders:
            self.create_order_card(order, role)

    def _render_orders_error(self, area, loading):
        if area is not getattr(self, "order_area", None) or not self._widget_exists(area):
            return
        loading.configure(
            text="Could not load orders. Check the backend connection and refresh.",
            text_color=RED
        )

    def create_order_card(self, order, role):

        card = ctk.CTkFrame(
            self.order_area,
            fg_color=WHITE,
            corner_radius=14,
            border_width=1,
            border_color=BORDER
        )
        card.pack(fill="x", padx=3, pady=7)

        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=20, pady=17)

        left = ctk.CTkFrame(content, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True)

        self.make_label(
            left,
            f"Order #{order.get('id')}",
            17,
            TEXT,
            "bold"
        ).pack(anchor="w")

        other_party = (
            f"Seller #{order.get('sellerId')}"
            if role == "BUYER"
            else f"Buyer #{order.get('buyerId')}"
        )

        self.make_label(
            left,
            f"Gig #{order.get('gigId')}  •  {other_party}",
            12,
            MUTED
        ).pack(anchor="w", pady=(5, 8))

        self.make_label(
            left,
            f"Placed: {order.get('createdAt', '—')}",
            11,
            MUTED
        ).pack(anchor="w")

        right = ctk.CTkFrame(
            content,
            fg_color="#F5F9F5",
            corner_radius=11
        )
        right.pack(side="right", padx=(15, 0), fill="y")

        self.make_label(
            right,
            f"₹ {order.get('price', '0')}",
            19,
            PRICE,
            "bold"
        ).pack(padx=16, pady=(11, 4))

        status = order.get("status", "UNKNOWN")
        status_color = (
            GREEN if status == "COMPLETED"
            else "#B7791F" if status == "PENDING"
            else "#2874A6"
        )

        self.make_label(
            right,
            status.replace("_", " "),
            11,
            status_color,
            "bold"
        ).pack(padx=16, pady=(0, 10))

        if role == "SELLER" and status in ("PENDING", "IN_PROGRESS"):
            next_status = (
                "IN_PROGRESS" if status == "PENDING"
                else "COMPLETED"
            )
            button_text = (
                "Start Order" if next_status == "IN_PROGRESS"
                else "Mark Completed"
            )

            self.make_button(
                right,
                button_text,
                lambda oid=order.get("id"), ns=next_status:
                    self.change_order_status(oid, ns),
                height=35,
                width=145
            ).pack(padx=10, pady=(0, 11))

    def change_order_status(self, order_id, new_status):

        try:
            updated = update_order_status(
                order_id,
                self.current_user.id,
                new_status
            )

            messagebox.showinfo(
                "Order Updated",
                f"Order #{order_id} is now {updated.get('status', new_status)}."
            )
            self.show_orders()

        except (ValueError, ConnectionError) as error:
            messagebox.showerror("Could Not Update Order", str(error))

        except Exception as error:
            messagebox.showerror("Unexpected Error", str(error))


# =========================================================
# APPLICATION ENTRY POINT
# =========================================================

if __name__ == "__main__":

    app = GigBridgeApp()
    app.mainloop()
