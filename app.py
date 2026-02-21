import streamlit as st
import feedparser
import urllib.parse
import base64

def get_base64_of_bin_file(bin_file):
    with open(bin_file, 'rb') as f:
        data = f.read()
    return base64.b64encode(data).decode()

def main():
    # 1. ワイド表示の有効化 layout="wide" (すでに設定済み)
    st.set_page_config(page_title="CHRONOGATE INTEL HUB", page_icon="📰", layout="wide")
    
    # --- カスタムCSSの適用 ---
    # 背景：深い黒 (#0d0d0d)
    # 文字：明るいグレー (#e0e0e0)
    # アクセント：赤 (#E60012)
    custom_css = """
    <style>
    /* 全体の背景色とフォント色 */
    .stApp {
        background-color: #0d0d0d;
        color: #e0e0e0;
        font-family: 'Consolas', 'Courier New', monospace;
    }
    
    /* ヘッダーやテキストの色変更 */
    h1, h2, h3, h4, h5, h6, p, div {
        color: #e0e0e0 !important;
    }
    
    /* アクセントカラー（赤）を各所に適用 */
    /* 検索バー枠線 */
    div[data-baseweb="input"] {
        border: 1px solid #E60012 !important;
        background-color: #1a1a1a !important;
        border-radius: 4px;
        transition: box-shadow 0.3s ease;
    }
    div[data-baseweb="input"]:focus-within {
        box-shadow: 0 0 8px rgba(230, 0, 18, 0.8) !important;
    }
    
    /* ボタンデザイン */
    .stButton>button, .stLinkButton>a {
        border: 1px solid #E60012 !important;
        background-color: transparent !important;
        color: #E60012 !important;
        border-radius: 4px;
        font-weight: bold;
        transition: all 0.3s ease;
        text-decoration: none;
    }
    
    /* ボタンホバー時 */
    .stButton>button:hover, .stLinkButton>a:hover {
        background-color: #E60012 !important;
        color: #ffffff !important;
        box-shadow: 0 0 10px #E60012 !important;
        border-color: #E60012 !important;
    }

    /* リンクの色 */
    a {
        color: #E60012 !important;
    }
    
    /* 区切り線 */
    hr {
        border-top: 1px solid #E60012;
        opacity: 0.5;
    }
    
    /* サイドバーの背景 */
    [data-testid="stSidebar"] {
        background-color: #121212 !important;
        border-right: 1px solid #333333;
    }

    /* --- カードデザイン（サイバー風） --- */
    /* Streamlit v1.27+ の st.container(border=True) で生成されるコンテナ要素をターゲット */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #161618 !important;   /* 黒背景 */
        border: 1px solid #333333 !important;   /* 薄い枠線 */
        border-radius: 8px !important;
        padding: 10px;
        margin-bottom: 15px;
        transition: all 0.3s ease;
        height: 100%;  /* 高さを100%にして列間でサイズを揃える */
        display: flex;
        flex-direction: column;
    }
    
    /* マウスホバー時のネオンシャドウエフェクト */
    [data-testid="stVerticalBlockBorderWrapper"]:hover {
        border-color: #E60012 !important;
        box-shadow: 0 0 15px rgba(230, 0, 18, 0.6), inset 0 0 10px rgba(230, 0, 18, 0.1) !important;
        transform: translateY(-2px);
    }
    
    /* ロゴ画像のコンテナスタイル */
    .logo-container {
        text-align: center;
        margin-bottom: 20px;
        padding-bottom: 15px;
        border-bottom: 1px dashed #E60012;
    }
    .logo-img {
        max-width: 80%;
        border-radius: 4px;
        /* ロゴ自体を少し目立たせるエフェクト */
        filter: drop-shadow(0 0 5px rgba(230,0,18,0.5));
    }

    /* 3列表示の際に縦幅を満たすためのFlexbox調整 */
    [data-testid="column"] {
        display: flex;
        flex-direction: column;
    }
    [data-testid="column"] > div {
        flex: 1;
        display: flex;
        flex-direction: column;
    }
    </style>
    """
    st.markdown(custom_css, unsafe_allow_html=True)
    
    # --- サイドバー (検索・ロゴ領域) ---
    with st.sidebar:
        # ロゴ画像 (logo.png) の表示
        try:
            # 同じフォルダ内にある logo.png を読み込む
            img_base64 = get_base64_of_bin_file("logo.png")
            st.markdown(
                f'''
                <div class="logo-container">
                    <img src="data:image/png;base64,{img_base64}" class="logo-img" alt="Company Logo">
                </div>
                ''',
                unsafe_allow_html=True
            )
        except Exception as e:
            # エラーが出ないよう、フォールバックのテキスト表示
            st.markdown(
                '''
                <div class="logo-container">
                    <h2 style="color:#E60012; margin:0; font-family:'Courier New', monospace;">[ NO LOGO ]</h2>
                    <p style="font-size:0.8em; color:#666;">logo.png not found.</p>
                </div>
                ''',
                unsafe_allow_html=True
            )
            
        st.header("Search Settings")
        
        # トピックの選択肢と検索キーワードの定義
        topic_options = {
            "AI全般": "Artificial Intelligence",
            "gumi": "ゲーム会社 gumi",
            "ドリコム": "ゲーム会社 ドリコム",
            "マトリックス": "ゲーム会社 マトリックス",
            "コロプラ": "ゲーム会社 コロプラ",
            "ヴィジュアルアーツ": "ゲーム会社 ヴィジュアルアーツ",
            "ゲームフリーク": "ゲーム会社 ゲームフリーク",
            "クロノゲート": "ゲーム会社 クロノゲート",
            "Too Kyo Games": "Too Kyo Games",
            "89produce": "89produce",
            "SpiralAI": "SpiralAI",
            "梶裕貴": "声優 梶裕貴",
            "コンシューマーゲーム全般": "コンシューマーゲーム",
            "ソーシャルゲーム全般": "ソーシャルゲーム",
            "自由に入力する": ""
        }
        
        selected_topic = st.radio("Category", list(topic_options.keys()))
        
        if selected_topic == "自由に入力する":
            search_query = st.text_input("Keywords", value="")
        else:
            search_query = topic_options[selected_topic]
            # 選択中のキーワードを表示
            st.caption(f"**Search Keyword:** {search_query}")
    
    # --- メイン画面 ---
    st.title("🔴 CHRONOGATE INTEL HUB_")
    st.markdown("---")
    
    if not search_query:
        st.warning("Please enter search keywords.")
        return
        
    encoded_query = urllib.parse.quote(search_query)
    rss_url = f"https://news.google.com/rss/search?q={encoded_query}&hl=ja&gl=JP&ceid=JP:ja"
    
    with st.spinner(f"Fetching data for [{search_query}]..."):
        feed = feedparser.parse(rss_url)
        entries = feed.entries
        
    st.markdown(f"### [ RESULT: {len(entries)} items found for \"{search_query}\" ]")
    st.write("") # スペーサー
    
    # 画像抽出用のヘルパー関数
    def extract_image_url(entry, topic):
        # media:content があれば使用
        if 'media_content' in entry and len(entry.media_content) > 0:
            return entry.media_content[0].get('url')
        
        # summary内にimgタグがあればURLを抽出
        if 'summary' in entry:
            import re
            match = re.search(r'<img[^>]+src=["\'](.*?)["\']', entry.summary)
            if match:
                return match.group(1)
        
        # カテゴリーごとのサイバー風代替画像マッピング
        fallback_images = {
            "AI全般": "https://images.unsplash.com/photo-1620712943543-bcc4688e7485?w=500", # Neural network/AI
            "SpiralAI": "https://images.unsplash.com/photo-1677442136019-21780ecad995?w=500", # Tech brain/AI
            "gumi": "https://images.unsplash.com/photo-1542751371-adc38448a05e?w=500", # Gaming console/neon
            "ドリコム": "https://images.unsplash.com/photo-1550745165-9bc0b252726f?w=500", # Retro/neon arcade
            "マトリックス": "https://images.unsplash.com/photo-1552820728-8b83bb6b773f?w=500", # Arcade stick/gaming
            "コロプラ": "https://images.unsplash.com/photo-1493723843671-1d655e66ac1c?w=500", # PC Gaming setup
            "ヴィジュアルアーツ": "https://images.unsplash.com/photo-1511512578047-dfb367046420?w=500", # Neon lights/gaming
            "ゲームフリーク": "https://images.unsplash.com/photo-1605901309584-818e25960b8f?w=500", # Cyberpunk aesthetic
            "クロノゲート": "https://images.unsplash.com/photo-1518770660439-4636190af475?w=500", # Circuit board/hardware
            "Too Kyo Games": "https://images.unsplash.com/photo-1538481199705-c710c4e965fc?w=500", # Dark arcade style
            "89produce": "https://images.unsplash.com/photo-1560253023-3ec5d502959f?w=500", # Neon esports/setup
            "梶裕貴": "https://images.unsplash.com/photo-1598488035139-bdbb2231ce04?w=500", # Microphone/studio neon
            "コンシューマーゲーム全般": "https://images.unsplash.com/photo-1486401899868-0e435ed85128?w=500", # Console gaming
            "ソーシャルゲーム全般": "https://images.unsplash.com/photo-1526498460520-4c246339dccb?w=500", # Mobile smartphone dark
            "自由に入力する": "https://images.unsplash.com/photo-1526374965328-7f61d4dc18c5?w=500" # Hacker/matrix default
        }
        
        # 取得できない場合のプレースホルダー画像（トピックに応じて出し分け）
        return fallback_images.get(topic, fallback_images["自由に入力する"])
    
    # 日付パースとソート処理
    import email.utils
    from datetime import datetime
    
    def parse_date(date_string):
        """RSSの日付文字列（RFC-822）をdatetimeオブジェクトに変換する"""
        try:
            if not date_string: return None
            # email.utils.parsedate_to_datetime を使うとタイムゾーンもハンドリングできる
            parsed = email.utils.parsedate_to_datetime(date_string)
            return parsed
        except Exception:
            return None
            
    # 各エントリーに dt オブジェクトを持たせて降順ソート
    for entry in entries:
        raw_date = entry.get('published') or entry.get('updated', '')
        entry['parsed_datetime'] = parse_date(raw_date)
        
    entries.sort(key=lambda x: x.get('parsed_datetime') or datetime.min, reverse=True)
    
    def format_date_jp(dt_obj, raw_string):
        """datetimeオブジェクトを日本語のフォーマットに変換する"""
        if dt_obj is None:
            return raw_string if raw_string else "DATE UNKNOWN"
        return dt_obj.strftime("%Y年%m月%d日 %H:%M")
    
    if not entries:
        st.info("No related articles found. Please try another keyword.")
    else:
        # 2. 3列カラムを作成 (st.columns(3))
        cols = st.columns(3)
        for i, entry in enumerate(entries):
            # i番目の記事を、(i % 3)列目に順番に配置
            with cols[i % 3]:
                # カード型コンテナ
                with st.container(border=True):
                    # サムネイル画像（HTML/CSSでサイズ固定・トリミング・暗めのフィルターを適用）
                    img_url = extract_image_url(entry, selected_topic)
                    st.markdown(
                        f"""
                        <div style="
                            width: 100%;
                            height: 150px;
                            overflow: hidden;
                            border-radius: 4px;
                            margin-bottom: 10px;
                            border-bottom: 1px solid #E60012;
                        ">
                            <img src="{img_url}" style="
                                width: 100%;
                                height: 100%;
                                object-fit: cover;
                                filter: brightness(0.4) contrast(1.2) grayscale(0.2);
                                transition: filter 0.3s ease;
                            " onmouseover="this.style.filter='brightness(0.7) contrast(1.2)'" onmouseout="this.style.filter='brightness(0.4) contrast(1.2) grayscale(0.2)'">
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    
                    # タイトル
                    st.subheader(entry.title)
                    
                    # 発行日（パース・ソート済みの日本語フォーマットを表示）
                    raw_published = entry.get('published', 'DATE UNKNOWN')
                    formatted_pub = format_date_jp(entry.get('parsed_datetime'), raw_published)
                    st.markdown(f"<span style='color:#E60012;'>[DATE]</span> {formatted_pub}", unsafe_allow_html=True)
                    
                    # 要約
                    summary = entry.get('summary', 'No summary available.')
                    # 不要なデフォルトスタイルを干渉させないために div で囲む。flex-grow:1 でボタン位置を下に押し下げる
                    st.markdown(f"<div style='font-size: 0.9em; margin-bottom: 20px; flex-grow: 1;'>{summary}</div>", unsafe_allow_html=True)
                    
                    # 元記事へのリンク
                    st.link_button("ACCESS SOURCE", entry.link)

if __name__ == "__main__":
    main()
