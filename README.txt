# MustiLauncher 1.0 — Başlangıç Kaynak Kodu

Windows 10/11 için Python + Tkinter prototipi.

## Özellikler
- İlk açılışta boş mağaza
- Yerel yönetici hesabı oluşturma ve giriş
- Oyun ekleme / mağazadan kaldırma
- Oyun adı, sürüm, açıklama, HTTPS indirme bağlantısı, kapak URL'si ve çalıştırılabilir dosya yolu alanları
- Seçilen oyunun dosyasını indirme
- Yerel katalog dosyası

## Çalıştırma
Python 3.10 veya üzeri kurulu Windows bilgisayarda:
```bash
python main.py
```

## EXE oluşturma
```bash
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --name MustiLauncher main.py
```
EXE `dist/MustiLauncher.exe` içinde oluşur.

## Önemli sınırlar
Bu ilk sürüm prototiptir:
- Yönetici hesabı yalnızca bu Windows kullanıcı hesabında yereldir; internet üzerinden merkezi yönetici sistemi değildir.
- Katalog yalnızca bu bilgisayarda saklanır. Tüm kullanıcılara aynı oyun kataloğunu sunmak için daha sonra güvenli bir sunucu/API gerekir.
- İndirme bağlantısı doğrudan indirilebilir bir dosyaya işaret etmelidir; GitHub kaynak kodu sayfası tek başına oyun paketi değildir.
- İndirilen arşivleri otomatik çalıştırmaz veya kurmaz. Kullanıcı indirdiği dosyanın güvenilirliğini ve içeriğini kontrol etmelidir.
- Kapak URL'si bu sürümde veri olarak saklanır; arayüzde görsel gösterimi sonraki sürüme bırakılmıştır.
- Yönetici şifresi yerel SHA-256 özeti olarak saklanır. Bu, merkezi/kurumsal güvenlik için yeterli değildir.

GTA San Andreas gibi ticari oyunların dosyaları launcher ile dağıtılmaz; kullanıcı kendi yasal kurulumunu seçmelidir.
