import csv
from pathlib import Path

import pytest

from bahasagaul import normalize


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("gw mah gpp, yg penting lo bahagia", "Saya tidak apa-apa, yang penting kamu bahagia."),
        ("gue mah gapapa kok", "Saya tidak apa-apa kok."),
        ("gua mah ga papa", "Saya tidak apa-apa."),
        ("gw gatau alamatnya", "Saya tidak tahu alamatnya."),
        ("gw ga tau alamatnya", "Saya tidak tahu alamatnya."),
        ("lu gabisa ikut?", "Kamu tidak bisa ikut?"),
        ("lo nggak bisa ikut?", "Kamu tidak bisa ikut?"),
        ("gausah nunggu!", "Tidak perlu menunggu!"),
        ("gw gajadi keluar", "Saya tidak jadi keluar."),
        ("gw ganyangka menang", "Saya tidak menyangka menang."),
        ("itu gak ngaruh", "itu tidak berpengaruh."),
        ("dia mah udah sampai!", "dia mah sudah sampai!"),
        ("ajarin donk", "ajarin donk"),
        ("apa sih maksudnya?", "apa sih maksudnya?"),
        ("besok aja deh", "besok saja deh."),
        ("kok tutup?", "kok tutup?"),
        ("ikut lah", "ikut lah"),
        ("gw kagak ngerti", "Saya tidak mengerti."),
        ("emg lagi hujan?", "Memang lagi hujan?"),
        ("satu doang", "satu saja."),
        ("gmn caranya?", "Bagaimana caranya?"),
        ("knp pergi?", "Kenapa pergi?"),
        ("lu dmn?", "Kamu di mana?"),
        ("nyokap lagi masak", "Ibu lagi masak."),
        ("bokap udah pulang", "Ayah sudah pulang."),
        ("tanya ortu dulu", "tanya orang tua dulu."),
        ("hasilnya mantul", "hasilnya mantul"),
        ("woles dulu", "Santai dulu."),
        ("santuy aja!", "Santai saja!"),
        ("jam 8 sabi", "jam 8 bisa."),
        ("kuy makan", "Ayo makan."),
        ("gas besok jalan", "gas besok jalan"),
        ("tabung gas penuh", "tabung gas penuh"),
        ("tim kudu gercep", "tim harus gerak cepat."),
        ("koneksi lemot", "koneksi lambat."),
        ("videonya ngelag", "videonya tersendat."),
        ("makasih ngab", "Terima kasih ngab."),
        ("masih ada, gan?", "masih ada, gan?"),
        ("serius bro?", "serius bro?"),
        ("lucu bgt cuy", "lucu sekali cuy."),
        ("jir kok bisa", "jir kok bisa"),
        ("anjing itu tidur", "anjing itu tidur"),
        ("gw ngakak!", "Saya tertawa terbahak-bahak!"),
        ("gw cuma becanda", "Saya cuma bercanda."),
        ("punya uang receh", "punya uang receh"),
        ("kerupuknya garing", "kerupuknya garing"),
        ("tiap jawabannya gaje", "tiap jawabannya tidak jelas."),
        ("lu ngadi-ngadi!", "Kamu mengada-ada!"),
        ("dia mulai ngablu", "dia mulai melantur."),
        ("gabut banget", "gabut banget"),
        ("gw mager hari ini", "Saya malas bergerak hari ini."),
        ("gw mau rebahan", "Saya mau berbaring."),
        ("gw salfok sama latarnya", "Saya salah fokus sama latarnya."),
        ("gw ovt soal jawaban itu", "Saya terlalu banyak berpikir soal jawaban itu."),
        ("gw jadi baper", "Saya jadi terbawa perasaan."),
        ("gw jadi ilfeel", "Saya jadi kehilangan ketertarikan."),
        ("gw langsung salting", "Saya langsung salah tingkah."),
        ("kuahnya salty", "kuahnya salty"),
        ("dia salty karena kalah", "dia salty karena kalah"),
        ("suasananya awkward", "suasananya canggung."),
        ("itu cuma rage bait", "itu cuma konten pemancing amarah."),
        ("judulnya clickbait", "judulnya umpan klik."),
        ("ini second acc gw", "ini akun kedua saya."),
        ("dia pakai priv account", "dia pakai akun privat."),
        ("tl lagi rame", "tl lagi ramai."),
        ("fandom ini aktif", "Komunitas penggemar ini aktif."),
        ("dia ult bias gw", "dia idola favorit utama saya."),
        ("baca fanfic itu", "baca fiksi penggemar itu."),
        ("itu red flag", "itu tanda bahaya."),
        ("ini green flag", "ini tanda positif."),
        ("gw butuh me time", "Saya butuh waktu untuk diri sendiri."),
        ("gw auto ngakak", "Saya langsung tertawa terbahak-bahak."),
        ("orang yg tadi datang", "orang yang tadi datang."),
        ("datang dgn teman", "datang dengan teman."),
        ("ini utk lu", "ini untuk kamu."),
        ("telat krn hujan", "telat karena hujan."),
        ("bkn itu maksudnya!", "Bukan itu maksudnya!"),
        ("gw blm makan", "Saya belum makan."),
        ("jgn lupa", "Jangan lupa."),
        ("datang skrg", "datang sekarang."),
        ("ntr gw cek", "Nanti saya cek."),
        ("tdi siapa?", "Tadi siapa?"),
        ("ketemu bsk", "ketemu besok."),
        ("kmrn hujan", "Kemarin hujan."),
        ("msh di rumah", "Masih di rumah."),
        ("jalan drpd nunggu", "jalan daripada menunggu."),
        ("bentuknya spt bintang", "bentuknya seperti bintang."),
        ("tim dpt hadiah", "tim dapat hadiah."),
        ("pergi sama tmn", "pergi sama teman."),
        ("dua org datang", "dua orang datang."),
        ("pulang ke rmh", "pulang ke rumah."),
        ("klo hujan kabarin", "Kalau hujan kabarin."),
        ("smga berhasil!", "Semoga berhasil!"),
        ("thx udah bantu", "Terima kasih sudah bantu."),
        ("tysm udah nganter", "Terima kasih banyak sudah nganter."),
        ("btw besok libur", "Ngomong-ngomong besok libur."),
        ("fyi tokonya tutup", "Sebagai informasi tokonya tutup."),
        ("imo ini bisa dibenerin", "Menurut saya ini bisa dibenerin."),
        ("iirc judulnya beda", "Seingat saya judulnya beda."),
        ("idk jawabannya", "Saya tidak tahu jawabannya."),
        ("ngl gw suka", "Jujur saja saya suka."),
        ("gw otw", "Saya sedang dalam perjalanan."),
        ("ketemu irl", "ketemu di dunia nyata."),
        ("tl;dr: acaranya ditunda", "Ringkasan: acaranya ditunda."),
        ("kirim lewat dm", "kirim lewat pesan pribadi."),
        ("makasih udah folbek", "Terima kasih sudah mengikuti balik."),
        ("dia masih hts", "dia masih menjalani hubungan tanpa status."),
        ("wtb tiket besok", "Ingin membeli tiket besok."),
        ("cek ongkir dulu", "cek biaya pengiriman dulu."),
        ("tiketnya sold out!", "tiketnya habis terjual!"),
    ],
)
def test_rewrite(text, expected):
    assert normalize(text).text == expected


def test_findings_keep_original_offsets():
    source = "👀 gw\tmah gpp kalau salty dan jir"
    result = normalize(source)
    assert [finding.status for finding in result.findings] == [
        "diubah",
        "diubah",
        "ambigu",
        "dijelaskan",
    ]
    assert result.findings[0].replacement == "saya"
    assert len(result.findings[2].senses) == 2
    assert result.findings[2].replacement is None
    assert result.unmatched == ("kalau", "dan")
    assert all(source[f.start : f.end] == f.original for f in result.findings)


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("@gw #gpp https://x.com/gw?q=yg", "@gw #gpp https://x.com/gw?q=yg"),
        ("gw@example.com www.example.org/gw", "gw@example.com www.example.org/gw"),
        ("gw @lo", "Saya @lo"),
        ("gw #gpp\u0301", "Saya #gpp\u0301"),
        ("Google Python Jakarta", "Google Python Jakarta"),
        ("gw👩‍💻gpp✨", "Saya👩‍💻tidak apa-apa✨"),
        ("gw\nmah gpp", "Saya\nmah tidak apa-apa"),
        ("gw, mah", "Saya, mah."),
        ("gpp\r\nlo", "Tidak apa-apa\r\nkamu"),
        ("loooo gakkk?", "Kamu tidak?"),
        ("GW GPPP!", "SAYA TIDAK APA-APA!"),
        ("buku gaaaul", "buku gaaaul"),
        ("gw\u0301 gpp", "gw\u0301 tidak apa-apa."),
        ("gpp   ", "Tidak apa-apa   "),
        ("   ", "   "),
        ("", ""),
    ],
)
def test_boundaries(text, expected):
    assert normalize(text).text == expected


def test_formal_register():
    assert normalize("lu dmn klo hujan?", register="formal").text == "Anda di mana jika hujan?"
    with pytest.raises(ValueError, match="register"):
        normalize("lu", register="formal-ish")


def test_aggressive_never_replaces_ambiguous_words():
    text = "thread ini salty"
    assert normalize(text).text == text
    assert normalize(text, aggressive=True).text == "Utas ini salty."


def test_lexicon_records_have_gloss_and_original_examples():
    data = Path(__file__).parents[1] / "src" / "bahasagaul" / "data"
    with (data / "slang.tsv").open(encoding="utf-8", newline="") as slang:
        with (data / "singkatan.tsv").open(encoding="utf-8", newline="") as abbreviations:
            rows = [
                row
                for stream in (slang, abbreviations)
                for row in csv.DictReader(stream, delimiter="\t")
            ]
    assert len({(row["istilah"], row["gloss"]) for row in rows}) >= 250
    for row in rows:
        assert None not in row and None not in row.values()
        assert row["gloss"] and row["contoh"] and row["sumber"] == "redaksi"
        assert row["status"] in {"aman", "catat", "kontekstual"}
        result = normalize(row["istilah"])
        assert any(sense.gloss == row["gloss"] for f in result.findings for sense in f.senses)
