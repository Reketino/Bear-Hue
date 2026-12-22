import customtkinter as ctk

from src.services.hue_service import HueService
from src.settings.settings_manager import SettingsManager
from src.ui.themes import get_theme
from src.ui.controls_bar import ControlsBar
from src.ui.brightness_slider import BrightnessSlider
from src.ui.lights_panel import LightsPanel
from src.ui.scenes_bar import ScenesBar
from src.ui.settings_window import SettingsWindow


class MainWindow(ctk.CTk):
    
    def __init__(
        self,
        hue_service: HueService,
        settings: SettingsManager,
        ) -> None:
        super().__init__() 
        
        self.hue_service = hue_service
        self.settings = settings
        
        if self.settings.get("remember_bear_mode"):
            self.bear_mode = self.settings.get("bear_mode")
        else:
            self.bear_mode = False
            
        appearance = self.settings.get("theme")
        
        self.theme = get_theme(
            appearance=appearance,
            bear_mode=self.bear_mode,
        )
            
        self.title("Bear Hue")
        self.geometry("400x500")
        self.minsize(320, 420)
         
        self.ui_layer = ctk.CTkFrame(
            self, 
            fg_color="transparent"
        )
        self.ui_layer.pack(fill="both", expand=True)
        
            
        self.controls = ControlsBar(
            self.ui_layer, 
            self.turn_all_on, 
            self.turn_all_off, 
            self.toggle_bear_mode
        )
        self.controls.pack(fill="x", padx=15, pady=(10, 5))
        
        
        self.scenes = ScenesBar(
            self.ui_layer,
            self.hue_service,
            self.settings,
        )
        self.scenes.pack(fill="x", padx=15, pady=5)
        
        self.brightness = BrightnessSlider(
            self.ui_layer, 
            self.change_brightness
        )
        self.brightness.pack(fill="x", padx=15, pady=5)

        self.lights_panel = LightsPanel(
            self.ui_layer, 
            self.hue_service
        ) 
        self.lights_panel.pack(
            fill="both", 
            expand=True, 
            padx=15, 
            pady=(5, 10),
        )
        
        self.apply_theme()
                
        self.refresh()
        self.open_settings()
        
    def apply_theme(self) -> None:
        """Apply the currently selected theme to the main window."""
        
        self.theme = get_theme(
            appearance=self.settings.get("theme"),
            bear_mode=self.bear_mode,
        )
        
        theme = self.theme
        
        self.configure(fg_color=theme.background)
        
        if self.bear_mode:
            self.controls.bear_banner.grid()
            self.controls.glow.configure(
                fg_color=theme.glow,
            )
        else:
            self.controls.bear_banner.grid_remove()
            self.controls.glow.configure(
                fg_color="transparent",
            )
            
            self.scenes.set_bear_mode(self.bear_mode)
            
            self.brightness.slider.configure(
                progress_color=theme.slider_progress,
                button_color=theme.slider_button,
                button_hover_color=theme.slider_button_hover,
                fg_color=theme.slider_background,
                border_width=0,
            )
            
            for row in self.lights_panel.light_rows.values():
                row.set_bear_mode(self.bear_mode)
                
                row.configure(
                    fg_color=theme.card,
                    border_color=theme.border,
                    border_width=0 if self.bear_mode else 1,
                )
                
                row.brightness_bar.configure(
                    fg_color=theme.slider_background,
                    progress_color=theme.accent,
                )
            
    def enable_bear_mode(self):
        self.configure(fg_color="#0B0F0D")
        self.controls.bear_banner.grid()
        self.controls.glow.configure(
            fg_color="#1f3d2b"
        )
        self.scenes.set_bear_mode(True)
        bear_color = "#6BAF92"
        self.brightness.slider.configure(
            progress_color=bear_color,
            button_color="#506D06",
            button_hover_color= "#354A00"
        )
        for row in self.lights_panel.light_rows.values():
            row.set_bear_mode(True)
            row.configure(
                fg_color="#18201B",
                border_width=0
            )
            
            row.brightness_bar.configure(
                fg_color="#0E1310",
                progress_color="#6BAF92"
            )

          
    def disable_bear_mode(self):
        self.controls.bear_banner.grid_remove()
        for row in self.lights_panel.light_rows.values():
            row.set_bear_mode(False)
        self.apply_theme()
        
        
    def toggle_bear_mode(self):
        self.bear_mode = not self.bear_mode
       
        if self.settings.get("remember_bear_mode"): 
            self.settings.set(
                "bear_mode",
                self.bear_mode,
            )
            
        if self.bear_mode:
            self.enable_bear_mode()
        else:
            self.disable_bear_mode()    
    
           
    def refresh(self):
        states = self.hue_service.get_all_light_state()
        self.lights_panel.update_lights(states)
        
        brightness = self.hue_service.get_average_brightness(states)
        
        if not self.brightness.is_dragging:
            current = int(self.brightness.slider.get())
            
            if abs(current - brightness) >= 1:
                self.brightness.slider.set(brightness)
                
        refresh_interval = self.settings.get("refresh_interval")
        self.after(refresh_interval, self.refresh)
    
                                             
    def change_brightness(self, value):
        value = int(value)
        self.hue_service.set_all_brightness(value)
        if self.bear_mode:
            color = self._get_bear_color(value)
            self.brightness.slider.configure(
                progress_color=color,
                button_color=color
            )
            for row in self.lights_panel.light_rows.values():
                row.configure(border_color=color)
            soft_glow = "#1A221D"
            self.controls.glow.configure(fg_color=soft_glow)
            
    def open_settings(self):
        SettingsWindow(
            self,
            self.settings,
            self.scenes
        )
               
    def turn_all_on(self):
        self.hue_service.turn_all_on()
        
    def turn_all_off(self):
        self.hue_service.turn_off_all()
        
    def _get_bear_color(self, value: int) -> str:
        intensity = int (40 + (value / 100) * 120)
        r = int(intensity * 0.3)
        g = intensity 
        b = int(intensity * 0.4)
        return f"#{r:02x}{g:02x}{b:02x}"
        
        
        