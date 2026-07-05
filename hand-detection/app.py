import os
# Silence OpenCV videoio grab frame warnings
os.environ["OPENCV_VIDEOIO_LOGGING_LEVEL"] = "0"

import cv2
import numpy as np
import threading
import queue
import time
import tkinter as tk
from PIL import Image, ImageTk
import customtkinter as ctk

# Import detector module
from detector import HandDetector

# Configure CustomTkinter appearance
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class VideoProcessor(threading.Thread):
    """
    Background worker thread that handles camera capture, MediaPipe tracking,
    virtual painting logic, frame merging, and queue-based delivery.
    """
    def __init__(self, frame_queue, detector):
        super().__init__()
        self.frame_queue = frame_queue
        self.running = True
        
        # Thread-safe control flags
        self.camera_index = 0
        self.detection_con = 0.5
        self.track_con = 0.5
        self.paint_mode = True
        self.brush_color = (255, 229, 0)  # BGR Cyan preset
        self.brush_size = 8
        self.eraser_mode = False
        self.clear_canvas_flag = False
        
        # Draw coordinates tracking
        self.prev_x, self.prev_y = 0, 0
        self.canvas = None
        
        self.cap = None
        self.detector = detector

    def run(self):
        prev_camera_index = -1
        
        while self.running:
            # Handle camera initialization/switching
            if self.camera_index != prev_camera_index:
                if self.cap is not None:
                    self.cap.release()
                self.cap = cv2.VideoCapture(self.camera_index)
                self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                prev_camera_index = self.camera_index
                
            # If camera fails, feed elegant error screen
            if not self.cap or not self.cap.isOpened():
                error_img = np.zeros((480, 640, 3), dtype=np.uint8)
                # Dark ambient background
                cv2.rectangle(error_img, (0, 0), (640, 480), (18, 18, 22), -1)
                cv2.putText(error_img, "Webcam Not Found or Busy", (100, 200), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (50, 50, 255), 2, cv2.LINE_AA)
                cv2.putText(error_img, f"Target Camera Source Index: {self.camera_index}", (150, 250), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (150, 150, 150), 1, cv2.LINE_AA)
                cv2.putText(error_img, "Please connect a camera or pick another source.", (90, 290), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (120, 120, 120), 1, cv2.LINE_AA)
                
                self.frame_queue.put({
                    'frame': error_img,
                    'fps': 0.0,
                    'hands_count': 0,
                    'gesture': 'None',
                    'active': False
                })
                time.sleep(0.3)
                continue

            t1 = time.time()
            success, frame = self.cap.read()
            if not success:
                time.sleep(0.01)
                continue
                
            # Flip image horizontally for intuitive mirror-like interactions
            frame = cv2.flip(frame, 1)
            
            # Sync parameters to MediaPipe on-the-fly
            self.detector.update_parameters(self.detection_con, self.track_con)
            
            # Run landmark tracking (with defensive exception handling during shutdowns)
            try:
                frame = self.detector.find_hands(frame, draw=True, draw_neon=True)
                lm_list = self.detector.find_position(frame)
            except Exception:
                if not self.running:
                    break
                lm_list = []
            
            # Initialize painting canvas dynamically to match current camera resolution
            if self.canvas is None or self.canvas.shape[:2] != frame.shape[:2]:
                self.canvas = np.zeros_like(frame)
                
            # Clear canvas if requested
            if self.clear_canvas_flag:
                self.canvas = np.zeros_like(frame)
                self.clear_canvas_flag = False
                
            hands_count = len(lm_list)
            active_gesture = "Tracking"
            
            if hands_count > 0:
                # Capture principal hand
                hand = lm_list[0]
                fingers = self.detector.fingers_up(hand)
                active_gesture = self.detector.detect_gesture(hand, fingers)
                
                if self.paint_mode:
                    if active_gesture == "Pointing":
                        cx, cy = hand["landmarks"][8][1], hand["landmarks"][8][2]
                        
                        # Draw modern glow cursor preview
                        cursor_color = (255, 255, 255) if self.eraser_mode else self.brush_color
                        cv2.circle(frame, (cx, cy), self.brush_size + 4, cursor_color, 2, cv2.LINE_AA)
                        cv2.circle(frame, (cx, cy), 3, (255, 255, 255), -1, cv2.LINE_AA)
                        
                        # Smooth draw canvas lines between consecutive frames
                        if self.prev_x == 0 and self.prev_y == 0:
                            self.prev_x, self.prev_y = cx, cy
                            
                        paint_color = (0, 0, 0) if self.eraser_mode else self.brush_color
                        cv2.line(self.canvas, (self.prev_x, self.prev_y), (cx, cy), 
                                 paint_color, self.brush_size, cv2.LINE_AA)
                        
                        self.prev_x, self.prev_y = cx, cy
                    else:
                        # Reset tracking points on gesture lift to avoid accidental connection lines
                        self.prev_x, self.prev_y = 0, 0
            else:
                self.prev_x, self.prev_y = 0, 0
                
            # Merge paint canvas overlay on top of webcam capture frame
            gray_canvas = cv2.cvtColor(self.canvas, cv2.COLOR_BGR2GRAY)
            _, threshold_inv = cv2.threshold(gray_canvas, 10, 255, cv2.THRESH_BINARY_INV)
            frame = cv2.bitwise_and(frame, frame, mask=threshold_inv)
            frame = cv2.bitwise_or(frame, self.canvas)
            
            # FPS Calculation
            fps = 1.0 / (time.time() - t1)
            
            # Deliver processed frame payload to the GUI
            if self.frame_queue.qsize() < 2:
                self.frame_queue.put({
                    'frame': frame,
                    'fps': fps,
                    'hands_count': hands_count,
                    'gesture': active_gesture,
                    'active': True
                })
                
        # Clean up OpenCV captures on termination
        if self.cap is not None:
            self.cap.release()

class AetherPaintApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Aether Vision: Hand Paint & Track")
        self.root.geometry("1100x680")
        self.root.minsize(1000, 600)
        self.root.configure(fg_color="#111116")
        
        # Thread safe Frame Queue
        self.frame_queue = queue.Queue()
        
        # Initialize detector in the main thread to ensure proper C-bindings and DLL load
        self.detector = HandDetector(detection_con=0.5, track_con=0.5)
        
        # Spawn & launch background processor
        self.processor = VideoProcessor(self.frame_queue, self.detector)
        self.processor.start()
        
        # Establish dynamic window close safety handler
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        
        # Color palettes catalog
        self.colors_config = {
            "cyan": {"bgr": (255, 229, 0), "hex": "#00E5FF"},
            "magenta": {"bgr": (127, 0, 255), "hex": "#FF007F"},
            "green": {"bgr": (102, 255, 0), "hex": "#00FF66"},
            "yellow": {"bgr": (0, 234, 255), "hex": "#FFEA00"},
            "orange": {"bgr": (0, 128, 255), "hex": "#FF8F00"}
        }
        
        self.current_color_name = "cyan"
        self.color_buttons = {}
        
        self.build_ui()
        self.update_gui_loop()

    def build_ui(self):
        """
        Builds the entire modern dark-themed neon layout.
        """
        # ==================== HEADER ====================
        self.header_frame = ctk.CTkFrame(self.root, height=75, corner_radius=0, fg_color="#0E0E12", border_width=1, border_color="#1F1F24")
        self.header_frame.pack(side="top", fill="x")
        self.header_frame.pack_propagate(False)
        
        self.title_label = ctk.CTkLabel(
            self.header_frame, 
            text="AETHER VISION", 
            font=ctk.CTkFont(family="Segoe UI", size=24, weight="bold"),
            text_color="#00E5FF"
        )
        self.title_label.pack(side="left", padx=(25, 5), pady=10)
        
        self.subtitle_label = ctk.CTkLabel(
            self.header_frame, 
            text="|   REAL-TIME AIR CANVAS & GESTURE SYSTEM", 
            font=ctk.CTkFont(family="Segoe UI", size=13, weight="normal"),
            text_color="#6F6F7E"
        )
        self.subtitle_label.pack(side="left", pady=(13, 10))
        
        # Active status indicator in header
        self.status_indicator = ctk.CTkLabel(
            self.header_frame,
            text="● SYSTEM ONLINE",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color="#00FF66"
        )
        self.status_indicator.pack(side="right", padx=25)

        # ==================== MAIN BODY ====================
        self.body_frame = ctk.CTkFrame(self.root, fg_color="transparent")
        self.body_frame.pack(side="top", fill="both", expand=True, padx=20, pady=20)
        
        # Right Side (Scrollable Controls Panel) - Pack this first to reserve its 320px width on the right
        self.right_panel = ctk.CTkScrollableFrame(
            self.body_frame, 
            width=320, 
            fg_color="#181822", 
            corner_radius=16, 
            border_width=1, 
            border_color="#22222E"
        )
        self.right_panel.pack(side="right", fill="both", padx=(10, 0))
        
        # Left Side (Webcam Screen Card) - Pack this second to expand in the remaining left space
        self.left_panel = ctk.CTkFrame(self.body_frame, fg_color="#181822", corner_radius=16, border_width=1, border_color="#22222E")
        self.left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        self.video_display = ctk.CTkLabel(self.left_panel, text="", corner_radius=12)
        self.video_display.pack(fill="both", expand=True, padx=15, pady=15)
        
        # 1. Mode card
        self.mode_frame = ctk.CTkFrame(self.right_panel, fg_color="#1E1E2A", corner_radius=12, border_width=1, border_color="#2A2A3A")
        self.mode_frame.pack(fill="x", pady=(5, 12), padx=5)
        
        self.mode_header = ctk.CTkLabel(
            self.mode_frame, 
            text="INTERACTION MODE", 
            font=ctk.CTkFont(size=12, weight="bold"), 
            text_color="#8F8FA3"
        )
        self.mode_header.pack(anchor="w", padx=15, pady=(10, 5))
        
        self.mode_selector = ctk.CTkSegmentedButton(
            self.mode_frame,
            values=["Air Painting", "Hand Tracking"],
            command=self.on_mode_change,
            selected_color="#00E5FF",
            fg_color="#12121B"
        )
        self.mode_selector.pack(fill="x", padx=15, pady=(5, 12))
        self.mode_selector.set("Air Painting")

        # 2. Brush card (Canvas Options)
        self.brush_frame = ctk.CTkFrame(self.right_panel, fg_color="#1E1E2A", corner_radius=12, border_width=1, border_color="#2A2A3A")
        self.brush_frame.pack(fill="x", pady=12, padx=5)
        
        self.brush_header = ctk.CTkLabel(
            self.brush_frame, 
            text="BRUSH CONFIGURATION", 
            font=ctk.CTkFont(size=12, weight="bold"), 
            text_color="#8F8FA3"
        )
        self.brush_header.pack(anchor="w", padx=15, pady=(10, 5))
        
        # Brush Size Slider
        self.size_label_row = ctk.CTkFrame(self.brush_frame, fg_color="transparent")
        self.size_label_row.pack(fill="x", padx=15, pady=(5, 2))
        
        self.size_title = ctk.CTkLabel(self.size_label_row, text="Brush Size", font=ctk.CTkFont(size=12))
        self.size_title.pack(side="left")
        
        self.brush_size_value_lbl = ctk.CTkLabel(
            self.size_label_row, 
            text="8 px", 
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#00E5FF"
        )
        self.brush_size_value_lbl.pack(side="right")
        
        self.size_slider = ctk.CTkSlider(
            self.brush_frame, 
            from_=2, 
            to=35, 
            number_of_steps=33, 
            command=self.on_brush_size_change,
            button_color="#00E5FF",
            button_hover_color="#00B0FF"
        )
        self.size_slider.pack(fill="x", padx=15, pady=(0, 12))
        self.size_slider.set(8)
        
        # Paint Palette preset row
        self.palette_label = ctk.CTkLabel(self.brush_frame, text="Neon Colors Preset", font=ctk.CTkFont(size=12))
        self.palette_label.pack(anchor="w", padx=15, pady=(0, 5))
        
        self.palette_container = ctk.CTkFrame(self.brush_frame, fg_color="transparent")
        self.palette_container.pack(fill="x", padx=15, pady=(0, 12))
        
        # Color circle buttons
        for col_name, data in self.colors_config.items():
            btn = ctk.CTkButton(
                self.palette_container,
                text="",
                fg_color=data["hex"],
                hover_color=data["hex"],
                width=32,
                height=32,
                corner_radius=16,
                command=lambda name=col_name: self.on_color_preset_change(name)
            )
            btn.pack(side="left", padx=(0, 8))
            self.color_buttons[col_name] = btn
            
        # Eraser Toggle Mode
        self.eraser_btn = ctk.CTkButton(
            self.brush_frame,
            text="Toggle Eraser",
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#12121B",
            hover_color="#2A2A3E",
            border_width=1,
            border_color="#3A3A4E",
            command=self.toggle_eraser_mode
        )
        self.eraser_btn.pack(fill="x", padx=15, pady=(0, 15))
        
        # Draw dynamic active indicator
        self.on_color_preset_change("cyan")

        # 3. Model Parameters Card
        self.params_frame = ctk.CTkFrame(self.right_panel, fg_color="#1E1E2A", corner_radius=12, border_width=1, border_color="#2A2A3A")
        self.params_frame.pack(fill="x", pady=12, padx=5)
        
        self.params_header = ctk.CTkLabel(
            self.params_frame, 
            text="DETECTION INTENSITY", 
            font=ctk.CTkFont(size=12, weight="bold"), 
            text_color="#8F8FA3"
        )
        self.params_header.pack(anchor="w", padx=15, pady=(10, 5))
        
        # Detection Confidence
        self.det_label_row = ctk.CTkFrame(self.params_frame, fg_color="transparent")
        self.det_label_row.pack(fill="x", padx=15, pady=(5, 2))
        self.det_title = ctk.CTkLabel(self.det_label_row, text="Min Detect Confidence", font=ctk.CTkFont(size=12))
        self.det_title.pack(side="left")
        self.det_val_lbl = ctk.CTkLabel(self.det_label_row, text="0.50", font=ctk.CTkFont(size=12, weight="bold"), text_color="#FF007F")
        self.det_val_lbl.pack(side="right")
        
        self.det_slider = ctk.CTkSlider(self.params_frame, from_=0.1, to=1.0, command=self.on_det_change)
        self.det_slider.pack(fill="x", padx=15, pady=(0, 10))
        self.det_slider.set(0.5)
        
        # Tracking Confidence
        self.track_label_row = ctk.CTkFrame(self.params_frame, fg_color="transparent")
        self.track_label_row.pack(fill="x", padx=15, pady=(5, 2))
        self.track_title = ctk.CTkLabel(self.track_label_row, text="Min Track Confidence", font=ctk.CTkFont(size=12))
        self.track_title.pack(side="left")
        self.track_val_lbl = ctk.CTkLabel(self.track_label_row, text="0.50", font=ctk.CTkFont(size=12, weight="bold"), text_color="#FF007F")
        self.track_val_lbl.pack(side="right")
        
        self.track_slider = ctk.CTkSlider(self.params_frame, from_=0.1, to=1.0, command=self.on_track_change)
        self.track_slider.pack(fill="x", padx=15, pady=(0, 15))
        self.track_slider.set(0.5)

        # 4. Device Selector Card
        self.device_frame = ctk.CTkFrame(self.right_panel, fg_color="#1E1E2A", corner_radius=12, border_width=1, border_color="#2A2A3A")
        self.device_frame.pack(fill="x", pady=12, padx=5)
        
        self.device_header = ctk.CTkLabel(
            self.device_frame, 
            text="VIDEO SOURCE", 
            font=ctk.CTkFont(size=12, weight="bold"), 
            text_color="#8F8FA3"
        )
        self.device_header.pack(anchor="w", padx=15, pady=(10, 5))
        
        self.camera_select = ctk.CTkOptionMenu(
            self.device_frame,
            values=["Webcam 0 (Primary)", "Webcam 1 (Secondary)", "Webcam 2 (External)"],
            command=self.on_camera_select,
            fg_color="#12121B",
            button_color="#2A2A3E",
            button_hover_color="#3A3A4E"
        )
        self.camera_select.pack(fill="x", padx=15, pady=(5, 15))
        
        # 5. Core utilities Actions
        self.clear_btn = ctk.CTkButton(
            self.right_panel,
            text="CLEAR AIR CANVAS",
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="#D32F2F",
            hover_color="#C62828",
            height=40,
            corner_radius=8,
            command=self.clear_painting_canvas
        )
        self.clear_btn.pack(fill="x", pady=(10, 20), padx=5)

        # ==================== BOTTOM STATUS BAR ====================
        self.status_bar = ctk.CTkFrame(self.root, height=45, corner_radius=0, fg_color="#0E0E12", border_width=1, border_color="#1F1F24")
        self.status_bar.pack(side="bottom", fill="x")
        self.status_bar.pack_propagate(False)
        
        # Grid layout inside status bar
        self.status_bar.grid_columnconfigure(0, weight=1)
        self.status_bar.grid_columnconfigure(1, weight=1)
        self.status_bar.grid_columnconfigure(2, weight=1)
        
        self.fps_meter = ctk.CTkLabel(
            self.status_bar, 
            text="CORE FRAME RATE: -- FPS", 
            font=ctk.CTkFont(family="Consolas", size=12, weight="bold"),
            text_color="#8F8FA3"
        )
        self.fps_meter.grid(row=0, column=0, padx=20, sticky="w", pady=10)
        
        # Gesture Badge container
        self.gesture_badge_container = ctk.CTkFrame(self.status_bar, fg_color="transparent")
        self.gesture_badge_container.grid(row=0, column=1, pady=7)
        
        self.gesture_lbl = ctk.CTkLabel(
            self.gesture_badge_container, 
            text="ACTIVE GESTURE: ", 
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#6F6F7E"
        )
        self.gesture_lbl.pack(side="left")
        
        self.gesture_badge = ctk.CTkLabel(
            self.gesture_badge_container, 
            text="TRACKING", 
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            fg_color="#333333",
            text_color="#FFFFFF",
            corner_radius=4,
            width=100,
            height=22
        )
        self.gesture_badge.pack(side="left", padx=5)
        
        self.hands_counter_lbl = ctk.CTkLabel(
            self.status_bar, 
            text="HANDS DETECTED: 0", 
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#8F8FA3"
        )
        self.hands_counter_lbl.grid(row=0, column=2, padx=20, sticky="e", pady=10)

    # Event Callbacks
    def on_mode_change(self, value):
        if value == "Air Painting":
            self.processor.paint_mode = True
            self.brush_frame.pack(fill="x", pady=12, padx=5, before=self.params_frame)
            self.clear_btn.pack(fill="x", pady=(10, 20), padx=5)
        else:
            self.processor.paint_mode = False
            self.brush_frame.pack_forget()
            self.clear_btn.pack_forget()

    def on_brush_size_change(self, value):
        self.processor.brush_size = int(value)
        self.brush_size_value_lbl.configure(text=f"{int(value)} px")

    def on_color_preset_change(self, color_name):
        self.current_color_name = color_name
        self.processor.eraser_mode = False
        self.eraser_btn.configure(fg_color="#12121B", border_color="#3A3A4E", text_color="#FFFFFF")
        
        # Color selected is BGR formatted for OpenCV
        self.processor.brush_color = self.colors_config[color_name]["bgr"]
        
        # Highlight Selected Color Preset
        for name, btn in self.color_buttons.items():
            if name == color_name:
                btn.configure(border_width=3, border_color="#FFFFFF")
            else:
                btn.configure(border_width=0)

    def toggle_eraser_mode(self):
        if self.processor.eraser_mode:
            # Revert to current color preset
            self.on_color_preset_change(self.current_color_name)
        else:
            self.processor.eraser_mode = True
            self.eraser_btn.configure(fg_color="#FF8F00", border_color="#FF8F00", text_color="#000000")
            # De-highlight all color buttons
            for name, btn in self.color_buttons.items():
                btn.configure(border_width=0)

    def on_det_change(self, value):
        self.processor.detection_con = float(value)
        self.det_val_lbl.configure(text=f"{value:.2f}")

    def on_track_change(self, value):
        self.processor.track_con = float(value)
        self.track_val_lbl.configure(text=f"{value:.2f}")

    def on_camera_select(self, value):
        # Extract source ID from dropdown (e.g. "Webcam 0 (Primary)" -> index 0)
        idx = int(value.split(" ")[1])
        self.processor.camera_index = idx

    def clear_painting_canvas(self):
        self.processor.clear_canvas_flag = True

    # Main UI loop thread polling
    def update_gui_loop(self):
        try:
            # Poll frame packets from thread queue
            while True:
                packet = self.frame_queue.get_nowait()
                
                # Render webcam frame
                frame = packet['frame']
                h, w, c = frame.shape
                
                # Dynamic aspect ratio fitting
                disp_w = self.left_panel.winfo_width() - 30
                disp_h = self.left_panel.winfo_height() - 30
                
                if disp_w <= 10 or disp_h <= 10:
                    disp_w, disp_h = 640, 480
                
                # Resize keeping proportion and locking aspect ratio
                scale = min(disp_w / w, disp_h / h)
                new_w = max(int(w * scale), 10)
                new_h = max(int(h * scale), 10)
                
                frame_resized = cv2.resize(frame, (new_w, new_h))
                
                # Convert BGR OpenCV frame to TK compatible photo
                rgb_img = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
                pil_img = Image.fromarray(rgb_img)
                tk_img = ImageTk.PhotoImage(image=pil_img)
                
                self.video_display.img_tk = tk_img  # Protect from Garbage Collection
                self.video_display.configure(image=tk_img)
                
                # Update bottom metrics
                self.fps_meter.configure(text=f"CORE FRAME RATE: {packet['fps']:.1f} FPS")
                self.hands_counter_lbl.configure(text=f"HANDS DETECTED: {packet['hands_count']}")
                
                # Style gesture badge based on active gesture
                gesture = packet['gesture']
                self.gesture_badge.configure(text=gesture.upper())
                
                if gesture == "Pointing":
                    self.gesture_badge.configure(fg_color="#00E5FF", text_color="#0F0F14") # Cyan
                elif gesture == "Open Hand":
                    self.gesture_badge.configure(fg_color="#00FF66", text_color="#0F0F14") # Green
                elif gesture == "Peace Sign":
                    self.gesture_badge.configure(fg_color="#FF007F", text_color="#FFFFFF") # Pink
                elif gesture == "Fist":
                    self.gesture_badge.configure(fg_color="#D32F2F", text_color="#FFFFFF") # Red
                elif gesture == "Thumbs Up":
                    self.gesture_badge.configure(fg_color="#FFEA00", text_color="#0F0F14") # Yellow
                elif gesture == "Thumbs Down":
                    self.gesture_badge.configure(fg_color="#FF8F00", text_color="#0F0F14") # Orange
                else:
                    self.gesture_badge.configure(fg_color="#2A2A3E", text_color="#8F8FA3") # Default Grey
                
                # Update online LED indicator if frame active
                if packet['active']:
                    self.status_indicator.configure(text="● SYSTEM ONLINE", text_color="#00FF66")
                else:
                    self.status_indicator.configure(text="○ OFFLINE", text_color="#FF3B30")
                    
        except queue.Empty:
            pass
            
        # Recursive callback after 15ms (~60FPS refresh)
        self.root.after(15, self.update_gui_loop)

    def on_close(self):
        """
        Graceful cleanup code ensuring camera release and background thread join.
        Prevents locking OpenCV resources or hanging background processes.
        """
        self.processor.running = False
        self.processor.join(timeout=1.0)
        self.root.destroy()

if __name__ == "__main__":
    root = ctk.CTk()
    app = AetherPaintApp(root)
    root.mainloop()
