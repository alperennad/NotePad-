"""
Dosya yöneticisi - dosya gezinme, açma, kaydetme
"""

import os
import curses

class FileManager:
    def __init__(self):
        self.current_dir = os.getcwd()
        self.selected_idx = 0
        self.items = []
        self.scroll_offset = 0
        self.mode = "open"  # "open" veya "save"
        self.filename_input = ""
        self.message = ""
        self.refresh()
    
    def refresh(self):
        """Dizin içeriğini yenile"""
        try:
            self.items = []
            # Üst dizin
            parent = os.path.dirname(self.current_dir)
            if parent != self.current_dir:
                self.items.append(("[..]", parent, True))
            
            # Dizin içeriği
            entries = sorted(os.listdir(self.current_dir))
            
            # Önce klasörler
            for entry in entries:
                full_path = os.path.join(self.current_dir, entry)
                if os.path.isdir(full_path):
                    self.items.append((f"[{entry}]", full_path, True))
            
            # Sonra dosyalar
            for entry in entries:
                full_path = os.path.join(self.current_dir, entry)
                if os.path.isfile(full_path):
                    self.items.append((entry, full_path, False))
            
            self.selected_idx = min(self.selected_idx, len(self.items) - 1)
            if self.selected_idx < 0:
                self.selected_idx = 0
        except PermissionError:
            self.message = "Erişim reddedildi!"
            self.items = [("[..]", os.path.dirname(self.current_dir), True)]
    
    def navigate_up(self):
        """Yukarı hareket"""
        if self.selected_idx > 0:
            self.selected_idx -= 1
            if self.selected_idx < self.scroll_offset:
                self.scroll_offset = self.selected_idx
    
    def navigate_down(self):
        """Aşağı hareket"""
        if self.selected_idx < len(self.items) - 1:
            self.selected_idx += 1
    
    def enter(self):
        """Seçili öğeye gir"""
        if not self.items:
            return None
        
        name, path, is_dir = self.items[self.selected_idx]
        
        if is_dir:
            self.current_dir = path
            self.selected_idx = 0
            self.scroll_offset = 0
            self.refresh()
            return None
        else:
            # Dosya seçildi
            return path
    
    def get_current_path(self):
        """Geçerli tam yolu döndür"""
        if self.filename_input:
            return os.path.join(self.current_dir, self.filename_input)
        elif self.items and self.selected_idx < len(self.items):
            name, path, is_dir = self.items[self.selected_idx]
            if not is_dir:
                return path
        return None
    
    def add_char(self, char):
        """Dosya adına karakter ekle"""
        self.filename_input += char
    
    def backspace(self):
        """Dosya adından karakter sil"""
        self.filename_input = self.filename_input[:-1]
    
    def draw(self, stdscr, height, width):
        """Dosya yöneticisini çiz"""
        # Temizle
        for y in range(height - 1):
            stdscr.addstr(y, 0, " " * width)
        
        # Başlık
        title = f" Dosya Yöneticisi - {'Aç' if self.mode == 'open' else 'Kaydet'} "
        if self.mode == "save":
            title += f"(Dosya adı: {self.filename_input})"
        
        stdscr.addstr(0, 0, title[:width-1], 
                     curses.color_pair(3) | curses.A_BOLD)
        
        # Mevcut dizin
        stdscr.addstr(1, 0, f"Konum: {self.current_dir[:width-10]}", 
                     curses.color_pair(4))
        
        # Ayrıç
        stdscr.addstr(2, 0, "-" * min(width-1, 80))
        
        # Liste
        list_height = height - 6
        
        # Scroll hesapla
        if self.selected_idx >= self.scroll_offset + list_height:
            self.scroll_offset = self.selected_idx - list_height + 1
        if self.selected_idx < self.scroll_offset:
            self.scroll_offset = self.selected_idx
        
        for i in range(list_height):
            idx = self.scroll_offset + i
            if idx >= len(self.items):
                break
            
            name, path, is_dir = self.items[idx]
            y = 3 + i
            
            # Seçili öğeyi vurgula
            if idx == self.selected_idx:
                attr = curses.color_pair(5) | curses.A_BOLD
                display = f"> {name}"
            else:
                attr = curses.color_pair(4)
                display = f"  {name}"
            
            # Türkçe karakterleri düzgün göster
            display = display[:width-3]
            try:
                stdscr.addstr(y, 0, display, attr)
            except:
                pass
        
        # Alt bilgi
        stdscr.addstr(height - 3, 0, "-" * min(width-1, 80))
        
        if self.mode == "save":
            stdscr.addstr(height - 2, 0, 
                         "Enter: Kaydet | ESC: İptal | Yaz: Dosya adı gir", 
                         curses.color_pair(4))
        else:
            stdscr.addstr(height - 2, 0, 
                         "Enter: Aç | ESC: İptal | ↑↓: Seçim", 
                         curses.color_pair(4))
        
        # Mesaj
        if self.message:
            stdscr.addstr(height - 1, 0, self.message[:width-1], 
                         curses.color_pair(6))



