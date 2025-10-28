"""
FACELOG AI - Modern Attendance System
Using CustomTkinter for a premium, modern UI experience
"""

import customtkinter as ctk
from tkinter import scrolledtext
import tkinter as tk
from PIL import Image, ImageTk
import numpy as np
import threading
import time
from pathlib import Path

import config
from utils import run_in_thread, show_popup, logger

# core logic modules
import recog_stream
import model_training
import attendance_backend
import attendance_db
import manual_mode

# Set appearance mode and color theme
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

PREVIEW_W = 640
PREVIEW_H = 480

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configure window
        self.title("FACELOG AI - Intelligent Attendance System")
        self.geometry("1400x800")
        
        # Try to maximize window
        try:
            self.state('zoomed')
        except:
            try:
                self.attributes('-zoomed', True)
            except:
                pass
        
        # Configure grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Create navigation frame
        self.create_navigation()
        
        # Create main content frame
        self.main_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=1)
        
        # Initialize views (create once, reuse)
        self.register_view = RegisterView(self.main_frame)
        self.attendance_view = TakeAttendanceView(self.main_frame)
        self.view_view = ViewAttendanceView(self.main_frame)
        self.manual_view = ManualAttendanceView(self.main_frame)
        
        # Show initial view
        self.show_register()
        
    def create_navigation(self):
        """Create the side navigation panel"""
        self.nav_frame = ctk.CTkFrame(self, width=280, corner_radius=0)
        self.nav_frame.grid(row=0, column=0, sticky="nsew")
        self.nav_frame.grid_rowconfigure(7, weight=1)
        
        # Logo/Title with gradient effect
        self.logo_frame = ctk.CTkFrame(self.nav_frame, height=120, fg_color=("#1e3a8a", "#1e3a8a"))
        self.logo_frame.grid(row=0, column=0, sticky="ew", padx=0, pady=0)
        
        self.logo_icon = ctk.CTkLabel(
            self.logo_frame, 
            text="🤖", 
            font=ctk.CTkFont(size=40)
        )
        self.logo_icon.pack(pady=(20, 5))
        
        self.logo_label = ctk.CTkLabel(
            self.logo_frame,
            text="FACELOG AI",
            font=ctk.CTkFont(size=28, weight="bold")
        )
        self.logo_label.pack(pady=(0, 5))
        
        self.logo_subtitle = ctk.CTkLabel(
            self.logo_frame,
            text="Intelligent Attendance",
            font=ctk.CTkFont(size=12),
            text_color=("gray70", "gray70")
        )
        self.logo_subtitle.pack(pady=(0, 20))
        
        # Theme toggle
        self.appearance_mode_label = ctk.CTkLabel(
            self.nav_frame, 
            text="Appearance:", 
            anchor="w",
            font=ctk.CTkFont(size=13)
        )
        self.appearance_mode_label.grid(row=1, column=0, padx=20, pady=(20, 5), sticky="w")
        
        self.appearance_mode_menu = ctk.CTkSegmentedButton(
            self.nav_frame,
            values=["Dark", "Light", "System"],
            command=self.change_appearance_mode
        )
        self.appearance_mode_menu.set("Dark")
        self.appearance_mode_menu.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="ew")
        
        # Navigation buttons
        self.nav_buttons = []
        
        self.register_btn = ctk.CTkButton(
            self.nav_frame,
            text="📝  Register Student",
            command=self.show_register,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
            fg_color="transparent",
            text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray30")
        )
        self.register_btn.grid(row=3, column=0, padx=20, pady=5, sticky="ew")
        self.nav_buttons.append(self.register_btn)
        
        self.attendance_btn = ctk.CTkButton(
            self.nav_frame,
            text="📸  Take Attendance",
            command=self.show_attendance,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
            fg_color="transparent",
            text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray30")
        )
        self.attendance_btn.grid(row=4, column=0, padx=20, pady=5, sticky="ew")
        self.nav_buttons.append(self.attendance_btn)
        
        self.view_btn = ctk.CTkButton(
            self.nav_frame,
            text="📊  View Records",
            command=self.show_view,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
            fg_color="transparent",
            text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray30")
        )
        self.view_btn.grid(row=5, column=0, padx=20, pady=5, sticky="ew")
        self.nav_buttons.append(self.view_btn)
        
        self.manual_btn = ctk.CTkButton(
            self.nav_frame,
            text="✏️  Manual Entry",
            command=self.show_manual,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            anchor="w",
            fg_color="transparent",
            text_color=("gray10", "gray90"),
            hover_color=("gray70", "gray30")
        )
        self.manual_btn.grid(row=6, column=0, padx=20, pady=5, sticky="ew")
        self.nav_buttons.append(self.manual_btn)
        
        # Train Model Button (special styling)
        self.train_btn = ctk.CTkButton(
            self.nav_frame,
            text="🧠  Train Model",
            command=self.train_model,
            height=50,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color=("#3b82f6", "#2563eb"),
            hover_color=("#2563eb", "#1d4ed8"),
            corner_radius=10
        )
        self.train_btn.grid(row=8, column=0, padx=20, pady=(10, 10), sticky="ew")
        
        # Exit button
        self.exit_btn = ctk.CTkButton(
            self.nav_frame,
            text="🚪  Exit",
            command=self.quit,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=("#dc2626", "#b91c1c"),
            hover_color=("#b91c1c", "#991b1b")
        )
        self.exit_btn.grid(row=9, column=0, padx=20, pady=(10, 20), sticky="ew")
    
    def change_appearance_mode(self, new_appearance_mode: str):
        """Change the appearance mode"""
        ctk.set_appearance_mode(new_appearance_mode.lower())
    
    def highlight_nav_button(self, active_button):
        """Highlight the active navigation button"""
        for btn in self.nav_buttons:
            if btn == active_button:
                btn.configure(fg_color=("#3b82f6", "#2563eb"))
            else:
                btn.configure(fg_color="transparent")
    
    def clear_content(self):
        """Hide all views"""
        self.register_view.grid_forget()
        self.attendance_view.grid_forget()
        self.view_view.grid_forget()
        self.manual_view.grid_forget()
    
    def show_register(self):
        self.clear_content()
        self.register_view.grid(row=0, column=0, sticky="nsew")
        self.highlight_nav_button(self.register_btn)
    
    def show_attendance(self):
        self.clear_content()
        self.attendance_view.grid(row=0, column=0, sticky="nsew")
        self.highlight_nav_button(self.attendance_btn)
    
    def show_view(self):
        self.clear_content()
        self.view_view.grid(row=0, column=0, sticky="nsew")
        self.highlight_nav_button(self.view_btn)
    
    def show_manual(self):
        self.clear_content()
        self.manual_view.grid(row=0, column=0, sticky="nsew")
        self.highlight_nav_button(self.manual_btn)
    
    @run_in_thread
    def train_model(self):
        self.clear_content()
        loading = LoadingView(self.main_frame, "🧠 Training neural network... Please wait")
        loading.grid(row=0, column=0, sticky="nsew")
        success = model_training.TrainImage()
        loading.destroy()
        if success:
            show_popup("Training", "Model trained successfully!")
        else:
            show_popup("Training", "Training failed. Check logs for details.")


class LoadingView(ctk.CTkFrame):
    """Loading screen with animation"""
    def __init__(self, parent, message="Please wait..."):
        super().__init__(parent, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Center card
        self.card = ctk.CTkFrame(self, corner_radius=15)
        self.card.grid(row=0, column=0, padx=100, pady=100)
        
        # Loading icon
        self.icon = ctk.CTkLabel(
            self.card,
            text="⏳",
            font=ctk.CTkFont(size=60)
        )
        self.icon.pack(pady=(40, 20), padx=60)
        
        # Message
        self.message = ctk.CTkLabel(
            self.card,
            text=message,
            font=ctk.CTkFont(size=16)
        )
        self.message.pack(pady=(0, 20), padx=40)
        
        # Progress bar
        self.progress = ctk.CTkProgressBar(self.card, mode="indeterminate")
        self.progress.pack(pady=(10, 40), padx=40, fill="x")
        self.progress.start()


class EmbeddedPreview(ctk.CTkFrame):
    """Camera preview widget"""
    def __init__(self, parent, width=PREVIEW_W, height=PREVIEW_H):
        super().__init__(parent, corner_radius=10)
        self.width = width
        self.height = height
        
        # Use regular tkinter Label for image display
        self.label = tk.Label(self, bg="#1e293b")
        self.label.pack(padx=5, pady=5)
        self._photo = None
    
    def update_frame(self, bgr_frame):
        """Update preview with new frame"""
        try:
            rgb = bgr_frame[..., ::-1]
            img = Image.fromarray(rgb)
            img = img.resize((self.width, self.height))
            photo = ImageTk.PhotoImage(img)
            
            def setter():
                self._photo = photo
                self.label.configure(image=self._photo)
            self.label.after(0, setter)
        except Exception as e:
            logger.debug("Preview update error: %s", e)
    
    def clear(self):
        """Clear the preview"""
        def setter():
            self._photo = None
            self.label.configure(image='')
        self.label.after(0, setter)


class RegisterView(ctk.CTkFrame):
    """Student registration view"""
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Header
        self.header = ctk.CTkFrame(self, height=80, fg_color=("#1e3a8a", "#1e3a8a"))
        self.header.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        
        self.title = ctk.CTkLabel(
            self.header,
            text="📝 Register New Student",
            font=ctk.CTkFont(size=32, weight="bold")
        )
        self.title.pack(pady=20)
        
        # Content frame
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(row=1, column=0, sticky="nsew")
        self.content.grid_columnconfigure((0, 1), weight=1)
        
        # Left panel - Form
        self.form_card = ctk.CTkFrame(self.content, corner_radius=15)
        self.form_card.grid(row=0, column=0, padx=(0, 10), pady=0, sticky="nsew")
        
        ctk.CTkLabel(
            self.form_card,
            text="Student Information",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=(30, 20), padx=30)
        
        # Enrollment field
        ctk.CTkLabel(
            self.form_card,
            text="Enrollment Number",
            font=ctk.CTkFont(size=14),
            anchor="w"
        ).pack(pady=(10, 5), padx=30, fill="x")
        
        self.enr = ctk.CTkEntry(
            self.form_card,
            height=40,
            font=ctk.CTkFont(size=14),
            placeholder_text="Enter enrollment number"
        )
        self.enr.pack(pady=(0, 15), padx=30, fill="x")
        
        # Name field
        ctk.CTkLabel(
            self.form_card,
            text="Student Name",
            font=ctk.CTkFont(size=14),
            anchor="w"
        ).pack(pady=(10, 5), padx=30, fill="x")
        
        self.name = ctk.CTkEntry(
            self.form_card,
            height=40,
            font=ctk.CTkFont(size=14),
            placeholder_text="Enter full name"
        )
        self.name.pack(pady=(0, 20), padx=30, fill="x")
        
        # Buttons
        self.btn_start = ctk.CTkButton(
            self.form_card,
            text="▶️  Start Preview",
            command=self.start_preview,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=("#3b82f6", "#2563eb"),
            hover_color=("#2563eb", "#1d4ed8")
        )
        self.btn_start.pack(pady=5, padx=30, fill="x")
        
        self.btn_stop = ctk.CTkButton(
            self.form_card,
            text="⏹️  Stop Preview",
            command=self.stop_preview,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="transparent",
            border_width=2,
            text_color=("gray10", "gray90")
        )
        self.btn_stop.pack(pady=5, padx=30, fill="x")
        
        self.btn_capture = ctk.CTkButton(
            self.form_card,
            text="📸  Capture Training Samples",
            command=self.capture_samples,
            height=50,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color=("#f59e0b", "#d97706"),
            hover_color=("#d97706", "#b45309")
        )
        self.btn_capture.pack(pady=(20, 20), padx=30, fill="x")
        
        # Status
        self.status = ctk.CTkLabel(
            self.form_card,
            text="Ready to register",
            font=ctk.CTkFont(size=13),
            text_color=("gray50", "gray50")
        )
        self.status.pack(pady=(10, 30), padx=30)
        
        # Right panel - Preview
        self.preview_card = ctk.CTkFrame(self.content, corner_radius=15)
        self.preview_card.grid(row=0, column=1, padx=(10, 0), pady=0, sticky="nsew")
        
        ctk.CTkLabel(
            self.preview_card,
            text="Camera Preview",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(20, 10))
        
        self.preview = EmbeddedPreview(self.preview_card, width=PREVIEW_W, height=PREVIEW_H)
        self.preview.pack(pady=(0, 20), padx=20)
        
        # Threading
        self._cam_thread = None
        self._stop_flag = threading.Event()
    
    def start_preview(self):
        if self._cam_thread and self._cam_thread.is_alive():
            self.status.configure(text="⚠️ Preview already running", text_color=("#f59e0b", "#d97706"))
            return
        self._stop_flag.clear()
        self._cam_thread = threading.Thread(target=self._preview_worker, daemon=True)
        self._cam_thread.start()
        self.status.configure(text="🟢 Preview active", text_color=("#10b981", "#059669"))
    
    def _preview_worker(self):
        try:
            cap = attendance_backend.open_camera()
            if cap is None:
                self.status.configure(text="❌ Camera not available", text_color=("#ef4444", "#dc2626"))
                return
            while not self._stop_flag.is_set():
                ret, frame = cap.read()
                if not ret:
                    break
                self.preview.update_frame(frame)
                time.sleep(0.02)
            cap.release()
        except Exception as e:
            logger.exception("Preview worker error")
            self.status.configure(text=f"❌ Error: {str(e)}", text_color=("#ef4444", "#dc2626"))
    
    def stop_preview(self):
        self._stop_flag.set()
        self.preview.clear()
        self.status.configure(text="⏹️ Preview stopped", text_color=("gray50", "gray50"))
    
    def capture_samples(self):
        enr = self.enr.get().strip()
        name = self.name.get().strip()
        if not enr or not name:
            show_popup("Input required", "Please provide both Enrollment and Name.")
            return
        self.status.configure(text="📸 Capturing samples...", text_color=("#3b82f6", "#2563eb"))
        
        def frame_cb(frame):
            self.preview.update_frame(frame)
        
        def status_cb(msg):
            self.status.configure(text=msg)
        
        @run_in_thread
        def job():
            try:
                recog_stream.run_capture_stream(enr, name, frame_callback=frame_cb, status_callback=status_cb)
                status_cb("✅ Capture finished.")
                show_popup("Success", f"Training samples saved for {enr} - {name}")
            except Exception as e:
                logger.exception("Capture failed")
                status_cb(f"❌ Capture failed: {str(e)}")
                show_popup("Capture Failed", str(e))
        job()


class TakeAttendanceView(ctk.CTkFrame):
    """Take attendance view"""
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Header
        self.header = ctk.CTkFrame(self, height=80, fg_color=("#1e3a8a", "#1e3a8a"))
        self.header.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        
        self.title = ctk.CTkLabel(
            self.header,
            text="📸 Take Attendance",
            font=ctk.CTkFont(size=32, weight="bold")
        )
        self.title.pack(pady=20)
        
        # Content
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(row=1, column=0, sticky="nsew")
        self.content.grid_columnconfigure((0, 1), weight=1)
        
        # Left panel - Controls
        self.control_card = ctk.CTkFrame(self.content, corner_radius=15)
        self.control_card.grid(row=0, column=0, padx=(0, 10), pady=0, sticky="nsew")
        
        ctk.CTkLabel(
            self.control_card,
            text="Attendance Session",
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(pady=(30, 20), padx=30)
        
        # Subject field
        ctk.CTkLabel(
            self.control_card,
            text="Subject/Course Name",
            font=ctk.CTkFont(size=14),
            anchor="w"
        ).pack(pady=(10, 5), padx=30, fill="x")
        
        self.subject = ctk.CTkEntry(
            self.control_card,
            height=40,
            font=ctk.CTkFont(size=14),
            placeholder_text="Enter subject name"
        )
        self.subject.pack(pady=(0, 30), padx=30, fill="x")
        
        # Buttons
        self.btn_start = ctk.CTkButton(
            self.control_card,
            text="▶️  Start Recognition (20s)",
            command=self.start_attendance,
            height=50,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color=("#10b981", "#059669"),
            hover_color=("#059669", "#047857")
        )
        self.btn_start.pack(pady=5, padx=30, fill="x")
        
        self.btn_stop = ctk.CTkButton(
            self.control_card,
            text="⏹️  Stop Session",
            command=self.stop_attendance,
            height=45,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=("#ef4444", "#dc2626"),
            hover_color=("#dc2626", "#b91c1c")
        )
        self.btn_stop.pack(pady=5, padx=30, fill="x")
        
        # Status
        self.status = ctk.CTkLabel(
            self.control_card,
            text="Ready to take attendance",
            font=ctk.CTkFont(size=13),
            text_color=("gray50", "gray50")
        )
        self.status.pack(pady=(20, 30), padx=30)
        
        # Right panel - Preview
        self.preview_card = ctk.CTkFrame(self.content, corner_radius=15)
        self.preview_card.grid(row=0, column=1, padx=(10, 0), pady=0, sticky="nsew")
        
        ctk.CTkLabel(
            self.preview_card,
            text="Live Recognition Feed",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=(20, 10))
        
        self.preview = EmbeddedPreview(self.preview_card, width=PREVIEW_W, height=PREVIEW_H)
        self.preview.pack(pady=(0, 20), padx=20)
        
        self._att_thread = None
        self._att_stop = threading.Event()
    
    def start_attendance(self):
        subject = self.subject.get().strip()
        if not subject:
            show_popup("Input required", "Please enter a subject name.")
            return
        self.status.configure(text="🎯 Recording attendance...", text_color=("#3b82f6", "#2563eb"))
        
        def frame_cb(frame):
            self.preview.update_frame(frame)
        
        def status_cb(msg):
            self.status.configure(text=msg)
        
        @run_in_thread
        def job():
            try:
                saved = attendance_backend.run_attendance_stream(subject, frame_callback=frame_cb, status_callback=status_cb, duration_seconds=20)
                status_cb(f"✅ Saved: {saved}")
                show_popup("Attendance Saved", f"Attendance saved to:\n{saved}")
            except Exception as e:
                logger.exception("Attendance failed")
                status_cb(f"❌ Failed: {str(e)}")
                show_popup("Attendance failed", str(e))
        job()
    
    def stop_attendance(self):
        self.status.configure(text="⏹️ Stopping session...", text_color=("gray50", "gray50"))


class ViewAttendanceView(ctk.CTkFrame):
    """View attendance records"""
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # Header
        self.header = ctk.CTkFrame(self, height=80, fg_color=("#1e3a8a", "#1e3a8a"))
        self.header.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        
        self.title = ctk.CTkLabel(
            self.header,
            text="📊 View Attendance Records",
            font=ctk.CTkFont(size=32, weight="bold")
        )
        self.title.pack(pady=20)
        
        # Content card
        self.content_card = ctk.CTkFrame(self, corner_radius=15)
        self.content_card.grid(row=1, column=0, sticky="nsew")
        self.content_card.grid_columnconfigure(0, weight=1)
        self.content_card.grid_rowconfigure(1, weight=1)
        
        # Top controls
        self.controls = ctk.CTkFrame(self.content_card, fg_color="transparent")
        self.controls.grid(row=0, column=0, sticky="ew", padx=30, pady=20)
        self.controls.grid_columnconfigure(1, weight=1)
        
        ctk.CTkLabel(
            self.controls,
            text="Subject:",
            font=ctk.CTkFont(size=14, weight="bold")
        ).grid(row=0, column=0, padx=(0, 10))
        
        self.subject = ctk.CTkEntry(
            self.controls,
            height=40,
            font=ctk.CTkFont(size=14),
            placeholder_text="Enter subject name"
        )
        self.subject.grid(row=0, column=1, sticky="ew", padx=(0, 10))
        
        self.btn_compute = ctk.CTkButton(
            self.controls,
            text="🔍 Generate Report",
            command=self.compute_and_show,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            width=180
        )
        self.btn_compute.grid(row=0, column=2)
        
        # Output area
        self.output_frame = ctk.CTkFrame(self.content_card)
        self.output_frame.grid(row=1, column=0, sticky="nsew", padx=30, pady=(0, 30))
        
        self.output = ctk.CTkTextbox(
            self.output_frame,
            font=ctk.CTkFont(family="Consolas", size=12),
            wrap="none"
        )
        self.output.pack(fill="both", expand=True, padx=2, pady=2)
    
    def compute_and_show(self):
        sub = self.subject.get().strip()
        if not sub:
            show_popup("Input required", "Please enter a subject name.")
            return
        self.output.delete("0.0", "end")
        self.output.insert("0.0", "⏳ Computing attendance... Please wait.\n")
        
        @run_in_thread
        def job():
            try:
                summary_path = attendance_db.calculate_attendance(sub)
                with open(summary_path, encoding='utf-8') as f:
                    text = f.read()
                self.output.delete("0.0", "end")
                self.output.insert("0.0", text)
                show_popup("Completed", f"Attendance summary saved to {summary_path}")
            except Exception as e:
                logger.exception("Compute failed")
                show_popup("Compute failed", str(e))
                self.output.delete("0.0", "end")
                self.output.insert("0.0", f"❌ Error: {str(e)}")
        job()


class ManualAttendanceView(ctk.CTkFrame):
    """Manual attendance entry"""
    def __init__(self, parent):
        super().__init__(parent, fg_color="transparent")
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        # Header
        self.header = ctk.CTkFrame(self, height=80, fg_color=("#1e3a8a", "#1e3a8a"))
        self.header.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        
        self.title = ctk.CTkLabel(
            self.header,
            text="✏️ Manual Attendance Entry",
            font=ctk.CTkFont(size=32, weight="bold")
        )
        self.title.pack(pady=20)
        
        # Center card
        self.card = ctk.CTkFrame(self, corner_radius=15)
        self.card.place(relx=0.5, rely=0.5, anchor="center")
        
        # Icon
        ctk.CTkLabel(
            self.card,
            text="📝",
            font=ctk.CTkFont(size=80)
        ).pack(pady=(40, 20), padx=80)
        
        # Description
        ctk.CTkLabel(
            self.card,
            text="Manually Record Attendance",
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(pady=(0, 10), padx=60)
        
        ctk.CTkLabel(
            self.card,
            text="Use this option when automatic face recognition\nis not available or needs manual verification",
            font=ctk.CTkFont(size=14),
            text_color=("gray50", "gray50"),
            justify="center"
        ).pack(pady=(0, 30), padx=60)
        
        # Button
        self.btn_manual = ctk.CTkButton(
            self.card,
            text="📋  Open Manual Editor",
            command=self.open_manual,
            height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            width=300,
            fg_color=("#3b82f6", "#2563eb"),
            hover_color=("#2563eb", "#1d4ed8")
        )
        self.btn_manual.pack(pady=(0, 20), padx=60)
        
        # Status
        self.msg = ctk.CTkLabel(
            self.card,
            text="",
            font=ctk.CTkFont(size=13)
        )
        self.msg.pack(pady=(10, 40), padx=60)
    
    def open_manual(self):
        self.msg.configure(text="✅ Opening manual editor...", text_color=("#10b981", "#059669"))
        
        @run_in_thread
        def job():
            try:
                manual_mode.manually_fill()
                self.msg.configure(text="✅ Manual entry completed", text_color=("#10b981", "#059669"))
            except Exception as e:
                logger.exception("Manual fill failed")
                show_popup("Manual failed", str(e))
                self.msg.configure(text=f"❌ Failed: {str(e)}", text_color=("#ef4444", "#dc2626"))
        job()


if __name__ == "__main__":
    app = App()
    app.mainloop()