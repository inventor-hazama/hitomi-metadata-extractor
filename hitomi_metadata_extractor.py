"""
Hitomi.la メタデータ抽出ツール
作品ページからGroup, Type, Language, Series, Characters, Tagsを取得してJSONで出力
"""

import json
import asyncio
import argparse
from datetime import datetime
from pathlib import Path
from playwright.async_api import async_playwright


async def extract_metadata(page, url: str) -> dict:
    """
    ページからメタデータを抽出する
    
    Args:
        page: Playwrightのページオブジェクト
        url: 作品ページのURL
    
    Returns:
        メタデータを含む辞書
    """
    await page.goto(url, wait_until="networkidle")
    
    # タイトルを取得
    title = await page.title()
    
    # 各メタデータを抽出
    metadata = {
        "url": url,
        "title": title,
        "extracted_at": datetime.now().isoformat(),
        "group": [],
        "type": None,
        "language": None,
        "series": [],
        "characters": [],
        "tags": []
    }
    
    # Group
    group_elements = await page.query_selector_all("#groups a")
    for el in group_elements:
        text = await el.inner_text()
        metadata["group"].append(text.strip())
    
    # Type
    type_element = await page.query_selector("#type a")
    if type_element:
        metadata["type"] = (await type_element.inner_text()).strip()
    
    # Language
    language_element = await page.query_selector("#language a")
    if language_element:
        metadata["language"] = (await language_element.inner_text()).strip()
    
    # Series
    series_elements = await page.query_selector_all("#series a")
    for el in series_elements:
        text = await el.inner_text()
        metadata["series"].append(text.strip())
    
    # Characters
    characters_elements = await page.query_selector_all("#characters a")
    for el in characters_elements:
        text = await el.inner_text()
        metadata["characters"].append(text.strip())
    
    # Tags
    tags_elements = await page.query_selector_all("#tags a")
    for el in tags_elements:
        text = await el.inner_text()
        metadata["tags"].append(text.strip())
    
    return metadata


async def process_urls(urls: list[str], output_file: str = None, headless: bool = True) -> list[dict]:
    """
    複数のURLを処理してメタデータを抽出
    
    Args:
        urls: 処理する作品ページURLのリスト
        output_file: 出力JSONファイルパス（指定時はファイルにも保存）
        headless: ヘッドレスモードで実行するか
    
    Returns:
        抽出したメタデータのリスト
    """
    results = []
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        page = await context.new_page()
        
        for i, url in enumerate(urls, 1):
            print(f"[{i}/{len(urls)}] 処理中: {url}")
            try:
                metadata = await extract_metadata(page, url)
                results.append(metadata)
                print(f"  ✓ 抽出完了: {metadata['title']}")
            except Exception as e:
                print(f"  ✗ エラー: {e}")
                results.append({
                    "url": url,
                    "error": str(e),
                    "extracted_at": datetime.now().isoformat()
                })
        
        await browser.close()
    
    # ファイルに保存
    if output_file:
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        print(f"\n結果を保存しました: {output_path}")
    
    return results


async def main():
    parser = argparse.ArgumentParser(
        description="Hitomi.la 作品ページからメタデータを抽出"
    )
    parser.add_argument(
        "urls",
        nargs="+",
        help="抽出対象の作品ページURL（複数指定可）"
    )
    parser.add_argument(
        "-o", "--output",
        default="output/metadata.json",
        help="出力JSONファイルパス（デフォルト: output/metadata.json）"
    )
    parser.add_argument(
        "--no-headless",
        action="store_true",
        help="ブラウザを表示して実行"
    )
    
    args = parser.parse_args()
    
    results = await process_urls(
        urls=args.urls,
        output_file=args.output,
        headless=not args.no_headless
    )
    
    # 標準出力にも結果を表示
    print("\n=== 抽出結果 ===")
    print(json.dumps(results, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    asyncio.run(main())
