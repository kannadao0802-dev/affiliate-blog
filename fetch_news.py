import feedparser
import json
import os

# 各ジャンルに合わせた新商品ニュースのRSSフィードURL（プレスリリースサイト PR TIMESを利用）
FEEDS = {
    "コスメ": "https://prtimes.jp/tv/beauty.xml",
    "ゲームソフト・ゲーミングデバイス": "https://prtimes.jp/tv/game.xml",
    "カメラ・家電": "https://prtimes.jp/tv/pc.xml",
    "釣り具・アウトドア": "https://prtimes.jp/tv/sports.xml"
}

def fetch_latest_products():
    results = {}
    for category, url in FEEDS.items():
        print(f"[{category}] の情報を取得中...")
        try:
            feed = feedparser.parse(url)
            items = []
            # 最新の5件を取得
            for entry in feed.entries[:5]:
                item = {
                    "title": entry.title,
                    "link": entry.link,
                    "published": entry.get("published", ""),
                    "summary": entry.get("summary", "")[:100] + "..." # 概要を一部抽出
                }
                items.append(item)
            results[category] = items
        except Exception as e:
            print(f"  エラーが発生しました: {e}")
            results[category] = []
            
    return results

if __name__ == "__main__":
    print("=== 新商品ニュース自動収集ツール ===")
    data = fetch_latest_products()
    
    # 取得したデータをJSON形式で保存（後でAIに読み込ませるためのデータ）
    output_path = "latest_products.json"
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"\n--- 取得完了！データは '{output_path}' に保存されました ---")
    
    # プレビュー表示
    for category, items in data.items():
        print(f"\n■ {category}")
        if not items:
            print("  (ニュースが見つかりませんでした)")
        for i, item in enumerate(items, 1):
            print(f"  {i}. {item['title']}")
