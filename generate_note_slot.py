import os
import sys
import google.generativeai as genai
from datetime import datetime

# APIキーの設定
API_KEY = os.environ.get('GEMINI_API_KEY')
if not API_KEY:
    print("エラー: GEMINI_API_KEY が設定されていません。環境変数を設定してください。")
    sys.exit(1)

genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-3.5-flash')

def generate_slot_note(machine_name):
    prompt = f"""
あなたは月収100万円以上を安定して稼ぐ、プロの兼業スロッター（ハイエナ・期待値稼働メイン）です。
「{machine_name}」というスロット機種に関する、note用の有料記事の下書きを作成してください。

【執筆ルール（厳守）】
1. AIが書いたような硬い文章や「です・ます」の単調な繰り返しを避け、実際の人間（スロッター）がブログで語りかけるような、少しラフで自信に満ちた自然な文体にしてください。
2. 以下の構成でマークダウン形式で出力してください。

# 記事のタイトル (クリックしたくなる、煽りを含んだ魅力的なタイトル)

（アイキャッチ画像が入る想定の空行）

## 無料公開ゾーン
- 導入の挨拶（最近の稼働状況や、なぜこの台を取り上げるのか）
- 「{machine_name}」の基本的なスペックやハイエナのしやすさに対する個人的な評価
- 「この台は〇〇の知識があるだけで、他のライバルに差をつけて勝てます」という読者の期待感を煽る文章

--- ✂️ ここから下は有料ゾーン（note設定時にラインを引く） ✂️ ---

## 有料公開ゾーン
- 【完全版】天井期待値・ゾーン狙い目の具体的なG数（実践値や独自の考察を交える）
- 誰も知らない（気づきにくい）美味しいヤメ時、またはモード示唆の解説
- 設定変更後（リセット時）の恩恵と狙い方
- 最後に、購入してくれた方への感謝と、継続して勝つためのマインドセット

【注意事項】
架空の数値や実践値で構いませんので、いかにもプロが独自集計したかのようなリアルな数値（例：350G〜期待値〇〇円、リセット時は〇〇Gまで打てる等）を必ず記載してください。
"""
    
    print(f"「{machine_name}」のnote記事を作成中...")
    response = model.generate_content(prompt)
    
    # 保存先ディレクトリの作成
    os.makedirs('note_articles', exist_ok=True)
    
    # ファイルに保存
    filename = f"note_{machine_name.replace(' ', '_').replace('！', '')}_{datetime.now().strftime('%Y%m%d%H%M%S')}.md"
    filepath = os.path.join('note_articles', filename)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(response.text)
        
    print(f"完了！記事を保存しました: {filepath}")
    return filepath

if __name__ == '__main__':
    # 引数で機種名を受け取る
    if len(sys.argv) > 1:
        machine_name = sys.argv[1]
    else:
        machine_name = input("記事にしたいスロットの機種名を入力してください: ")
        
    generate_slot_note(machine_name)
