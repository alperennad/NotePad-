# Mini Notepad++ - Kullanım Kılavuzu

Konsol tabanlı basit metin editörü uygulaması.

## 🚀 Başlatma

```bash
python main.py
```

veya çalıştırılabilir yapmak için:

```bash
chmod +x main.py
./main.py
```

## ⌨️ Klavye Kısayolları

### Temel İşlemler

| Kısayol | İşlem |
|---------|-------|
| `ESC` | Programdan çıkış |
| `Ctrl + O` | Dosya aç |
| `Ctrl + S` | Dosya kaydet |
| `Ctrl + Shift + S` | Farklı kaydet |
| `Ctrl + Z` | Geri al (Undo) |

### Metin Düzenleme

| Kısayol | İşlem |
|---------|-------|
| `←↑↓→` | İmleci hareket ettir |
| `Ctrl + ←` | Bir kelime sola |
| `Ctrl + →` | Bir kelime sağa |
| `Home` | Satır başına git |
| `End` | Satır sonuna git |
| `PgUp` | Yukarı kaydır |
| `PgDown` | Aşağı kaydır |
| `Enter` | Yeni satır ekle |
| `Backspace` | Sol karakteri sil |
| `Delete` | Sağ karakteri sil |
| `Ctrl + Backspace` | Kelime sil (soldan) |
| `Ctrl + W` | Kelime sil (alternatif) |

### Arama ve Değiştirme

| Kısayol | İşlem |
|---------|-------|
| `Ctrl + F` | Metin ara |
| `Ctrl + G` | Sonraki eşleşmeyi bul |
| `Ctrl + H` | Bul ve değiştir |

**Arama Modu:**
- Aranacak metni yazın
- `Enter` ile aramayı başlatın
- `ESC` ile iptal edin
- Eşleşmeler mavi arka plan ile gösterilir

**Değiştirme Modu:**
- Önce değiştirilecek metni yazıp `Enter` basın
- Sonra yeni metni yazıp `Enter` basın
- Tüm eşleşmeler otomatik değiştirilir
- `ESC` ile iptal edebilirsiniz

### Seçim ve Pano

| Kısayol | İşlem |
|---------|-------|
| `Ctrl + Shift + ←` | Sola kelime seç |
| `Ctrl + Shift + →` | Sağa kelime seç |
| `Ctrl + C` | Seçili metni kopyala |
| `Ctrl + X` | Seçili metni kes |
| `Ctrl + V` | Panodan yapıştır |

Seçili metin sarı arka plan rengi ile vurgulanır.

## 📁 Dosya Yöneticisi

`Ctrl + O` (Aç) veya `Ctrl + Shift + S` (Farklı Kaydet) ile dosya yöneticisi açılır.

### Dosya Yöneticisi Kontrolleri

| Tuş | İşlem |
|-----|-------|
| `↑ / ↓` | Dosya/klasör seç |
| `Enter` | Klasöre gir / Dosya seç |
| `ESC` | İptal ve kapat |
| `[..]` | Üst dizine çık |

**Kaydetme:**
- Dosya yöneticisinde dosya adını yazın
- `Enter` ile kaydedin

## 🎨 Ekran Düzeni

```
┌─────────────────────────────────────────────────────┐
│ Dosya İşlemleri: Aç(Ctrl+O) Kaydet(Ctrl+S) ...      │  ← Toolbox
├─────────────────────────────────────────────────────┤
│   1 │ İlk satır metin...                           │
│   2 │ İkinci satır...                              │  ← Editör
│   3 │ Üçüncü satır...                              │
│   4 │ █                                            │  ← İmleç
├─────────────────────────────────────────────────────┤
│ dosya.txt | Satır 4, Sütun 1 | Arama: 0 sonuç       │  ← Durum çubuğu
└─────────────────────────────────────────────────────┘
```

### Renkler

- **Beyaz**: Normal metin
- **Sarı arka plan**: Seçili metin
- **Mavi arka plan**: Arama eşleşmeleri
- **Yeşil**: Satır numaraları
- **Beyaz yanıp sönen**: İmleç

## ⚠️ Çıkış ve Kaydetme

Değiştirilmiş bir dosyadan çıkmak istediğinizde:

```
Kaydetmek istiyor musunuz? (e/h)
```

- `e` veya `E`: Dosyayı kaydet ve çık
- `h` veya `H`: Kaydetmeden çık

Kaydetme konumu seçilmemişse dosya yöneticisi açılır.

## 🔧 Gereksinimler

- Python 3.6+
- `curses` modülü (Linux/Mac: varsayılan, Windows: `windows-curses`)

**Windows için curses kurulumu:**
```bash
pip install windows-curses
```

## 📝 Özellik Listesi

✅ Konsol tabanlı çalışma
✅ Fare kullanmadan tam klavye kontrolü
✅ Dosya açma/kaydetme
✅ Metin arama ve değiştirme
✅ Seçim, kopyalama, kesme, yapıştırma
✅ Geri al (Undo) özelliği
✅ Satır numaralandırma
✅ Kelime bazlı hareket ve silme
✅ Türkçe karakter desteği

## 🐞 Bilinen Sorunlar

1. Çok büyük dosyalar (>1MB) yavaş çalışabilir
2. Bazı terminal emülatörlerinde renkler farklı görünebilir
3. Windows PowerShell'de bazı Ctrl kombinasyonları çalışmayabilir (CMD kullanın)

## 💡 İpuçları

- **Hızlı kaydetme**: Dosya daha önce kaydedildiyse `Ctrl + S` doğrudan kaydeder
- **Arama gezintisi**: `Ctrl + F` ile aradıktan sonra `Ctrl + G` ile sonraki eşleşmeye geçin
- **Çoklu satır seçimi**: Şu anda sadece tek satır seçimi destekleniyor
- **Yedekleme**: Önemli dosyaları düzenlemeden önce yedekleyin

---

**Hazırlayan:** Programlama Laboratuvarı-II Projesi
