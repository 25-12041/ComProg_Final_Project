import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
from PIL import Image, ImageTk
import json
import os
import hashlib
import re
from datetime import datetime

# =============================================================================
# 1. SYSTEM CONFIGURATIONS & STYLING (PROFESSIONAL GRADE)
# =============================================================================
DB_FILE = "bookings.json"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_DIR = os.path.join(BASE_DIR, "images")  

# THEME COLORS
CLR_PRIMARY = "#0f172a"    
CLR_SIDEBAR = "#1e293b"    
CLR_ACCENT = "#3b82f6"     
CLR_BG = "#f1f5f9"         
CLR_CARD = "#ffffff"       
CLR_SUCCESS = "#22c55e"    # GREEN for COMPLETED
CLR_DANGER = "#ef4444"     # RED for PENDING/CONFLICT
CLR_WARNING = "#f59e0b"    
CLR_TEXT = "#334155"       

# =============================================================================
# 2. CORE DATABASE ENGINE & UTILITIES
# =============================================================================

def initialize_system():
    """Initializes files and folders."""
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w") as f:
            json.dump([], f)
    if not os.path.exists(IMAGE_DIR):
        os.makedirs(IMAGE_DIR)

def load_database():
    """Reads all client records."""
    try:
        if not os.path.exists(DB_FILE): return []
        with open(DB_FILE, "r") as f:
            data = json.load(f)
            return data if isinstance(data, list) else []
    except:
        return []

def save_database(data):
    """Writes client records to JSON."""
    try:
        with open(DB_FILE, "w") as f:
            json.dump(data, f, indent=4)
        return True
    except:
        return False

def generate_next_id():
    """Generates strictly sequential ID format: [ ID_1 ]"""
    db = load_database()
    if not db: return "ID_1"
    try:
        ids = []
        for entry in db:
            match = re.search(r"ID_(\d+)", str(entry.get('id', '')))
            if match:
                ids.append(int(match.group(1)))
        if not ids: return f"ID_{len(db) + 1}"
        return f"ID_{max(ids) + 1}"
    except:
        return f"ID_{len(db) + 1}"

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

ADMIN_HASH = hash_password("admin123")

# =============================================================================
# 3. DESTINATION REGISTRY (20 LOCATIONS WITH PROMOS & IMAGES)
# =============================================================================
travel_data = {
    "Boracay Beach": {"price": 4000, "free": "Buffet, Private Pool Access", "promo": "10% Off", "img": "boracay.jpg"},
    "Palawan El Nido": {"price": 5000, "free": "Island Hopping", "promo": "15% Off", "img": "palawan.jpg"},
    "Baguio City": {"price": 2500, "free": "Strawberry", "promo": "No Discount", "img": "baguio.jpg"},
    "Siargao Island": {"price": 7000, "free": "Surf Lesson", "promo": "20% Off", "img": "siargao.jpg"},
    "Chocolate Hills": {"price": 500, "free": "ATV Ride", "promo": "Group Discount", "img": "bohol.jpg"},
    "Vigan Heritage": {"price": 1000, "free": "Kalesa", "promo": "Souvenir", "img": "vigan.jpg"},
    "Cebu Kawasan Falls": {"price": 1300, "free": "Diving", "promo": "P500 Off", "img": "cebu.jpg"},
    "Tagaytay": {"price": 2500, "free": "Bulalo, Pool, Pool", "promo": "No Discount", "img": "tagaytay.jpg"},
    "Batanes": {"price": 2000, "free": "Walking Tours, Internet", "promo": "Cashback", "img": "batanes.jpg"},
    "Enchanted Kingdom": {"price": 1200, "free": "Unlimited Rides, Street Performance, Fireworks", "promo": "Free Photo", "img": "laguna.jpg"},
    "Coron Palawan": {"price": 5000, "free": "Snorkeling, Cottage", "promo": "Lunch", "img": "coron.jpg"},
    "Apo Reef": {"price": 7000, "free": "Diving, Suit", "promo": "Save P500", "img": "apo.jpg"},
    "Intramuros": {"price": 250, "free": "Tour/Guide", "promo": "No Discount", "img": "intra.jpg"},
    "Zamboanga City": {"price": 4200, "free": "Unli Meal, Unli Drinks", "promo": "Free Shirt", "img": "zamboanga.jpg"},
    "Leyte Kalanggaman": {"price": 5000, "free": "Tent, Boat", "promo": "Couple Off", "img": "leyte.jpg"},
    "Subic Bay": {"price": 3200, "free": "Yacht, SurBoard", "promo": "Family Off", "img": "subic.jpg"},
    "La Union": {"price": 4100, "free": "Foods, Glasses", "promo": "Group 5", "img": "launion.jpg"},
    "Sagada": {"price": 5900, "free": "Caving, Lights", "promo": "Coffee, Juice", "img": "sagada.jpg"},
    "Ilocos WindMill": {"price": 1000, "free": "Souvenirs, Horseback Riding", "promo": "10% Off", "img": "ilocos.jpg"},
    "Davao City": {"price": 2500, "free": "Fruits, Picnic", "promo": "P200 Off", "img": "davao.jpg"}
}

# =============================================================================
# 4. PRIMARY APPLICATION CLASS
# =============================================================================
class PhilippineTravelApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Philippines Booking Enterprise v4.0")
        self.root.geometry("1400x800")
        self.root.state("zoomed")
        self.root.configure(bg=CLR_BG)

        initialize_system()
        self.is_admin = False
        self.img_ref = None 
        
        self.sidebar = tk.Frame(self.root, bg=CLR_SIDEBAR, width=300)
        self.sidebar.pack(side="left", fill="y")
        
        self.header = tk.Frame(self.root, bg=CLR_CARD, height=80, bd=1, relief="flat")
        self.header.pack(side="top", fill="x")
        
        self.content = tk.Frame(self.root, bg=CLR_BG)
        self.content.pack(side="top", fill="both", expand=True)

        self._init_sidebar()
        self._init_header()
        self.nav_dashboard()

    def _init_sidebar(self):
        tk.Label(self.sidebar, text="TRVL PH", fg="white", bg=CLR_SIDEBAR, font=("Impact", 45)).pack(pady=(50, 40))
        nav_buttons = [
            ("🏠 DASHBOARD", self.nav_dashboard),
            ("➕ NEW BOOKING", self.nav_booking_form),
            ("📋 VIEW RECORDS", self.nav_view_records),
            ("⚙️ MANAGE CLIENT", self.nav_manage_bookings),
            ("🔒 ADMIN PANEL", self.nav_admin_check),
            ("📜 AUDIT LOGS", self.nav_audit_logs)
        ]
        for text, cmd in nav_buttons:
            tk.Button(self.sidebar, text=f"  {text}", anchor="w", fg="#94a3b8", bg=CLR_SIDEBAR,
                      font=("Arial", 12, "bold"), bd=0, cursor="hand2", command=cmd,
                      padx=40, pady=22, activebackground=CLR_PRIMARY, activeforeground="white").pack(fill="x")

    def _init_header(self):
        self.header_title = tk.Label(self.header, text="SYSTEM OVERVIEW", bg=CLR_CARD, fg=CLR_PRIMARY, font=("Arial", 22, "bold"))
        self.header_title.pack(side="left", padx=40, pady=20)
        self.status_indicator = tk.Label(self.header, text="Role: Guest User", bg=CLR_CARD, fg=CLR_TEXT, font=("Arial", 11))
        self.status_indicator.pack(side="right", padx=40)

    def clear_content(self):
        for widget in self.content.winfo_children(): widget.destroy()

    def load_image_res(self, filename, w=170, h=100):
        try:
            path = os.path.join(IMAGE_DIR, filename)

            if not os.path.exists(path):
                print("MISSING IMAGE:", path)
                return None

            img = Image.open(path).resize((w, h), Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img)

        except Exception as e:
            print("IMAGE ERROR:", e)
            return None

        except Exception as e:
            print("IMAGE ERROR:", e)
            return ImageTk.PhotoImage(Image.new('RGB', (w, h), color='#cbd5e1'))

    # -------------------------------------------------------------------------
    # VIEW: DASHBOARD (WITH FULL DESTINATION GRID)
    # -------------------------------------------------------------------------
    def nav_dashboard(self):
        self.clear_content()
        self.header_title.config(text="DASHBOARD")
        db = load_database()
        
        mf = tk.Frame(self.content, bg=CLR_BG); mf.pack(fill="x", padx=40, pady=30)
        stats = [("Total Registrations", len(db), CLR_ACCENT),
         ("Payments Pending", len([x for x in db if x.get('status')=="PENDING"]), CLR_DANGER),
         ("Total Collection", f"₱{sum(x.get('price',0) for x in db if x.get('status')=='COMPLETED'):,}", CLR_SUCCESS)]
        for lbl, val, clr in stats:
            c = tk.Frame(mf, bg=CLR_CARD, width=320, height=140); c.pack_propagate(False); c.pack(side="left", padx=15)
            tk.Frame(c, bg=clr, width=10).pack(side="left", fill="y")
            tk.Label(c, text=lbl, bg=CLR_CARD, font=("Arial", 12)).pack(pady=(25, 5))
            tk.Label(c, text=val, bg=CLR_CARD, font=("Arial", 20, "bold")).pack()

        container = tk.Frame(self.content, bg=CLR_BG)
        container.pack(fill="both", expand=True, padx=40)

        canvas = tk.Canvas(container, bg=CLR_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)

        scroll_f = tk.Frame(canvas, bg=CLR_BG)

        scroll_f.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scroll_f, anchor="nw")

        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        r = 0
        col = 0
        max_cols = 4

        # FIX GRID STRUCTURE (4 columns)
        for i in range(max_cols):
            scroll_f.grid_columnconfigure(i, weight=1)

        for name, info in travel_data.items():

            card = tk.Frame(scroll_f, bg=CLR_CARD, width=240, height=200, padx=6, pady=6)
            card.grid(row=r, column=col, padx=8, pady=8, sticky="n")
            card.grid_propagate(False)  # IMPORTANT para hindi lumaki/umiwas

            img = self.load_image_res(info['img'], w=180, h=120)

            if not hasattr(self, "image_refs"):
                self.image_refs = []

            if img:
                lbl = tk.Label(card, image=img, bg=CLR_CARD)
                lbl.image = img
                lbl.pack()
                self.image_refs.append(img)
            else:
                tk.Label(card, text="NO IMAGE", fg="red", bg=CLR_CARD).pack()

            tk.Label(card, text=name, font=("Arial", 10, "bold"), bg=CLR_CARD, wraplength=180).pack()
            tk.Label(card, text=f"₱{info['price']:,}", bg=CLR_CARD).pack()

            tk.Button(
                card,
                text="BOOK NOW",
                bg=CLR_PRIMARY,
                fg="white",
                font=("Arial", 9, "bold"),
                command=lambda n=name: self.nav_booking_form(n)
            ).pack(pady=5)

            # GRID CONTROL (FIXED 4 PER ROW)
            col += 1
            if col >= max_cols:
                col = 0
                r += 1

    # -------------------------------------------------------------------------
    # VIEW: NEW BOOKING (WITH TIME SLOT & VALIDATION)
    # -------------------------------------------------------------------------
    def nav_booking_form(self, preselected=None):
        self.clear_content()
        self.header_title.config(text="NEW BOOKING")
        
        f_wrapper = tk.Frame(self.content, bg=CLR_CARD, padx=60, pady=40, bd=1, relief="solid")
        f_wrapper.pack(pady=20)
        
        left = tk.Frame(f_wrapper, bg=CLR_CARD); left.grid(row=0, column=0, sticky="n")
        right = tk.Frame(f_wrapper, bg=CLR_CARD, padx=60); right.grid(row=0, column=1, sticky="n")

        self.inputs = {}
        # Label changed to strictly "TIME" as requested
        fields = [("Full Name", "name"), ("Phone Number", "phone"), 
                  ("Destination", "dest"), ("Travel Date", "date"), 
                  ("TIME", "time"), ("Payment", "pay")]

        for i, (label, key) in enumerate(fields):
            tk.Label(left, text=label, bg=CLR_CARD, font=("Arial", 11, "bold")).grid(row=i*2, column=0, sticky="w", pady=(8, 0))
            if key == "dest":
                w = ttk.Combobox(left, values=list(travel_data.keys()), width=45, font=("Arial", 11))
                w.set(preselected if preselected else "Boracay Beach")
                w.bind("<<ComboboxSelected>>", self._update_form_preview)
            elif key == "time":
                w = ttk.Combobox(left, values=["8:00 AM - 8:00 PM", "8:00 PM - 8:00 AM"], width=45, font=("Arial", 11))
                w.current(0)
            elif key == "pay":
               w = ttk.Combobox(
                   left,
                   values=[
                       "GCash",
                       "Cash",
                       "PayMaya",
                       "Credit / Debit Card"
                   ],
                   width=45,
                   font=("Arial", 11)
              )
               w.current(0)
            elif key == "date":
                w = DateEntry(left, width=43, font=("Arial", 11), date_pattern="yyyy-mm-dd")
            else:
                w = tk.Entry(left, width=47, font=("Arial", 11), bd=1, relief="solid")
            
            w.grid(row=i*2+1, column=0, pady=(5, 8))
            self.inputs[key] = w

        self.preview_img = tk.Label(right, bg=CLR_BG, width=350, height=220); self.preview_img.pack()
        self.preview_txt = tk.Label(right, text="", bg=CLR_CARD, font=("Arial", 12), justify="left"); self.preview_txt.pack(pady=20)
        self._update_form_preview()

        tk.Button(left, text="CONFIRM BOOKING", bg=CLR_SUCCESS, fg="white", font=("Arial", 13, "bold"), 
                  padx=40, pady=15, command=self.process_reservation).grid(row=13, column=0, pady=20)

    def _update_form_preview(self, event=None):
        d_name = self.inputs['dest'].get()
        info = travel_data[d_name]
        photo = self.load_image_res(info['img'])
        self.preview_img.config(image=photo); self.preview_img.image = photo
        msg = f"📍 DEST: {d_name}\n💵 PRICE: PHP {info['price']:,}\n🎁 FREE: {info['free']}\n🔥 PROMO: {info['promo']}"
        self.preview_txt.config(text=msg)

    def process_reservation(self):
        n, p, d = self.inputs['name'].get(), self.inputs['phone'].get(), self.inputs['dest'].get()
        t_date, t_slot = str(self.inputs['date'].get()), self.inputs['time'].get()
        
        if not n or not p:
            return messagebox.showwarning("Warning", "Name and Phone are required!")
        
        # DUPLICATE SLOT VALIDATION
        db = load_database()
        for r in db:
            if r.get('destination') == d and r.get('date') == t_date and r.get('time_slot') == t_slot:
                alert = "ALERT: DUPLICATE TIME SLOT!\nTHIS SLOT IS ALREADY BOOKED.\nGO BACK & EDIT\nCANCEL BOOKING"
                messagebox.showerror("Conflict Detected", alert)
                return

        new_entry = {
            "id": generate_next_id(), "name": n, "phone": p, "destination": d,
            "date": t_date, "time_slot": t_slot, "payment": self.inputs['pay'].get(),
            "price": travel_data[d]['price'], "status": "PENDING"
        }
        db.append(new_entry)
        if save_database(db):
            messagebox.showinfo("Success", f"Booking Saved!\nID: {new_entry['id']}")
            self.nav_dashboard()

    # -------------------------------------------------------------------------
    # VIEW: MANAGE CLIENTS (SEQUENTIAL ID, COLOR CODING, LAYOUT FIX)
    # -------------------------------------------------------------------------
    def nav_manage_bookings(self):
        self.clear_content()
        self.header_title.config(text="MANAGE CLIENT RECORDS")

        main = tk.Frame(self.content, bg=CLR_BG)
        main.pack(fill="both", expand=True, padx=20, pady=20)

        canvas = tk.Canvas(main, bg=CLR_BG, highlightthickness=0)
        scrollbar = ttk.Scrollbar(main, orient="vertical", command=canvas.yview)

        scroll_frame = tk.Frame(canvas, bg=CLR_BG)

        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(
                scrollregion=canvas.bbox("all")
            )
        )

        canvas_window = canvas.create_window(
           (0, 0),
           window=scroll_frame,
           anchor="nw"
        )

        def resize_canvas(event):
            canvas.itemconfig(canvas_window, width=event.width)

        canvas.bind("<Configure>", resize_canvas)

        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        db = load_database()

        if not db:
            tk.Label(
                scroll_frame,
                text="NO BOOKINGS FOUND",
                bg=CLR_BG,
                fg="red",
                font=("Arial", 20, "bold")
            ).pack(pady=50)
            return

        for entry in reversed(db):

            status = entry.get("status", "PENDING")

            if status == "COMPLETED":
                status_color = CLR_SUCCESS
            else:
                status_color = CLR_DANGER

            card = tk.Frame(
                scroll_frame,
                bg=CLR_CARD,
                bd=1,
                relief="solid",
                padx=20,
                pady=20
            )

            card.pack(fill="x", padx=10, pady=10)

            info = f"""
    ID: {entry.get('id')}
    NAME: {entry.get('name')}
    DESTINATION: {entry.get('destination')}
    DATE: {entry.get('date')}
    TIME: {entry.get('time_slot')}
    PAYMENT: {entry.get('payment')}
    PRICE: ₱{entry.get('price')}
    STATUS: {status}
    """

            tk.Label(
                card,
                text=info,
                justify="left",
                bg=CLR_CARD,
                fg=CLR_TEXT,
                font=("Arial", 11, "bold")
            ).pack(anchor="w")

            tk.Label(
                card,
                text=status,
                bg=CLR_CARD,
                fg=status_color,
                font=("Arial", 14, "bold")
            ).pack(anchor="e", pady=5)

            btn_frame = tk.Frame(card, bg=CLR_CARD)
            btn_frame.pack(anchor="e", pady=10)

            if self.is_admin and status == "PENDING":
                tk.Button(
                    btn_frame,
                    text="APPROVE",
                    bg=CLR_SUCCESS,
                    fg="white",
                    font=("Arial", 10, "bold"),
                    command=lambda e=entry: self.approve_item(e)
                ).pack(side="left", padx=5)

            tk.Button(
                btn_frame,
                text="EDIT",
                bg=CLR_ACCENT,
                fg="white",
                font=("Arial", 10, "bold"),
                command=lambda e=entry: self.show_edit_popup(e)
            ).pack(side="left", padx=5)

            if status == "COMPLETED":

                tk.Button(
                    btn_frame,
                    text="REFUND",
                    bg=CLR_WARNING,
                    fg="white",
                    font=("Arial", 10, "bold"),
                    command=lambda e=entry: self.handle_deletion(e, True)
                ).pack(side="left", padx=5)

            else:

                tk.Button(
                    btn_frame,
                    text="DELETE",
                    bg=CLR_DANGER,
                    fg="white",
                    font=("Arial", 10, "bold"),
                    command=lambda e=entry: self.handle_deletion(e, False)
                ).pack(side="left", padx=5)

    def approve_item(self, entry):
        db = load_database()
        for r in db:
            if r['id'] == entry['id']: r['status'] = "COMPLETED"
        save_database(db); self.nav_manage_bookings()

    def handle_deletion(self, entry, is_refund):
        if messagebox.askyesno("Confirm", f"Remove record {entry['id']}?"):
            db = [r for r in load_database() if r['id'] != entry['id']]
            if save_database(db):
                if is_refund: messagebox.showinfo("Refunded", f"ID: {entry['id']} Amount ₱{entry['price']:,} refunded.")
                self.nav_manage_bookings()

    def show_edit_popup(self, entry):
        pop = tk.Toplevel(self.root); pop.geometry("400x500"); pop.configure(bg=CLR_BG)
        tk.Label(pop, text=f"EDIT {entry['id']}", font=("Arial", 12, "bold"), bg=CLR_BG).pack(pady=20)
        tk.Label(pop, text="Name:", bg=CLR_BG).pack(); en = tk.Entry(pop, width=35); en.insert(0, entry['name']); en.pack(pady=5)
        tk.Label(pop, text="Date:", bg=CLR_BG).pack(); ed = DateEntry(pop, width=33, date_pattern="yyyy-mm-dd"); ed.set_date(entry['date']); ed.pack(pady=5)
        tk.Label(pop, text="TIME:", bg=CLR_BG).pack(); et = ttk.Combobox(pop, values=["8:00 AM - 8:00 PM", "8:00 PM - 8:00 AM"], width=32); et.set(entry.get('time_slot')); et.pack(pady=5)
        def save():
            db = load_database()
            for r in db:
                if r['id'] != entry['id'] and r['destination'] == entry['destination'] and r['date'] == str(ed.get()) and r['time_slot'] == et.get():
                    messagebox.showerror("Conflict", "ALERT: DUPLICATE TIME SLOT!"); return
            for r in db:
                if r['id'] == entry['id']: r['name'], r['date'], r['time_slot'] = en.get(), str(ed.get()), et.get()
            save_database(db); pop.destroy(); self.nav_manage_bookings()
        tk.Button(pop, text="SAVE UPDATES", bg=CLR_SUCCESS, fg="white", font=("Arial", 10, "bold"), command=save, pady=10, width=20).pack(pady=30)

    # -------------------------------------------------------------------------
    # UTILITY VIEWS
    # -------------------------------------------------------------------------
    def nav_view_records(self):
        self.clear_content(); self.header_title.config(text="DATA ARCHIVE")
        w = tk.Frame(self.content, bg=CLR_CARD, padx=20, pady=20); w.pack(fill="both", expand=True, padx=40, pady=30)
        cols = ("ID", "Name", "Destination", "Date", "Time", "Status")
        tree = ttk.Treeview(w, columns=cols, show='headings')
        for c in cols: tree.heading(c, text=c); tree.column(c, width=120)
        tree.pack(fill="both", expand=True)
        for r in reversed(load_database()):
            tree.insert('', 'end', values=(r.get('id'), r.get('name'), r.get('destination'), r.get('date'), r.get('time_slot'), r.get('status')))

    def nav_admin_check(self):
        self.clear_content(); self.header_title.config(text="ADMIN LOGIN")
        f = tk.Frame(self.content, bg=CLR_CARD, padx=80, pady=80, bd=1, relief="solid"); f.pack(pady=80)
        tk.Label(f, text="PASSWORD:", font=("Arial", 12, "bold")).pack()
        pw = tk.Entry(f, show="*", font=("Arial", 16), width=20, justify="center"); pw.pack(pady=20)
        def attempt():
            if hash_password(pw.get()) == ADMIN_HASH:
                self.is_admin = True; self.status_indicator.config(text="Role: Admin Account", fg=CLR_SUCCESS); self.nav_dashboard()
            else: messagebox.showerror("Error", "Invalid Password.")
        tk.Button(f, text="LOGIN", bg=CLR_PRIMARY, fg="white", font=("Arial", 12, "bold"), width=15, pady=10, command=attempt).pack()

    def nav_audit_logs(self):
        self.clear_content(); self.header_title.config(text="AUDIT LOGS")
        txt = tk.Text(self.content, bg="#1e293b", fg="#22c55e", font=("Consolas", 11), padx=30, pady=30)
        txt.pack(fill="both", expand=True, padx=40, pady=40)
        db = load_database()
        txt.insert("1.0", f"--- SESSION: {datetime.now()} ---\n")
        for r in db: txt.insert("end", f"[ENTRY] ID: {r.get('id')} | User: {r.get('name')} | Slot: {r.get('time_slot')} | Status: {r.get('status')}\n")
        txt.config(state="disabled")

if __name__ == "__main__":
    app_root = tk.Tk()
    PhilippineTravelApp(app_root)
    app_root.mainloop()