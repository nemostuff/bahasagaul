# bahasagaul

`gaul` membantu memahami bahasa gaul di X. Tempel teksnya untuk mendapat
versi bahasa Indonesia yang lebih jelas, atau pakai `--explain` untuk
melihat arti istilah yang ditemukan. Tool ini berjalan offline tanpa
dependensi runtime, API X, atau model bahasa.

## Jalankan dari repo

Butuh Python 3.11+ dan [uv](https://docs.astral.sh/uv/).

```sh
uv run gaul 'gw mah gpp, yg penting lo bahagia'
```

```text
Saya tidak apa-apa, yang penting kamu bahagia.
```

```sh
uv run gaul --explain 'reviewnya salty'
uv run gaul --json --file tweet.txt
printf 'lu dmn?\n' | uv run gaul --register formal -
```

Pasang command `gaul` dari salinan repo dengan `uv tool install .`.
`python -m bahasagaul` juga tersedia setelah paket terpasang.

## Pakai dari Python

```python
from bahasagaul import normalize

result = normalize("gw baru baca thread itu", aggressive=True)
print(result.text)  # Saya baru baca utas itu.
for finding in result.findings:
    print(finding.original, finding.status, [sense.gloss for sense in finding.senses])
```

`findings` dan output `--json` memuat istilah yang diubah, istilah yang ambigu
beserta pilihan artinya, dan istilah yang hanya dijelaskan. `start` dan `end`
adalah indeks karakter pada **teks asli**, seperti untuk `text[start:end]`.
`unmatched` berisi kata unik yang tidak cocok dengan kamus, termasuk kata
Indonesia biasa. Daftar ini tidak menunjukkan bahwa kata-katanya salah.

## Cara kerja dan batasan

- Pencocokan mengutamakan frasa yang paling panjang. Singkatan, variasi
  ejaan, dan sebagian bentuk dengan huruf dipanjangkan juga dikenali.
- Mode standar hanya menggunakan padanan yang ditandai `aman` di kamus.
  `--aggressive` juga memakai padanan yang bergantung pada konteks dan
  bisa keliru. Istilah ambigu seperti `salty` tetap dipertahankan di kedua
  mode. `--register formal` memakai padanan formal jika tersedia.
- URL dengan `http://`, `https://`, atau `www.`, alamat surel, mention,
  hashtag, dan nama dalam `dilindungi.txt` tidak diganti. Karakter emoji
  tetap dipertahankan. Tool ini belum bisa mengenali semua nama, sarkasme,
  atau konteks percakapan di luar potongan teks yang dimasukkan.
- Jika istilah di awal input berubah, padanannya diawali huruf kapital.
  Untuk satu baris yang berubah dan berakhir dengan kata, tool menambahkan
  titik. Mode teks pada CLI mengakhiri hasil dengan baris baru jika perlu;
  API Python dan `--json` mengembalikan teks hasil tanpa tambahan itu.

Kamus di `src/bahasagaul/data/` ditulis untuk proyek ini. Satu baris TSV
menyimpan satu makna, dengan variasi ejaan dipisahkan `|`. Kolom `gloss`
menjelaskan arti, `netral` dan `formal` berisi padanan jika tersedia,
dan `contoh` berisi contoh buatan. `sumber=redaksi` menandai entri yang
disusun di repo ini. Korpus tweet beranotasi belum digunakan untuk mengukur
akurasi.

```sh
uv run pytest
uv run ruff check .
uv build
```
