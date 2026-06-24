# Apaçık

**Offline, multilingual assistant for understanding official documents.**
*Resmî belgeleri kendi dilinde, çevrimdışı ve gizliliğini koruyarak anlamanı sağlayan açık kaynak asistan.*

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Offline](https://img.shields.io/badge/runs-100%25%20offline-success.svg)](#privacy)
[![No data leaves device](https://img.shields.io/badge/privacy-by%20design-brightgreen.svg)](#privacy)

---

## 🇹🇷 Türkçe

Milyonlarca insan; vergi ihbarnamesi, sosyal yardım yazısı, sözleşme, banka veya
sağlık ekstresi gibi resmî belgeleri **tam okuyamıyor** — bürokratik dil, yoğun
tablolar ya da dil engeli yüzünden. Bugünkü yapay zeka araçları ise bu hassas
belgeleri bir **buluta yüklemeyi** ve sürekli internet bağlantısı gerektiriyor.

**Apaçık her ikisini de ortadan kaldırır:**

- 🔒 **Tamamen çevrimdışı** — belge cihazından *hiç çıkmaz*. Gizlilik bir özellik değil, mimarinin kendisi.
- 🌍 **Çok dilli** — Türkçe ile başlar; her dil bir "dil paketi" olarak eklenir, kod değişmeden.
- 💻 **Ucuz donanımda** — gömülü, bağımlılıksız çekirdek; istersen yerel küçük bir model (Ollama) takılır.
- 🔎 **Şeffaf** — her cevabın **hangi satırdan** geldiğini gösterir. Vergi belgesiyle çalışan bir araç güven vermek zorundadır.

```bash
python -m apacik demo
python -m apacik ask belge.txt "Toplam ne kadar ödemem gerekiyor?"
```

## 🇬🇧 English

Hundreds of millions of people cannot fully read the official documents that
decide their money, rights and health — tax notices, benefit letters, contracts,
bank and medical statements. The only AI help available today requires uploading
these highly sensitive documents to a cloud server over a stable connection.

**Apaçık removes both barriers:** it runs **fully on-device** (no document ever
leaves your machine), works in **underserved languages** (Turkish first), runs on
**low-cost hardware**, and **cites the source line** behind every answer.

---

## Quickstart

```bash
git clone https://github.com/<you>/apacik
cd apacik
python -m apacik demo          # runs on the bundled anonymous Turkish tax notice
```

Ask your own document:

```bash
python -m apacik ask my_document.txt "Son ödeme tarihi ne zaman?" --lang tr
```

Optional natural-language answers with a local model (still 100% offline):

```bash
# requires a local Ollama model, e.g.  ollama pull llama3.2:1b
python -m apacik ask my_document.txt "Ne kadar borcum var?" --model llama3.2:1b
```

### Example output

```
SORU: Toplam ne kadar ödemem gerekiyor?
  → İlgili tutar: 20.305,85. (Kaynak satır: “| GENEL TOPLAM | ... | 20.305,85 |”)
    [güven: high]

SORU: İtiraz için ne kadar sürem var?
  → İlgili tarih/süre: 30 gün. (Kaynak satır: “...tebliğ tarihinden itibaren 30 gün içinde...”)
    [güven: high]
```

<a name="privacy"></a>
## Privacy by design

There is no network call in the reasoning core. Document parsing, retrieval and
answer extraction are pure standard library. The *optional* local model talks only
to `localhost`. You can airplane-mode your machine and Apaçık still works — which
is exactly the point for someone holding their tax or medical paperwork.

## How it works

```
document ──▶ parser  (locale-aware numbers + table structure)
         ──▶ retriever (streaming, memory-safe passage search)
         ──▶ engine   (classify question → extract value → cite source)
         ──▶ answer   (structured, or phrased by an optional local model)
```

- **`numbers.py`** auto-detects Turkish (`12.345,67`) vs US (`12,345.67`) number formats — mis-reading these on a tax form is dangerous, so parsing is explicit and tested.
- **`parser.py`** finds tables (pipe or space-aligned) and reads the cell where a row label meets a column label.
- **`retriever.py`** streams passages and never loads more than it needs, so it runs on a cheap laptop.
- **`languages.py`** holds the language packs. Adding a language = adding a dict.

## Adding a language

Add a `LanguagePack` in [`apacik/languages.py`](apacik/languages.py) with the
local synonyms and the words that signal an *amount* or a *date*. No code changes.
See `CONTRIBUTING.md`.

## Pitch / supporting materials

A short overview deck is in [`docs/Apacik_Pitch.pdf`](docs/Apacik_Pitch.pdf):
the problem, the offline + multilingual approach, a working demo, and the roadmap.

## Heritage

The core parsing and retrieval techniques were built and battle-tested by the
author in **Sentient's own Arena (OfficeQA) challenge** — a hard, full-corpus
document-QA benchmark — under exactly the frugal, offline-friendly constraints
this project productizes. Apaçık turns that proven engine into a public good.

## License

[Apache-2.0](LICENSE) — open core, permanent ownership, no lock-in. Anyone can
audit it, run it, or adapt it to a new language forever.
