#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Mini Notepad++ - Konsol Tabanlı Metin Editörü
"""

import curses
import os
import sys

from editor import Editor
from file_manager import FileManager

# Renk çiftleri
COLOR_NORMAL = 1
COLOR_SELECTED = 2
COLOR_TOOLBOX = 3
COLOR_STATUS = 4
COLOR_SEARCH = 5
COLOR_HIGHLIGHT = 6
COLOR_LINENUM = 7

class TextEditor:
    def __init__(self):
        self.editor = Editor()
        self.file_manager = None
        self.mode = "edit"  # "edit", "file_manager", "search", "replace"
        self.search_query = ""
        self.replace_old = ""
        self.replace_new = ""
        self.input_buffer = ""
        self.input_prompt = ""
        self.scroll_row = 0
        self.scroll_col = 0
        
    def init_colors(self):
        """Renkleri başlat"""
        curses.start_color()
        curses.use_default_colors()
        
        # Renk çiftleri
        curses.init_pair(COLOR_NORMAL, curses.COLOR_WHITE, -1)
        curses.init_pair(COLOR_SELECTED, curses.COLOR_BLACK, curses.COLOR_YELLOW)
        curses.init_pair(COLOR_TOOLBOX, curses.COLOR_BLACK, curses.COLOR_WHITE)
        curses.init_pair(COLOR_STATUS, curses.COLOR_CYAN, -1)
        curses.init_pair(COLOR_SEARCH, curses.COLOR_BLACK, curses.COLOR_BLUE)
        curses.init_pair(COLOR_HIGHLIGHT, curses.COLOR_BLACK, curses.COLOR_RED)
        curses.init_pair(COLOR_LINENUM, curses.COLOR_GREEN, -1)
        
        # İmleci gizle (bazı terminallerde sorun olabilir)
        try:
            curses.curs_set(1)
        except:
            pass
    
    def draw_toolbox(self, stdscr, width):
        """Üst şeridi çiz"""
        toolbox_items = [
            "Dosya İşlemleri:",
            "Aç(Ctrl+O)",
            "Kaydet(Ctrl+S)",
            "Farklı Kaydet(Ctrl+Shift+S)",
            "|",
            "Düzenle:",
            "Bul(Ctrl+F)",
            "Değiştir(Ctrl+H)",
            "Geri Al(Ctrl+Z)",
            "|",
            "Çıkış(ESC)"
        ]
        
        line = " ".join(toolbox_items)
        line = line[:width-1]
        
        # Arka planı doldur
        stdscr.addstr(0, 0, line + " " * (width - len(line) - 1), 
                     curses.color_pair(COLOR_TOOLBOX))
    
    def draw_status(self, stdscr, height, width):
        """Durum çubuğunu çiz"""
        if self.mode == "search":
            status = f" Ara: {self.input_buffer} | ESC: İptal | Enter: Ara"
        elif self.mode == "replace_old":
            status = f" Değiştir - Eski: {self.input_buffer} | ESC: İptal"
        elif self.mode == "replace_new":
            status = f" Değiştir - Yeni: {self.input_buffer} | ESC: İptal | Enter: Değiştir"
        else:
            filename = self.editor.filename or "Yeni Dosya"
            modified = "*" if self.editor.modified else ""
            cursor_pos = f"Satır {self.editor.cursor_row + 1}, Sütun {self.editor.cursor_col + 1}"
            status = f" {filename}{modified} | {cursor_pos} | Arama: {len(self.editor.search_results)} sonuç"
        
        status = status[:width-1]
        stdscr.addstr(height - 1, 0, status, curses.color_pair(COLOR_STATUS))
    
    def is_in_selection(self, row, col):
        """Karakter seçim içinde mi kontrol et"""
        if self.editor.selection_start is None:
            return False
        
        start_row, start_col = self.editor.selection_start
        if self.editor.selecting:
            end_row, end_col = self.editor.cursor_row, self.editor.cursor_col
        else:
            end_row, end_col = self.editor.selection_end or (self.editor.cursor_row, self.editor.cursor_col)
        
        # Normalize
        if (start_row, start_col) > (end_row, end_col):
            start_row, end_row = end_row, start_row
            start_col, end_col = end_col, start_col
        
        if row < start_row or row > end_row:
            return False
        if row == start_row and col < start_col:
            return False
        if row == end_row and col >= end_col:
            return False
        return True
    
    def is_in_search(self, row, col):
        """Karakter arama sonucu içinde mi"""
        for r, start, end in self.editor.search_results:
            if r == row and start <= col < end:
                return True
        return False
    
    def draw_editor(self, stdscr, height, width):
        """Editör alanını çiz"""
        editor_height = height - 3  # Toolbox ve status bar hariç
        editor_width = width - 6    # Satır numaraları için yer
        
        # Scroll hesapla
        if self.editor.cursor_row >= self.scroll_row + editor_height:
            self.scroll_row = self.editor.cursor_row - editor_height + 1
        if self.editor.cursor_row < self.scroll_row:
            self.scroll_row = self.editor.cursor_row
            
        if self.editor.cursor_col >= self.scroll_col + editor_width:
            self.scroll_col = self.editor.cursor_col - editor_width + 1
        if self.editor.cursor_col < self.scroll_col:
            self.scroll_col = max(0, self.editor.cursor_col - editor_width // 2)
        
        # Satırları çiz
        for i in range(editor_height):
            row_idx = self.scroll_row + i
            y = 1 + i
            
            if row_idx >= len(self.editor.lines):
                # Boş satır
                stdscr.addstr(y, 0, "~" + " " * (width - 2))
                continue
            
            line = self.editor.lines[row_idx]
            
            # Satır numarası
            line_num = f"{row_idx + 1:4d} "
            stdscr.addstr(y, 0, line_num, curses.color_pair(COLOR_LINENUM))
            
            # Satır içeriği
            visible_line = line[self.scroll_col:self.scroll_col + editor_width]
            x = 6
            
            for j, char in enumerate(visible_line):
                col_idx = self.scroll_col + j
                
                # Karakter özellikleri
                if self.is_in_selection(row_idx, col_idx):
                    attr = curses.color_pair(COLOR_SELECTED)
                elif self.is_in_search(row_idx, col_idx):
                    attr = curses.color_pair(COLOR_SEARCH)
                else:
                    attr = curses.color_pair(COLOR_NORMAL)
                
                try:
                    stdscr.addstr(y, x + j, char, attr)
                except:
                    # Bazı karakterler çizilemeyebilir
                    pass
            
            # Satır sonunu doldur
            remaining = editor_width - len(visible_line)
            if remaining > 0:
                try:
                    stdscr.addstr(y, x + len(visible_line), " " * remaining)
                except:
                    pass
        
        # İmleci konumlandır
        cursor_y = 1 + (self.editor.cursor_row - self.scroll_row)
        cursor_x = 6 + (self.editor.cursor_col - self.scroll_col)
        
        if 0 <= cursor_y < height - 1 and 0 <= cursor_x < width:
            try:
                stdscr.move(cursor_y, cursor_x)
            except:
                pass
    
    def handle_edit_mode(self, stdscr, key):
        """Edit modu tuş işlemleri"""
        if key == curses.KEY_UP:
            self.editor.move_cursor(-1, 0)
        elif key == curses.KEY_DOWN:
            self.editor.move_cursor(1, 0)
        elif key == curses.KEY_LEFT:
            self.editor.move_cursor(0, -1)
        elif key == curses.KEY_RIGHT:
            self.editor.move_cursor(0, 1)
        elif key == curses.KEY_HOME:
            self.editor.cursor_col = 0
        elif key == curses.KEY_END:
            self.editor.cursor_col = len(self.editor.lines[self.editor.cursor_row])
        elif key == curses.KEY_PPAGE:  # Page Up
            self.editor.cursor_row = max(0, self.editor.cursor_row - 10)
        elif key == curses.KEY_NPAGE:  # Page Down
            self.editor.cursor_row = min(len(self.editor.lines) - 1, self.editor.cursor_row + 10)
        elif key == 10 or key == 13:  # Enter
            self.editor.new_line()
        elif key == 127 or key == curses.KEY_BACKSPACE:  # Backspace
            self.editor.delete_char()
        elif key == 330 or key == curses.KEY_DC:  # Delete
            self.editor.delete_forward()
        elif key == 27:  # ESC - Çıkış
            if self.editor.modified:
                return "confirm_exit"
            return "exit"
        elif key == 6:  # Ctrl+F - Ara
            self.mode = "search"
            self.input_buffer = ""
            self.input_prompt = "Ara: "
        elif key == 7:  # Ctrl+G - Sonrakini bul
            self.editor.next_search_result()
        elif key == 8:  # Ctrl+H - Değiştir
            self.mode = "replace_old"
            self.input_buffer = ""
            self.input_prompt = "Eski: "
        elif key == 15:  # Ctrl+O - Aç
            self.file_manager = FileManager()
            self.file_manager.mode = "open"
            self.mode = "file_manager"
        elif key == 19:  # Ctrl+S - Kaydet
            if self.editor.filename:
                result = self.editor.save_file()
                if result is not True:
                    self.show_message(stdscr, f"Hata: {result}")
            else:
                self.file_manager = FileManager()
                self.file_manager.mode = "save"
                self.mode = "file_manager"
        elif key == 24:  # Ctrl+X - Kes
            self.editor.cut()
        elif key == 3:  # Ctrl+C - Kopyala
            self.editor.copy()
        elif key == 22:  # Ctrl+V - Yapıştır
            self.editor.paste()
        elif key == 26:  # Ctrl+Z - Geri Al
            self.editor.undo()
        elif key == 545:  # Ctrl+Shift+S - Farklı Kaydet
            self.file_manager = FileManager()
            self.file_manager.mode = "save"
            self.mode = "file_manager"
        elif 32 <= key <= 126:  # Yazdırılabilir karakterler
            self.editor.insert_char(chr(key))
        
        # Ctrl+Yön tuşları ve diğer özel kombinasyonlar
        elif key == 552:  # Ctrl+Up
            pass  # Şimdilik işlem yapma
        elif key == 517:  # Ctrl+Down
            pass
        elif key == 545:  # Ctrl+Left
            self.editor.move_word(-1)
        elif key == 560:  # Ctrl+Right
            self.editor.move_word(1)
        elif key == 23:  # Ctrl+W (kelime silme benzeri)
            self.editor.delete_word()
        
        return None
    
    def handle_file_manager(self, stdscr, key):
        """Dosya yöneticisi tuş işlemleri"""
        if key == curses.KEY_UP:
            self.file_manager.navigate_up()
        elif key == curses.KEY_DOWN:
            self.file_manager.navigate_down()
        elif key == 10 or key == 13:  # Enter
            if self.file_manager.mode == "save":
                path = self.file_manager.get_current_path()
                if path:
                    result = self.editor.save_file(path)
                    if result is True:
                        self.mode = "edit"
                        self.file_manager = None
                    else:
                        self.file_manager.message = f"Hata: {result}"
                else:
                    self.file_manager.message = "Dosya adı girin!"
            else:
                path = self.file_manager.enter()
                if path:
                    result = self.editor.load_file(path)
                    if result is True:
                        self.mode = "edit"
                        self.file_manager = None
                        self.scroll_row = 0
                        self.scroll_col = 0
                    else:
                        self.file_manager.message = f"Hata: {result}"
        elif key == 27:  # ESC - İptal
            self.mode = "edit"
            self.file_manager = None
        elif key == 127 or key == curses.KEY_BACKSPACE:
            if self.file_manager.mode == "save":
                self.file_manager.backspace()
        elif 32 <= key <= 126:
            if self.file_manager.mode == "save":
                self.file_manager.add_char(chr(key))
        
        return None
    
    def handle_search_mode(self, stdscr, key):
        """Arama modu tuş işlemleri"""
        if key == 27:  # ESC - İptal
            self.mode = "edit"
            self.editor.search_results = []
        elif key == 10 or key == 13:  # Enter - Ara
            self.editor.search(self.input_buffer)
            if self.editor.search_results:
                self.editor.next_search_result()
            self.mode = "edit"
        elif key == 127 or key == curses.KEY_BACKSPACE:
            self.input_buffer = self.input_buffer[:-1]
        elif 32 <= key <= 126:
            self.input_buffer += chr(key)
        
        return None
    
    def handle_replace_mode(self, stdscr, key):
        """Değiştirme modu tuş işlemleri"""
        if key == 27:  # ESC - İptal
            self.mode = "edit"
        elif key == 10 or key == 13:  # Enter
            if self.mode == "replace_old":
                self.replace_old = self.input_buffer
                self.input_buffer = ""
                self.mode = "replace_new"
            else:
                self.replace_new = self.input_buffer
                count = self.editor.replace_all(self.replace_old, self.replace_new)
                self.show_message(stdscr, f"{count} değişiklik yapıldı")
                self.mode = "edit"
        elif key == 127 or key == curses.KEY_BACKSPACE:
            self.input_buffer = self.input_buffer[:-1]
        elif 32 <= key <= 126:
            self.input_buffer += chr(key)
        
        return None
    
    def show_message(self, stdscr, message):
        """Kısa süreli mesaj göster"""
        height, width = stdscr.getmaxyx()
        msg = message[:width-1]
        try:
            stdscr.addstr(height - 1, 0, msg, curses.color_pair(COLOR_HIGHLIGHT))
            stdscr.refresh()
            curses.napms(1500)
        except:
            pass
    
    def run(self, stdscr):
        """Ana döngü"""
        self.init_colors()
        stdscr.timeout(100)
        
        while True:
            height, width = stdscr.getmaxyx()
            
            # Ekranı temizle
            stdscr.clear()
            
            if self.mode == "file_manager":
                self.file_manager.draw(stdscr, height, width)
            else:
                # Toolbox
                self.draw_toolbox(stdscr, width)
                
                # Editör
                self.draw_editor(stdscr, height, width)
                
                # Durum çubuğu
                self.draw_status(stdscr, height, width)
            
            stdscr.refresh()
            
            # Tuş oku
            key = stdscr.getch()
            
            if key == -1:
                continue
            
            # Moda göre işle
            if self.mode == "edit":
                result = self.handle_edit_mode(stdscr, key)
                if result == "exit":
                    break
                elif result == "confirm_exit":
                    # Kaydetme onayı
                    self.show_message(stdscr, "Kaydetmek istiyor musunuz? (e/h)")
                    stdscr.refresh()
                    confirm_key = stdscr.getch()
                    if confirm_key == ord('e') or confirm_key == ord('E'):
                        if self.editor.filename:
                            self.editor.save_file()
                        else:
                            self.file_manager = FileManager()
                            self.file_manager.mode = "save"
                            self.mode = "file_manager"
                            continue
                    elif confirm_key == ord('h') or confirm_key == ord('H'):
                        break
            elif self.mode == "file_manager":
                result = self.handle_file_manager(stdscr, key)
            elif self.mode == "search":
                result = self.handle_search_mode(stdscr, key)
            elif self.mode in ("replace_old", "replace_new"):
                result = self.handle_replace_mode(stdscr, key)


def main():
    """Program giriş noktası"""
    editor = TextEditor()
    
    try:
        curses.wrapper(editor.run)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Hata: {e}")
        sys.exit(1)
    
    print("Mini Notepad++ kapatıldı.")


if __name__ == "__main__":
    main()
