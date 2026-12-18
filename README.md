# Project Advisor (Flask + Gemini) — Document-to-Project Analysis & UML Generator

Project Advisor is a Flask-based web application that analyzes software-related documents (PDF/DOCX/TXT) and automatically generates:
- A clear **Project Overview**
- **Business / Functional / Non-Functional / Technical Requirements**
- Implementation-focused **Analysis** (feasibility, complexity, impact, approach)
- **UML diagrams** (Class, Use Case, Activity, Sequence) rendered visually
- A downloadable **Project Analysis Report (PDF)**

It’s designed to help students, junior developers, and teams quickly transform written requirements into structured engineering outputs.

---

##  Features

###  Document Analysis
- Upload documents (e.g., project descriptions, requirements, specs)
- Extracts text from:
  - `.pdf`
  - `.docx`
  - `.txt`

###  Requirements Extraction
Generates organized requirements like:
- Business Requirements
- Functional Requirements
- Non-Functional Requirements
- Technical Requirements

###  Engineering Analysis
Creates practical, implementation-oriented analysis sections such as:
- Functional Analysis (feasibility, complexity, impact, approach)
- Technical Analysis
- Impact Analysis (cross-requirement/system-wide implications)

###  UML Diagrams (Auto-Generated)
Generates UML diagrams (rendered visually in the UI):
- Class Diagram
- Use Case Diagram
- Activity Diagram
- Sequence Diagram

> Diagrams are provided in Mermaid format and rendered on the frontend.

###  Workspaces & Saved Analyses
- “New Project” workflow
- Saved analyses list on the left panel
- Re-open previous analyses by timestamp/file

###  PDF Report Export
- Produces a readable PDF report containing:
  - Overview
  - Requirements
  - Analysis
  - Diagrams section
- PDF can be viewed in-app and downloaded.

---

##  Tech Stack

- **Backend:** Python, Flask
- **AI:** Google Gemini (Generative AI)
- **Frontend:** HTML/CSS (Flask templates)
- **Diagram rendering:** Mermaid (frontend rendering)
- **PDF export:** ReportLab
- **Storage:** Local workspace storage (folders + optional lightweight DB)


---

## Docker, Docker Compose ve CI — Türkçe kurulum

### 1. Mevcut yapıya eklenenler

- `Dockerfile`: Python 3.11 üzerinde bağımlılıkları kurar; uygulamayı root olmayan kullanıcı ve Gunicorn ile 5001 portunda başlatır. Debug sunucusu kullanılmaz.
- `compose.yaml`: uygulamayı yalnızca Mac'in `127.0.0.1` adresine açar; PDF'leri `advisor_pdfs` adlı kalıcı volume'de tutar.
- `.dockerignore`: `.env`, sanal ortam, Git geçmişi ve üretilen PDF'leri build bağlamından çıkarır. Dockerfile ayrıca yalnızca gereken uygulama dosyalarını kopyalar.
- `.env.example`: gerçek anahtar içermeyen örnek ayardır.
- `.github/workflows/ci.yml`: push, pull request ve elle başlatmada Python testlerini, Docker build'i, HTTP erişimini ve PDF klasörünün yazılabilirliğini/kalıcılığını AMD64 ve ARM64 Linux üzerinde kontrol eder. İmaj yayımlamaz, dağıtım yapmaz.
- `tests/test_app.py`: Gemini yerine taklit yanıt kullanır; dış API çağrıları engellenir. TXT yükleme, PDF üretme/listeleme/indirme ve temel hata akışları test edilir.

Mevcut `app.py`, `ai_handler.py`, şablonlar ve arayüz değiştirilmedi. Mevcut Flask/Werkzeug sürümleri korundu; Gunicorn eklendi, önceden sürümsüz olan ReportLab ve pdfplumber yerelde test edilen sürümlere sabitlendi. Kullanılmayan OCR paketleri için sistem araçları eklenmedi; mevcut kod taranmış görsellerde OCR yapmıyor.

### 2. Apple Silicon üzerinde Docker'ı hazırla

https://docs.docker.com/desktop/setup/install/mac-install/ adresinden **Apple silicon** sürümünü kur, Docker Desktop'ı aç ve motorun hazır olmasını bekle. Terminal'de proje klasöründeyken:

```bash
docker --version
docker compose version
docker info
```

`docker info` sunucu bilgilerini vermeli. `Cannot connect` hatasında Docker Desktop'ın çalıştığını kontrol et. `command not found` hatasında Docker Desktop'ın komut satırı araçları ayarını kontrol edip Terminal'i yeniden aç.

`platform: linux/amd64` ekleme: Mac'te yerel ARM64 imajı oluşturulacak. GitHub CI iki mimariyi ayrı Linux makinelerde kontrol eder.

### 3. Anahtarı yalnızca kendi Mac'inde ayarla

Mevcut `.env` dosyan varsa onu koru. Yoksa:

```bash
test -f .env || cp .env.example .env
open -e .env
```

Dosyadaki `GEMINI_API_KEY=` değerinin yanına kendi anahtarını yaz ve kaydet. Anahtarı sohbete, ekran görüntüsüne, Dockerfile'a veya GitHub'a koyma. Compose yalnızca bu değişkeni konteynere aktarır. Gerçek anahtar CI için gerekli değildir.

Anahtarsız uygulama ana sayfayı açar fakat analiz çalışmaz. Sağlıklı konteyner durumu yalnızca web sunucusunun yanıt verdiğini gösterir; Gemini erişimini doğrulamaz.

### 4. Derle, başlat ve doğrula

```bash
docker compose config --quiet
docker compose up --build --wait --wait-timeout 120
docker compose ps
curl --fail http://127.0.0.1:5001/ -o /dev/null
curl --fail http://127.0.0.1:5001/list_pdfs
```

`config --quiet` anahtar değerini ekrana basmadan yapılandırmayı doğrular. İlk build paket indirmeleri nedeniyle birkaç dakika sürebilir. `ps` çıktısında `healthy` görmelisin. Tarayıcıda http://127.0.0.1:5001 açılır.

5001 doluysa `.env` içinde `APP_PORT=5002` yapıp tekrar başlat; tarayıcı ve curl adreslerinde 5002 kullan.

Gerçek Gemini doğrulaması için en az 100 karakter içeren, kişisel bilgi taşımayan bir TXT dosyası yükle. Analiz, UML ve indirilen PDF'yi kontrol et. Bu adım kendi API kotanı kullanır. Mevcut kod `gemini-2.0-flash` modelini kullanıyor; anahtar/model erişimi ayrıca doğrulanmalıdır. Bu çalışma model adını değiştirmedi.

PDF oluşturduktan sonra:

```bash
docker compose down
docker compose up --wait --wait-timeout 120
curl --fail http://127.0.0.1:5001/list_pdfs
```

Aynı PDF listede kalmalı ve indirilebilmeli. Eski Mac klasöründeki PDF'ler volume'e otomatik taşınmaz; kaynak dosyalar silinmez. `docker compose down` veriyi korur. **`docker compose down --volumes` kayıtlı konteyner PDF'lerini siler**; günlük kullanımda bu seçeneği ekleme.

Sorunda önce `docker compose logs --tail=80 web` ile incele. Logları paylaşmadan önce anahtar ve belge içeriği bulunmadığını kontrol et.

### 5. Uygulama testlerini çalıştır

Docker imajının içindeki gerçek bağımlılıklarla, API çağırmadan:

```bash
docker compose run --rm --no-deps \
  -e GEMINI_API_KEY=test-placeholder-not-a-real-key \
  -v "$PWD/tests:/tests:ro" \
  --entrypoint python web -m unittest discover -s /tests -v
```

Dört testin `OK` vermesi beklenir. Test PDF'leri geçici klasörde oluşturulur; kayıtlı raporlara dokunulmaz.

Docker dışında Python 3.11 ile çalıştırmak istersen:

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip check
.venv/bin/python -m unittest discover -s tests -v
```

### 6. GitHub'a gönder

Kendi mevcut depo klasöründe çalış. Önce `git status` ile kişisel, henüz kaydedilmemiş değişikliklerini kontrol et; bunları ezme. Değişiklikler yeni bir dalda hazırlanmalı:

```bash
git switch -c codex/docker-compose-ci
```

Hazırlanmış yama kullanılacaksa önce uyumluluğu kontrol et, sonra uygula:

```bash
git apply --check /YAMANIN/TAM/YOLU/docker-ci.patch
git apply /YAMANIN/TAM/YOLU/docker-ci.patch
```

`/YAMANIN/TAM/YOLU/` örnek yoldur; indirdiğin dosyanın gerçek yoluyla değiştir. Kontrol hata verirse zorlayarak uygulama; depon farklılaşmış olabilir. Bu çalışma alanındaki hazırlanmış kopyayı kullanıyorsan dal ve dosyalar zaten hazırdır; yama uygulama adımını atla.

Yukarıdaki Docker ve uygulama kontrolleri geçtikten sonra:

```bash
git diff --check
git status --short
git check-ignore .env
git add Dockerfile compose.yaml .dockerignore .env.example .gitignore requirements.txt README.md tests/test_app.py .github/workflows/ci.yml
git diff --cached --stat
git diff --cached
```

Son kontrolde gerçek anahtar ve kişisel dosya bulunmadığını doğrula. `.env` değil, boş anahtarlı `.env.example` gönderilmeli. Sonra:

```bash
git commit -m "Add Docker Compose and GitHub Actions CI"
git push -u origin codex/docker-compose-ci
```

GitHub kimlik doğrulama isterse kendi hesabınla tarayıcı/GitHub Desktop üzerinden giriş yap; şifre veya erişim anahtarını sohbete yazma. GitHub'da bu daldan `main` dalına bir pull request aç. **Actions → CI** altında her iki mimarinin işlerini incele. Yeşil sonuç görülmeden GitHub CI başarılı kabul edilmez. Hata varsa kırmızı adımın logundan ilerle. GitHub'da ücretsiz standart ARM runner erişimi yoksa ilgili işin neden başlamadığını önce kontrol et; Mac'teki ARM testi yine ayrıca tamamlanmalıdır.

### 7. Doğrulama kapsamı

Hazırlama sırasında Apple Silicon macOS üzerinde Python 3.11 ile dört uygulama testi, `pip check`, Gunicorn HTTP kontrolü ve `actionlint` YAML kontrolü çalıştırılır. Docker build/Compose doğrulaması için çalışan Docker motoru gerekir; GitHub CI sonucu ise push sonrası doğrulanır. Gerçek Gemini çağrısı bu otomatik testlere dahil değildir.


### 8. Bu çalışma alanında doğrulanan sonuçlar (18 Aralık 2026)

- Apple Silicon üzerinde yerel Linux ARM64 Docker imajı başarıyla derlendi.
- Compose yapılandırma kontrolü ve konteyner sağlık kontrolü geçti.
- Dört uygulama testi hem macOS Python 3.11 ortamında hem derlenen Docker imajında geçti. Gerçek Gemini çağrısı yapılmadı.
- Mac'ten `http://127.0.0.1:5001/` ve `/list_pdfs` uçlarına HTTP erişimi doğrulandı.
- Konteynerde gerçek PDF oluşturuldu, listelendi ve HTTP üzerinden indirildi. Konteyner `down` ile kaldırılıp yeniden oluşturulduktan sonra aynı PDF korunmuştu. Oluşturulan test PDF'si kontrol sonunda temizlendi.
- Konteynerin ARM64 mimarisinde ve UID 10001 ile çalıştığı, `/app/.env` dosyasının imajda bulunmadığı doğrulandı.
- GitHub Actions YAML dosyası actionlint ile doğrulandı. **GitHub üzerindeki CI çalışması, push sonrası ayrıca doğrulanmayı bekliyor.**
- Gerçek Gemini anahtarı/model erişimi henüz denenmedi.

Çalışma alanındaki çalışan test projesinin Compose adı `hatice-advisor-check` olarak seçildi. Aynı konteyneri yönetmek için bu klasörde `docker compose -p hatice-advisor-check ...` kullan. Örneğin durdurmak için `docker compose -p hatice-advisor-check down`. Normal proje adıyla ikinci bir konteyner başlatmak istersen önce bunu durdur; ikisi aynı 5001 portunu kullanır.
