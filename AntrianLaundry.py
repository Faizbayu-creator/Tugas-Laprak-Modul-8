import re
import tkinter as tk
from collections import deque
from tkinter import messagebox, ttk

WATERMARK = "Kelompok20 Shift3"
LAYANAN = {
    "Reguler (3 hari)": 6000,
    "Express (1 hari)": 10000,
    "Kilat (6 jam)": 15000,
}
BIAYA_SETRIKA = 2000
MIN_BERAT_DISKON = 5
DISKON = 0.1
MAKS_BERAT = 50


def angka_dari(kata):
    """Ubah kata jadi angka: '2,5' -> 2.5, '30.000' -> 30000."""
    teks = kata.strip()
    if not teks:
        return None
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", teks):
        teks = teks.replace(".", "")
    teks = teks.replace(",", ".")
    try:
        return float(teks)
    except ValueError:
        return None


def format_rupiah(angka):
    return "Rp" + f"{angka:,.0f}".replace(",", ".")


class Pesanan:
    def __init__(self, nomor, nama, berat, layanan,
                 setrika):
        self.nomor = nomor
        self.nama = nama
        self.berat = berat
        self.layanan = layanan
        self.setrika = setrika
        self.total = self.hitung_total()

    def hitung_total(self):
        per_kg = LAYANAN[self.layanan]
        if self.setrika:
            per_kg += BIAYA_SETRIKA
        total = per_kg * self.berat
        if self.berat >= MIN_BERAT_DISKON:
            total -= total * DISKON
        return total

    def ringkas(self):
        setrika = " + setrika" if self.setrika else ""
        return (f"#{self.nomor:02d} {self.nama} | "
                f"{self.berat:g} kg | {self.layanan}"
                f"{setrika} | {format_rupiah(self.total)}")

    def teks_cari(self):
        """Semua data pesanan jadi satu teks untuk dicari."""
        setrika = "setrika" if self.setrika else "tanpa"
        return " ".join([
            f"{self.nomor:02d}", str(self.nomor),
            self.nama.lower(),
            self.layanan.lower(),
            setrika, "kg",
            format_rupiah(self.total).lower(),
            f"{self.total:.0f}",
        ])

    def cocok(self, kata_cari):
        """True kalau semua kata cocok dengan data pesanan."""
        tanya = " ".join(kata_cari.lower().split())
        if not tanya:
            return True
        if tanya in ("tanpa setrika", "tidak setrika", "bukan setrika"):
            return not self.setrika
        if tanya in ("setrika", "dengan setrika", "pakai setrika"):
            return self.setrika
        for kata in tanya.split():
            if not self.kata_cocok(kata):
                return False
        return True

    def kata_cocok(self, kata):
        if kata == "setrika":
            return self.setrika
        if kata in ("tanpa", "tidak", "bukan", "non"):
            return not self.setrika
        angka = angka_dari(kata)
        if angka is not None:
            if abs(angka - self.berat) < 0.000001:
                return True
            if abs(angka - self.total) < 0.000001:
                return True
            if angka == float(self.nomor):
                return True
            return kata in f"{self.nama.lower()} {self.layanan.lower()}"
        return kata in self.teks_cari()


class AntrianLaundry:
    def __init__(self):
        self.antrian = deque()   # queue (FIFO)
        self.riwayat = []        # stack (LIFO)
        self.nomor_terakhir = 0
        self.pendapatan = 0

    def tambah(self, nama, berat, layanan, setrika):
        self.nomor_terakhir += 1
        pesanan = Pesanan(self.nomor_terakhir, nama,
                          berat, layanan, setrika)
        self.antrian.append(pesanan)       # enqueue
        return pesanan

    def proses(self):
        if len(self.antrian) == 0:
            return None
        pesanan = self.antrian.popleft()   # dequeue
        self.riwayat.append(pesanan)       # push
        self.pendapatan += pesanan.total
        return pesanan

    def batalkan_proses(self):
        if len(self.riwayat) == 0:
            return None
        pesanan = self.riwayat.pop()       # pop
        self.antrian.appendleft(pesanan)
        self.pendapatan -= pesanan.total
        return pesanan


class AplikasiLaundry:
    def __init__(self, root):
        self.sistem = AntrianLaundry()
        root.title(f"Antrian Laundry - {WATERMARK}")
        root.geometry("430x790")
        root.resizable(False, False)

        tk.Label(root, text="Antrian Laundry Kiloan",
                 font=("Arial", 14, "bold")).pack(pady=10)

        self.entry_nama = self.buat_input(
            root, "Nama Pelanggan:")
        self.entry_berat = self.buat_input(
            root, "Berat Cucian (kg):")

        tk.Label(root, text="Jenis Layanan:").pack(
            pady=(10, 0))
        self.combo_layanan = ttk.Combobox(
            root, values=list(LAYANAN),
            state="readonly")
        self.combo_layanan.current(0)
        self.combo_layanan.pack(pady=3)

        self.var_setrika = tk.IntVar()
        tk.Checkbutton(
            root,
            text=f"Tambah setrika "
                 f"(+{format_rupiah(BIAYA_SETRIKA)}/kg)",
            variable=self.var_setrika).pack(pady=5)

        frame = tk.Frame(root)
        frame.pack(pady=5)
        tk.Button(frame, text="Tambah", width=10,
                  bg="lightblue",
                  command=self.tambah).pack(
                      side="left", padx=3)
        tk.Button(frame, text="Proses", width=10,
                  bg="lightgreen",
                  command=self.proses).pack(
                      side="left", padx=3)
        tk.Button(frame, text="Batal Proses", width=12,
                  bg="khaki",
                  command=self.batalkan).pack(
                      side="left", padx=3)

        tk.Label(root, text="Antrian (FIFO):").pack(
            pady=(10, 0))
        self.list_antrian = tk.Listbox(
            root, width=58, height=6)
        self.list_antrian.pack()

        tk.Label(root, text="Riwayat Selesai (LIFO):").pack(
            pady=(10, 0))
        frame_cari = tk.Frame(root)
        frame_cari.pack(pady=3)
        tk.Label(frame_cari, text="Cari:").pack(side="left")
        self.var_cari = tk.StringVar()
        entry_cari = tk.Entry(frame_cari, width=18,
                              textvariable=self.var_cari)
        entry_cari.bind("<KeyRelease>",
                        lambda e: self.perbarui_tampilan())
        entry_cari.pack(side="left", padx=3)
        tk.Label(frame_cari, text="Kategori:").pack(
            side="left")
        self.combo_filter = ttk.Combobox(
            frame_cari, values=["Semua", "Dengan setrika",
                    "Tanpa setrika"],
            state="readonly", width=16)
        self.combo_filter.current(0)
        self.combo_filter.bind(
            "<<ComboboxSelected>>",
            lambda e: self.perbarui_tampilan())
        self.combo_filter.pack(side="left", padx=3)
        tk.Label(root, text="Cari: nama, no, berat kg, layanan, "
                            "setrika, harga",
                 font=("Arial", 8), fg="gray").pack()
        self.list_riwayat = tk.Listbox(
            root, width=58, height=5)
        self.list_riwayat.pack()

        self.label_total = tk.Label(
            root, font=("Arial", 10, "bold"))
        self.label_total.pack(pady=8)

        tk.Label(root, text=WATERMARK,
                 fg="gray").pack(side="bottom", pady=4)
        self.perbarui_tampilan()

    def buat_input(self, root, teks):
        tk.Label(root, text=teks).pack()
        entry = tk.Entry(root, width=25)
        entry.pack(pady=2)
        return entry

    def ambil_berat(self):
        try:
            berat = float(
                self.entry_berat.get().strip().replace(
                    ",", "."))
        except ValueError:
            raise ValueError("Berat harus berupa angka!")
        if berat <= 0 or berat > MAKS_BERAT:
            raise ValueError(
                f"Berat harus >0 dan maks {MAKS_BERAT} kg!")
        return berat

    def tambah(self):
        nama = self.entry_nama.get().strip()
        if nama == "":
            messagebox.showerror(
                "Error", "Nama pelanggan wajib diisi!")
            return
        try:
            berat = self.ambil_berat()
        except ValueError as e:
            messagebox.showerror("Error", str(e))
            return

        pesanan = self.sistem.tambah(
            nama, berat, self.combo_layanan.get(),
            self.var_setrika.get() == 1)
        self.entry_nama.delete(0, tk.END)
        self.entry_berat.delete(0, tk.END)
        self.var_setrika.set(0)
        self.perbarui_tampilan()
        messagebox.showinfo(
            "Berhasil",
            f"Pesanan #{pesanan.nomor:02d} masuk antrian.\n"
            f"Total: {format_rupiah(pesanan.total)}")

    def proses(self):
        pesanan = self.sistem.proses()
        if pesanan is None:
            messagebox.showwarning(
                "Peringatan", "Antrian masih kosong!")
            return
        self.perbarui_tampilan()
        messagebox.showinfo(
            "Selesai", f"Pesanan {pesanan.ringkas()}\n"
            f"telah selesai diproses.")

    def batalkan(self):
        pesanan = self.sistem.batalkan_proses()
        if pesanan is None:
            messagebox.showwarning(
                "Peringatan", "Belum ada riwayat proses!")
            return
        self.perbarui_tampilan()
        messagebox.showinfo(
            "Dibatalkan",
            f"Pesanan #{pesanan.nomor:02d} dikembalikan "
            f"ke depan antrian.")

    def perbarui_tampilan(self):
        self.list_antrian.delete(0, tk.END)
        for urutan, p in enumerate(
                self.sistem.antrian, start=1):
            self.list_antrian.insert(
                tk.END, f"{urutan}. {p.ringkas()}")

        self.list_riwayat.delete(0, tk.END)
        kata = self.var_cari.get().strip().lower()
        kategori = self.combo_filter.get()
        for p in reversed(self.sistem.riwayat):
            if kategori == "Dengan setrika" and not p.setrika:
                continue
            if kategori == "Tanpa setrika" and p.setrika:
                continue
            if not p.cocok(kata):
                continue
            self.list_riwayat.insert(tk.END, p.ringkas())
        if self.list_riwayat.size() == 0 and \
                self.sistem.riwayat:
            self.list_riwayat.insert(
                tk.END, "(Tidak ada hasil yang cocok)")

        self.label_total.config(
            text=f"Pendapatan: "
                 f"{format_rupiah(self.sistem.pendapatan)}"
                 f"  |  Menunggu: "
                 f"{len(self.sistem.antrian)}")


if __name__ == "__main__":
    root = tk.Tk()
    app = AplikasiLaundry(root)
    root.mainloop()