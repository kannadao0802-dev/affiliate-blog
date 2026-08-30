import os
import json
import google.generativeai as genai
from datetime import datetime

# APIキーの設定（実行時に環境変数から取得）
API_KEY = os.environ.get("GEMINI_API_KEY")
if not API_KEY:
    print("エラー: 環境変数 GEMINI_API_KEY が設定されていません。")
    exit(1)

genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-3.5-flash')

def load_news():
    try:
        with open("latest_products.json", "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        print("エラー: latest_products.json が見つかりません。")
        return {}

def generate_seo_article(category, item):
    print(f"\n[{category}] の記事を生成中: {item['title']}")
    
    prompt = f"""
あなたはプロのアフィリエイトブロガーであり、SEO専門家です。
以下の「新商品ニュース情報」をもとに、検索上位を狙える魅力的なブログ記事を作成してください。

【ニュース情報】
カテゴリ: {category}
タイトル: {item['title']}
内容の概要: {item['summary']}

【出力条件（厳守）】
1. マークダウン形式で出力してください。（```markdown などのコードブロック記法は含めず、純粋なテキストとして出力してください）
2. 先頭にYAML形式のフロントマター（---で囲む）を必ず含めること。
  - title: 検索意図を満たすクリックしたくなるタイトル（32文字前後）
  - description: 検索結果に表示されるメタディスクリプション（120文字程度。本文の要約であり、見出しと内容が一致していること）
  - date: {datetime.now().strftime('%Y-%m-%d')}
  - categories: ["{category}"]
  - tags: [関連キーワードを3つ]
3. フロントマターの直後に、**必ず大見出し（H1）として `# 記事のタイトル` を出力**すること。
4. そのH1の直後に、アイキャッチ画像を挿入すること。
  例: <img src="https://source.unsplash.com/featured/1000x450/?{category},product" alt="アイキャッチ" class="eyecatch-image">
  ※公式からの画像取得はスクレイピング禁止対策等の関係で安定しないため、ひとまずUnsplashの画像URL（上記形式）を使ってください。
5. 構成の指定:
   - 導入（読者の悩みに寄り添い、この記事を読むメリットを提示）
   - 見出し（## や ###）を使い、商品の特徴を3つ程度わかりやすく解説。見出しと本文の内容は必ず一致させる。
   - どんな人におすすめか？
   - まとめ
6. 記事の最後に以下のアフィリエイトボタン（HTML）を配置すること。
<div style="text-align: center; margin-top: 30px;">
    <a href="{item['link']}" class="affiliate-btn">Amazonで価格を見る</a><br>
    <a href="{item['link']}" class="affiliate-btn" style="background-color: #bf0000;">楽天市場で探す</a>
</div>
7. アフィリエイトボタンの更に下に、回遊性を高めるための関連記事リンクを配置すること。
  例:
  ---
  ## 🔗 こちらの記事も人気です
  - [【トップページへ戻る】トレンドナビゲーターで他の最新ニュースをチェック！](../index.md)
  - [他の{category}に関する最新情報を見る](./)
"""

    response = model.generate_content(prompt)
    return response.text

def main():
    data = load_news()
    if not data:
        return
        
    for category, items in data.items():
        if not items:
            continue
            
        # テストのため、各カテゴリの最初の1件だけ記事化する
        item = items[0]
        article_content = generate_seo_article(category, item)
        
        # ファイル名の生成（適当に英数字に変換するか、シンプルに連番などにする）
        # 今回はシンプルにカテゴリのローマ字などを使わず、安全な名前にする
        safe_filename = f"{category.replace('・', '_')}_latest.md"
        output_path = os.path.join("docs", safe_filename)
        
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(article_content)
        
        print(f" -> 保存完了: {output_path}")
        
    print("\nすべての記事生成が完了しました！ブラウザでローカルサーバーを確認してください。")

if __name__ == "__main__":
    main()
