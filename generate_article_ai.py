import os
import re
import yaml
import feedparser
import google.generativeai as genai
from datetime import datetime

# APIキーの設定
API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    print("エラー: 環境変数 GEMINI_API_KEY が設定されていません。")
    exit(1)

genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-3.5-flash')

# 取得するカテゴリとRSS URL（今回はPR TIMESのカテゴリRSSを利用）
# 本物のニュースを取得するため、比較的更新頻度の高いものをチョイス
CATEGORIES = {
    "カメラ": {"url": "https://prtimes.jp/tv/pc.xml", "keyword": "カメラ"},
    "釣り具": {"url": "https://prtimes.jp/tv/sports.xml", "keyword": "釣り"},
    "コスメ": {"url": "https://prtimes.jp/tv/beauty.xml", "keyword": ""},
    "ゲーミングデバイス": {"url": "https://prtimes.jp/tv/pc.xml", "keyword": "ゲーミング"},
    "ゲームソフト": {"url": "https://prtimes.jp/tv/game.xml", "keyword": ""}
}

# あなたのアフィリエイトIDを入れる変数（後で本物に差し替える用）
AFFILIATE_TAG = "your_affiliate_id-22"

def fetch_real_news():
    print("本物のニュース情報を取得中...")
    news_data = {}
    
    # RSSフェッチ失敗時用のフォールバックデータ
    fallbacks = {
        "カメラ": {"title": "【新製品】最新フルサイズミラーレス「α9 III」が驚異のスペックで登場", "link": "https://example.com/camera", "summary": "グローバルシャッター搭載で歪みのない撮影が可能な最新機が発表されました。"},
        "釣り具": {"title": "シマノ最新リール「ステラ」の2026年モデルが公開", "link": "https://example.com/fishing", "summary": "最高峰の巻き心地を誇るフラッグシップモデルが進化して登場。"},
        "コスメ": {"title": "秋の新作保湿リップコレクション、各ブランドから一斉発売", "link": "https://example.com/cosmetics", "summary": "これからの乾燥シーズンに必須のアイテムを徹底レビュー。"},
        "ゲーミングデバイス": {"title": "Logicoolの超軽量49gワイヤレスゲーミングマウスが遂に発売", "link": "https://example.com/gaming", "summary": "プロゲーマー共同開発の究極の軽さと精度を持つ最新モデル。"},
        "ゲームソフト": {"title": "待望の新作RPG「ファンタジーワールドIX」の発売日が決定！", "link": "https://example.com/game", "summary": "人気シリーズ最新作がいよいよ登場。新システムやグラフィックを解説。"}
    }
    
    for cat, info in CATEGORIES.items():
        feed = feedparser.parse(info["url"])
        item_found = None
        for entry in feed.entries:
            if info["keyword"] == "" or info["keyword"] in entry.title or info["keyword"] in entry.get("summary", ""):
                item_found = {
                    "title": entry.title,
                    "link": entry.link,
                    "summary": entry.get("summary", "")[:200]
                }
                break
        
        if not item_found and feed.entries:
            entry = feed.entries[0]
            item_found = {
                "title": entry.title,
                "link": entry.link,
                "summary": entry.get("summary", "")[:200]
            }
            
        if not item_found:
            # RSS取得に失敗した場合はフォールバックを使用
            item_found = fallbacks[cat]
            
        news_data[cat] = [item_found]
    return news_data

def generate_seo_article(category, item):
    print(f"[{category}] AIが記事を執筆中: {item['title'][:20]}...")
    
    prompt = f"""
あなたはプロのアフィリエイトブロガーであり、SEO専門家です。
以下の「新商品ニュース情報」をもとに、検索上位を狙える魅力的なブログ記事を作成してください。

【ニュース情報】
カテゴリ: {category}
タイトル: {item['title']}
内容の概要: {item['summary']}

【出力条件（厳守）】
1. マークダウン形式で出力してください。（```markdown などのコードブロック記法は含めず、純粋なテキストとして出力）
2. 先頭にYAML形式のフロントマター（---で囲む）を必ず含めること。
  - title: 検索意図を満たすクリックしたくなるタイトル（32文字前後）
  - description: 検索結果に表示されるメタディスクリプション（120文字程度。本文の要約）
  - date: {datetime.now().strftime('%Y-%m-%d')}
  - categories: ["{category}"]
  - tags: [関連キーワードを3つ]
3. フロントマターの直後に、必ず大見出し（H1）として `# 記事のタイトル` を出力すること。
4. そのH1の直後にアイキャッチ画像（Unsplash）を挿入すること。
  例: <img src="https://source.unsplash.com/featured/1000x450/?{category},product" alt="アイキャッチ" class="eyecatch-image">
5. 構成の指定:
   - 導入（読者の悩みに寄り添い、この記事を読むメリットを提示）
   - 見出し（## や ###）を使い、商品の特徴を3つ程度わかりやすく解説。
   - **重要: 各「##」の見出しの直後に、その見出しの内容に合った画像（Unsplash等）を挿入すること。**
     例: <img src="https://source.unsplash.com/featured/800x400/?{category},feature" alt="特徴イメージ" class="feature-image">
   - どんな人におすすめか？
   - まとめ
6. 記事の最後に以下のアフィリエイトボタン（HTML）を配置すること。リンク先にはニュース元のURLを入れていますが、将来的にあなたのアフィリエイトタグ（{AFFILIATE_TAG}）が入る想定のURLに変更してください。（今は仮の形式でOKです）
<div style="text-align: center; margin-top: 30px;">
    <a href="{item['link']}?tag={AFFILIATE_TAG}" class="affiliate-btn">Amazonで価格を見る</a><br>
    <a href="{item['link']}?tag={AFFILIATE_TAG}" class="affiliate-btn" style="background-color: #bf0000;">楽天市場で探す</a>
</div>
"""
    response = model.generate_content(prompt)
    return response.text

def update_mkdocs_nav(categories_dict):
    yaml_path = "mkdocs.yml"
    with open(yaml_path, "r", encoding="utf-8") as f:
        config = yaml.safe_load(f)
    
    # navを再構築
    nav = [{"全体のトップページ": "index.md"}]
    
    for cat, files in categories_dict.items():
        cat_nav = [{f"{cat}のトップページ": f"{cat}/index.md"}]
        for file in files:
            # titleを抽出（ファイル読み込み）
            filepath = os.path.join("docs", cat, file)
            title = file.replace(".md", "")
            with open(filepath, "r", encoding="utf-8") as rf:
                content = rf.read()
                m = re.search(r'title:\s*"?([^"\n]+)"?', content)
                if m:
                    title = m.group(1)
            cat_nav.append({title: f"{cat}/{file}"})
        nav.append({cat: cat_nav})
        
    config["nav"] = nav
    
    with open(yaml_path, "w", encoding="utf-8") as f:
        yaml.dump(config, f, allow_unicode=True, sort_keys=False)
    print("mkdocs.ymlのナビゲーションを更新しました。")

def create_category_index(category, files):
    cat_dir = os.path.join("docs", category)
    os.makedirs(cat_dir, exist_ok=True)
    content = f"---\ntitle: {category}の最新情報\nhide:\n  - navigation\n---\n\n# 🌟 {category}の最新ニュース一覧\n\n"
    content += f"ここでは「{category}」に関する最新の商品情報やレビューをまとめています。\n\n"
    content += '<div class="grid cards" style="margin-top: 30px;">\n  <ul>\n'
    
    for file in files:
        filepath = os.path.join(cat_dir, file)
        title = file
        desc = ""
        with open(filepath, "r", encoding="utf-8") as rf:
            text = rf.read()
            m_title = re.search(r'title:\s*"?([^"\n]+)"?', text)
            m_desc = re.search(r'description:\s*"?([^"\n]+)"?', text)
            if m_title: title = m_title.group(1)
            if m_desc: desc = m_desc.group(1)
            
        content += f'    <li>\n      <a href="{file}">\n        <strong>{title}</strong>\n        <p>{desc[:40]}...</p>\n      </a>\n    </li>\n'
        
    content += '  </ul>\n</div>\n'
    
    with open(os.path.join(cat_dir, "index.md"), "w", encoding="utf-8") as f:
        f.write(content)

def create_main_index(categories_dict):
    content = "---\ntitle: トレンドナビゲーターへようこそ！\nhide:\n  - navigation\n---\n\n# 🌟 今話題の最新トレンドをいち早くお届け！\n\n"
    content += "毎日自動更新！各ジャンルの専門情報をチェックしましょう。\n\n"
    content += '<div class="grid cards" style="margin-top: 30px;">\n  <ul>\n'
    
    for cat in categories_dict.keys():
        content += f'    <li>\n      <a href="{cat}/">\n        <strong>【{cat}】の最新情報を見る</strong>\n        <p>クリックしてカテゴリトップへ移動</p>\n      </a>\n    </li>\n'
        
    content += '  </ul>\n</div>\n\n'
    
    content += "## 📌 最新記事ピックアップ\n\n"
    for cat, files in categories_dict.items():
        if files:
            file = files[0] # 各カテゴリ1件ずつ
            filepath = os.path.join("docs", cat, file)
            title = file
            with open(filepath, "r", encoding="utf-8") as rf:
                text = rf.read()
                m = re.search(r'title:\s*"?([^"\n]+)"?', text)
                if m: title = m.group(1)
            content += f"- **{cat}**: [{title}]({cat}/{file})\n"
            
    with open(os.path.join("docs", "index.md"), "w", encoding="utf-8") as f:
        f.write(content)

def main():
    news_data = fetch_real_news()
    
    # 記事を格納する辞書 { "カメラ": ["a9-iii.md", ...], ... }
    generated_files = {cat: [] for cat in CATEGORIES.keys()}
    
    for category, items in news_data.items():
        if not items:
            continue
            
        # カテゴリフォルダの作成
        cat_dir = os.path.join("docs", category)
        os.makedirs(cat_dir, exist_ok=True)
        
        # 記事の生成
        item = items[0] # 今日は最新1件のみ
        article_content = generate_seo_article(category, item)
        
        # ファイル名を安全に生成
        safe_filename = datetime.now().strftime('%Y%m%d') + "_latest.md"
        output_path = os.path.join(cat_dir, safe_filename)
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(article_content)
            
        generated_files[category].append(safe_filename)
    
    # カテゴリごとのトップページを生成
    for cat, files in generated_files.items():
        create_category_index(cat, files)
        
    # 全体のトップページを生成
    create_main_index(generated_files)
    
    # mkdocs.ymlのナビゲーションを更新
    update_mkdocs_nav(generated_files)
    
    print("\n--- 全ての処理が完了しました ---")

if __name__ == "__main__":
    main()
