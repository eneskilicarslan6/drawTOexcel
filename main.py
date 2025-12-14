import pandas as pd
import random
import os

class RaffleApp:
    def __init__(self):

        # Veri
        self.available_names = []   # Excel'den alınan, seçilmemiş isimler
        self.selected_names = []    # Kazananlar (program süresince tekrar seçilmez)
    
    def select_main(self):
        txt = self.kac_entry.get().strip()
        try:
            n = int(txt)
            if n <= 0:
                raise ValueError
        except:
            messagebox.showwarning("Hata", "Lütfen geçerli bir pozitif sayı gir.")
            return

        pool = [x for x in self.available_names if x not in self.selected_names]
        if not pool:
            messagebox.showinfo("Bitti", "Seçilebilecek isim kalmadı.")
            return

        n = min(n, len(pool))
        chosen = random.sample(pool, n)
        self._run_progress(0.6)

        for name in chosen:
            self.selected_names.append(name)
            idx_start = self._insert_right_center(name + "\n")
            self._highlight_range(idx_start, f"{idx_start} + {len(name)}c")

    # ------------------ ALTINA EKLE ------------------
    def add_under(self):
        txt = self.ek_entry.get().strip()
        try:
            n = int(txt)
            if n <= 0:
                raise ValueError
        except:
            messagebox.showwarning("Hata", "Lütfen geçerli bir pozitif sayı gir (Altına ekle).")
            return

        pool = [x for x in self.available_names if x not in self.selected_names]
        if not pool:
            messagebox.showinfo("Bitti", "Eklenebilecek isim kalmadı.")
            return

        n = min(n, len(pool))
        chosen = random.sample(pool, n)

        self._run_progress(0.45)

        for name in chosen:
            self.selected_names.append(name)
            idx_start = self._insert_right_center(name + "\n")
            self._highlight_range(idx_start, f"{idx_start} + {len(name)}c")

    # ------------------ YARDIMCI: Sağ panele ortalı ekleme ------------------
    def _insert_right_center(self, text_line):
        end_index = self.right_text.index(END)
        insert_index = self.right_text.index(END)
        self.right_text.insert(END, text_line)
        line_no = int(float(insert_index))
        start = f"{line_no}.0"
        last_line = int(self.right_text.index(END).split('.')[0]) - 1
        start = f"{last_line}.0"
        end = f"{last_line}.end"
        self.right_text.tag_add("center", start, end)
        return start

    # ------------------ HIGHLIGHT (kısa animasyon) ------------------
    def _highlight_range(self, start, end):
        try:
            self.right_text.tag_add("highlight", start, end)
            self.after(400, lambda: self.right_text.tag_remove("highlight", start, end))
        except Exception:
            pass

    # ------------------ PROGRESS ANIM ------------------
    def _run_progress(self, duration_seconds=0.5):
        steps = 20
        delay = int(duration_seconds * 1000 / steps)

        def runner(i=0):
            if i > steps:
                self.anim_bar.set(0)
                return
            self.anim_bar.set(i / steps)
            self.after(delay, lambda: runner(i + 1))

        runner(0)

    # ------------------ TEMİZLE ------------------
    def clear_winners(self):
        if messagebox.askyesno("Onay", "Kazananları silmek ve isimleri tekrar seçilebilir hale getirmek istiyor musun?"):
            self.right_text.delete("1.0", END)
            self.selected_names = []
            messagebox.showinfo("Tamam", "Kazananlar temizlendi.")

    # ------------------ KAYDET ------------------
    def save_winners(self):
        content = self.right_text.get("1.0", END).strip()
        if not content:
            messagebox.showwarning("Uyarı", "Kaydedilecek kazanan yok.")
            return
        rows = [r for r in content.splitlines() if r.strip()]
        df = pd.DataFrame({"Kazananlar": rows})
        path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel", "*.xlsx")])
        if not path:
            return
        try:
            df.to_excel(path, index=False, engine="openpyxl")
            messagebox.showinfo("Tamam", f"Kazananlar kaydedildi:\n{os.path.basename(path)}")
        except Exception as e:
            messagebox.showerror("Hata", f"Kayıt sırasında hata oluştu:\n{e}")

if __name__ == "__main__":
    app = RaffleApp()
    app.mainloop()
