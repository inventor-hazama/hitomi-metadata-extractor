# Hitomi.la メタデータ抽出ツール

作品ページから以下のメタデータを抽出してJSONで出力するツールです。

- Group（サークル名）
- Type（作品タイプ）
- Language（言語）
- Series（作品元）
- Characters（キャラクター）
- Tags（タグ）

## セットアップ

```bash
# 依存パッケージのインストール
pip install -r requirements.txt

# Playwrightブラウザのインストール
playwright install chromium
```

## 使い方

### 単一URLの処理

```bash
python hitomi_metadata_extractor.py "https://hitomi.la/doujinshi/..." 
```

### 複数URLの処理

```bash
python hitomi_metadata_extractor.py "URL1" "URL2" "URL3"
```

### オプション

| オプション | 説明 |
|:---|:---|
| `-o, --output` | 出力JSONファイルパス（デフォルト: `output/metadata.json`） |
| `--no-headless` | ブラウザを表示して実行（デバッグ用） |

### 出力例

```json
[
  {
    "url": "https://hitomi.la/doujinshi/...",
    "title": "Surprise Meister KogaNue by satetsu | Hitomi.la",
    "extracted_at": "2026-01-09T18:05:00.000000",
    "group": ["satellites"],
    "type": "doujinshi",
    "language": "日本語",
    "series": ["touhou project"],
    "characters": ["kogasa tatara", "nue houjuu"],
    "tags": ["femdom", "full color", "monster girl", "umbrella"]
  }
]
```

## Pythonモジュールとしての利用

```python
import asyncio
from hitomi_metadata_extractor import process_urls

async def main():
    urls = [
        "https://hitomi.la/doujinshi/...",
        "https://hitomi.la/manga/..."
    ]
    results = await process_urls(urls, output_file="my_output.json")
    print(results)

asyncio.run(main())
```
