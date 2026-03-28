"""
Metin editörü mantığı - içerik yönetimi, undo, kopyalama
"""

class Editor:
    def __init__(self):
        self.lines = [""]  # Her satır bir string
        self.cursor_row = 0
        self.cursor_col = 0
        self.filename = None
        self.modified = False
        
        # Undo stack
        self.undo_stack = []
        self.max_undo = 50
        
        # Seçim
        self.selection_start = None
        self.selection_end = None
        self.selecting = False
        
        # Clipboard
        self.clipboard = ""
        
        # Arama
        self.search_results = []
        self.current_search_idx = -1
        self.last_search = ""
    
    def save_state(self):
        """Undo için mevcut durumu kaydet"""
        import copy
        state = {
            'lines': copy.deepcopy(self.lines),
            'cursor_row': self.cursor_row,
            'cursor_col': self.cursor_col,
            'modified': self.modified
        }
        self.undo_stack.append(state)
        if len(self.undo_stack) > self.max_undo:
            self.undo_stack.pop(0)
    
    def undo(self):
        """Son işlemi geri al"""
        if not self.undo_stack:
            return False
        state = self.undo_stack.pop()
        self.lines = state['lines']
        self.cursor_row = state['cursor_row']
        self.cursor_col = state['cursor_col']
        self.modified = state['modified']
        self.clear_selection()
        return True
    
    def insert_char(self, char):
        """Karakter ekle"""
        self.save_state()
        line = self.lines[self.cursor_row]
        self.lines[self.cursor_row] = line[:self.cursor_col] + char + line[self.cursor_col:]
        self.cursor_col += 1
        self.modified = True
        self.clear_selection()
    
    def insert_text(self, text):
        """Çok satırlı metin ekle"""
        self.save_state()
        lines_to_insert = text.split('\n')
        current_line = self.lines[self.cursor_row]
        
        # İlk satırı mevcut satıra ekle
        before = current_line[:self.cursor_col]
        after = current_line[self.cursor_col:]
        
        self.lines[self.cursor_row] = before + lines_to_insert[0]
        
        # Geriye kalan satırları ekle
        for i, line in enumerate(lines_to_insert[1:], 1):
            self.lines.insert(self.cursor_row + i, line)
        
        # Son satırın sonuna kalan kısmı ekle
        if len(lines_to_insert) > 1:
            self.cursor_row += len(lines_to_insert) - 1
            self.lines[self.cursor_row] += after
            self.cursor_col = len(lines_to_insert[-1])
        else:
            self.cursor_col += len(lines_to_insert[0])
        
        self.modified = True
        self.clear_selection()
    
    def delete_char(self):
        """İmlecin solundaki karakteri sil"""
        if self.cursor_col > 0:
            self.save_state()
            line = self.lines[self.cursor_row]
            self.lines[self.cursor_row] = line[:self.cursor_col-1] + line[self.cursor_col:]
            self.cursor_col -= 1
            self.modified = True
        elif self.cursor_row > 0:
            # Satır başındaysa, önceki satır ile birleştir
            self.save_state()
            prev_line = self.lines[self.cursor_row - 1]
            current_line = self.lines[self.cursor_row]
            self.cursor_col = len(prev_line)
            self.lines[self.cursor_row - 1] = prev_line + current_line
            self.lines.pop(self.cursor_row)
            self.cursor_row -= 1
            self.modified = True
        self.clear_selection()
    
    def delete_word(self):
        """Kelime bazlı sil (Ctrl+Backspace)"""
        if self.cursor_col == 0:
            if self.cursor_row > 0:
                self.delete_char()
            return
        
        self.save_state()
        line = self.lines[self.cursor_row]
        
        # Boşlukları atla
        pos = self.cursor_col
        while pos > 0 and line[pos-1].isspace():
            pos -= 1
        
        # Kelime başına git
        while pos > 0 and not line[pos-1].isspace():
            pos -= 1
        
        self.lines[self.cursor_row] = line[:pos] + line[self.cursor_col:]
        self.cursor_col = pos
        self.modified = True
        self.clear_selection()
    
    def delete_forward(self):
        """İmlecin sağındaki karakteri sil (Delete tuşu)"""
        line = self.lines[self.cursor_row]
        if self.cursor_col < len(line):
            self.save_state()
            self.lines[self.cursor_row] = line[:self.cursor_col] + line[self.cursor_col+1:]
            self.modified = True
        elif self.cursor_row < len(self.lines) - 1:
            # Satır sonundaysa, sonraki satır ile birleştir
            self.save_state()
            next_line = self.lines[self.cursor_row + 1]
            self.lines[self.cursor_row] = line + next_line
            self.lines.pop(self.cursor_row + 1)
            self.modified = True
        self.clear_selection()
    
    def new_line(self):
        """Yeni satır ekle (Enter)"""
        self.save_state()
        line = self.lines[self.cursor_row]
        before = line[:self.cursor_col]
        after = line[self.cursor_col:]
        self.lines[self.cursor_row] = before
        self.lines.insert(self.cursor_row + 1, after)
        self.cursor_row += 1
        self.cursor_col = 0
        self.modified = True
        self.clear_selection()
    
    def move_cursor(self, row_delta, col_delta):
        """İmleci hareket ettir"""
        new_row = max(0, min(len(self.lines) - 1, self.cursor_row + row_delta))
        
        if col_delta == -1 and self.cursor_col == 0 and new_row > 0:
            # Satır başından yukarı
            new_row = self.cursor_row - 1
            new_col = len(self.lines[new_row])
        elif col_delta == 1 and self.cursor_col >= len(self.lines[self.cursor_row]) and new_row < len(self.lines) - 1:
            # Satır sonundan aşağı
            new_col = 0
            new_row = self.cursor_row + 1
        else:
            new_col = max(0, min(len(self.lines[new_row]), self.cursor_col + col_delta))
        
        self.cursor_row = new_row
        self.cursor_col = new_col
        
        if not self.selecting:
            self.clear_selection()
    
    def move_word(self, direction):
        """Kelime bazlı hareket (Ctrl+Yön)"""
        line = self.lines[self.cursor_row]
        
        if direction > 0:  # Sağa
            # Boşlukları atla
            while self.cursor_col < len(line) and line[self.cursor_col].isspace():
                self.cursor_col += 1
            # Kelime sonuna git
            while self.cursor_col < len(line) and not line[self.cursor_col].isspace():
                self.cursor_col += 1
        else:  # Sola
            # Boşlukları atla
            while self.cursor_col > 0 and line[self.cursor_col-1].isspace():
                self.cursor_col -= 1
            # Kelime başına git
            while self.cursor_col > 0 and not line[self.cursor_col-1].isspace():
                self.cursor_col -= 1
        
        if not self.selecting:
            self.clear_selection()
    
    def start_selection(self):
        """Seçimi başlat"""
        if not self.selecting:
            self.selection_start = (self.cursor_row, self.cursor_col)
            self.selecting = True
    
    def end_selection(self):
        """Seçimi bitir"""
        self.selecting = False
        self.selection_end = (self.cursor_row, self.cursor_col)
    
    def clear_selection(self):
        """Seçimi temizle"""
        self.selection_start = None
        self.selection_end = None
        self.selecting = False
    
    def get_selection(self):
        """Seçili metni al"""
        if self.selection_start is None:
            return None
        
        start_row, start_col = self.selection_start
        end_row, end_col = self.cursor_row, self.cursor_col
        
        if self.selecting:
            end_row, end_col = self.cursor_row, self.cursor_col
        else:
            end_row, end_col = self.selection_end or (self.cursor_row, self.cursor_col)
        
        # Normalize
        if (start_row, start_col) > (end_row, end_col):
            start_row, end_row = end_row, start_row
            start_col, end_col = end_col, start_col
        
        if start_row == end_row:
            return self.lines[start_row][start_col:end_col]
        
        # Çok satırlı seçim
        result = [self.lines[start_row][start_col:]]
        for row in range(start_row + 1, end_row):
            result.append(self.lines[row])
        result.append(self.lines[end_row][:end_col])
        return '\n'.join(result)
    
    def cut(self):
        """Kes"""
        text = self.get_selection()
        if text:
            self.save_state()
            self.clipboard = text
            self.delete_selection()
            self.modified = True
            self.clear_selection()
    
    def copy(self):
        """Kopyala"""
        text = self.get_selection()
        if text:
            self.clipboard = text
    
    def paste(self):
        """Yapıştır"""
        if self.clipboard:
            self.save_state()
            self.delete_selection()
            self.insert_text(self.clipboard)
            self.modified = True
    
    def delete_selection(self):
        """Seçili metni sil"""
        if self.selection_start is None:
            return
        
        start_row, start_col = self.selection_start
        end_row, end_col = self.cursor_row, self.cursor_col
        
        if self.selecting:
            end_row, end_col = self.cursor_row, self.cursor_col
        else:
            end_row, end_col = self.selection_end or (self.cursor_row, self.cursor_col)
        
        # Normalize
        if (start_row, start_col) > (end_row, end_col):
            start_row, end_row = end_row, start_row
            start_col, end_col = end_col, start_col
        
        if start_row == end_row:
            line = self.lines[start_row]
            self.lines[start_row] = line[:start_col] + line[end_col:]
        else:
            # İlk satırın başlangıcı ile son satırın sonunu birleştir
            first_part = self.lines[start_row][:start_col]
            last_part = self.lines[end_row][end_col:]
            self.lines[start_row] = first_part + last_part
            # Ara satırları sil
            del self.lines[start_row + 1:end_row + 1]
        
        self.cursor_row = start_row
        self.cursor_col = start_col
        self.clear_selection()
    
    def search(self, pattern):
        """Metin ara"""
        self.last_search = pattern
        self.search_results = []
        
        for row, line in enumerate(self.lines):
            start = 0
            while True:
                idx = line.find(pattern, start)
                if idx == -1:
                    break
                self.search_results.append((row, idx, idx + len(pattern)))
                start = idx + 1
        
        self.current_search_idx = -1
        return len(self.search_results)
    
    def next_search_result(self):
        """Sonraki arama sonucuna git"""
        if not self.search_results:
            return False
        self.current_search_idx = (self.current_search_idx + 1) % len(self.search_results)
        row, start, end = self.search_results[self.current_search_idx]
        self.cursor_row = row
        self.cursor_col = start
        return True
    
    def prev_search_result(self):
        """Önceki arama sonucuna git"""
        if not self.search_results:
            return False
        self.current_search_idx = (self.current_search_idx - 1) % len(self.search_results)
        row, start, end = self.search_results[self.current_search_idx]
        self.cursor_row = row
        self.cursor_col = start
        return True
    
    def replace_all(self, old, new):
        """Tüm eşleşmeleri değiştir"""
        self.save_state()
        count = 0
        for i, line in enumerate(self.lines):
            new_line = line.replace(old, new)
            if new_line != line:
                self.lines[i] = new_line
                count += line.count(old)
        self.modified = True
        self.search_results = []
        return count
    
    def load_file(self, filepath):
        """Dosya yükle"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                self.lines = content.split('\n') if content else [""]
                if not self.lines:
                    self.lines = [""]
            self.filename = filepath
            self.modified = False
            self.cursor_row = 0
            self.cursor_col = 0
            self.clear_selection()
            self.undo_stack = []
            return True
        except Exception as e:
            return str(e)
    
    def save_file(self, filepath=None):
        """Dosya kaydet"""
        if filepath is None:
            filepath = self.filename
        if filepath is None:
            return "Dosya adı belirtilmedi"
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write('\n'.join(self.lines))
            self.filename = filepath
            self.modified = False
            return True
        except Exception as e:
            return str(e)
