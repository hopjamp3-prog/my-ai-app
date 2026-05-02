import streamlit as st
import google.generativeai as genai
from datetime import datetime
import os
import pandas as pd
import io
import json

# 設定ファイルのパス
CONFIG_FILE = "config.json"

# APIキーの読み込み・保存関数
def load_config():
    """設定ファイルからAPIキーを読み込む"""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_config(api_key, admin_password):
    """設定ファイルにAPIキーを保存"""
    config = {
        "api_key": api_key,
        "admin_password": admin_password
    }
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

def get_saved_api_key():
    """保存されたAPIキーを取得"""
    config = load_config()
    return config.get("api_key", "")

def get_admin_password():
    """管理者パスワードを取得"""
    config = load_config()
    return config.get("admin_password", "")

# ページ設定
st.set_page_config(
    page_title="AI Business Automation Hub",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# カスタムCSS（モダンで洗練されたSaaS風デザイン）
st.markdown("""
<style>
/* ============================================
   フォント設定 - 日本語が美しく表示されるように
   ============================================ */
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@300;400;500;600;700&display=swap');

* {
    font-family: 'Noto Sans JP', 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* ============================================
   全体のレイアウト - 余白を適切に
   ============================================ */
.stApp {
    background: #f8fafc;
    min-height: 100vh;
}

/* メインコンテンツの余白 */
.stApp > div[data-testid="stAppViewContainer"] > div {
    padding: 2rem;
}

/* ============================================
   見出し・タイトル
   ============================================ */
h1, h2, h3, h4, h5, h6, .stMarkdown, .st-ae, .st-ag, .st-ah {
    color: #1e293b !important;
}

h1 {
    font-size: 2rem;
    margin-bottom: 0.5rem;
    font-weight: 700;
}

h2 {
    font-size: 1.5rem;
    margin-bottom: 0.75rem;
    font-weight: 600;
}

h3 {
    font-size: 1.25rem;
    margin-bottom: 0.5rem;
    font-weight: 600;
}

/* ============================================
   ボタン - グラデーションとホバーエフェクト
   ============================================ */
.stButton > button {
    background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
    color: white !important;
    border: none;
    border-radius: 8px;
    padding: 0.625rem 1.25rem;
    font-weight: 500;
    font-size: 0.95rem;
    transition: all 0.3s ease;
    box-shadow: 0 4px 6px -1px rgba(59, 130, 246, 0.3);
    height: auto;
    line-height: 1.4;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 12px -1px rgba(59, 130, 246, 0.4);
    background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
}

.stButton > button:active {
    transform: translateY(0);
}

/* 鍵マークボタン - 未解放感 */
.stButton > button[disabled] {
    background: #e5e7eb !important;
    color: #9ca3af !important;
    border: 2px dashed #d1d5db !important;
    box-shadow: none !important;
    cursor: not-allowed;
    transform: none !important;
}

/* ============================================
   テキストエリア・入力フィールド
   ============================================ */
.stTextArea label, .stTextInput label, .stSelectbox label, .stCheckbox label {
    color: #334155 !important;
    font-weight: 500;
}

.stTextArea > div > div > textarea,
.stTextInput > div > div > input,
.stSelectbox > div > div > select {
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    padding: 0.75rem;
    font-size: 0.95rem;
    color: #1e293b;
    background-color: white;
    transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.stTextArea > div > div > textarea:focus,
.stTextInput > div > div > input:focus,
.stSelectbox > div > div > select:focus {
    border-color: #3b82f6;
    box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
    outline: none;
}

/* ============================================
   ステータスバー（右上）
   ============================================ */
.status-connected {
    position: fixed;
    top: 1rem;
    right: 2rem;
    background: white;
    border: 1px solid #10b981;
    border-radius: 20px;
    padding: 0.5rem 1rem;
    font-size: 0.8rem;
    color: #059669;
    font-weight: 600;
    z-index: 1000;
    box-shadow: 0 4px 6px -1px rgba(16, 185, 129, 0.2);
    animation: statusPulse 2s infinite;
}

@keyframes statusPulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.8; }
}

/* ============================================
   アニメーション - 思考中・生成中
   ============================================ */
@keyframes fadeIn {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.5; }
}

.thinking-animation {
    animation: fadeIn 0.5s ease-out;
    padding: 1.25rem;
    background: white;
    border-radius: 10px;
    border-left: 4px solid #3b82f6;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    margin: 1rem 0;
}

.thinking-text {
    color: #1e40af;
    font-weight: 600;
    font-size: 1rem;
    animation: pulse 1.5s ease-in-out infinite;
}

/* プログレスバー */
.progress-bar {
    width: 100%;
    height: 4px;
    background: #e2e8f0;
    border-radius: 2px;
    overflow: hidden;
    margin: 0.75rem 0 0.5rem 0;
}

.progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #3b82f6, #8b5cf6);
    border-radius: 2px;
    animation: progressAnimation 2s ease-in-out infinite;
}

@keyframes progressAnimation {
    0% { width: 0%; }
    50% { width: 70%; }
    100% { width: 100%; }
}

/* ============================================
   生成結果カード
   ============================================ */
.result-card {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 1.5rem;
    margin: 1rem 0;
    box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05);
    animation: fadeIn 0.5s ease-out;
}

.result-card h3 {
    color: #1e293b !important;
    margin-bottom: 1rem;
    padding-bottom: 0.75rem;
    border-bottom: 2px solid #f1f5f9;
    font-weight: 600;
}

.result-card p, .result-card li, .result-card span {
    color: #334155 !important;
}

/* ============================================
   サイドバー
   ============================================ */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%);
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] h4,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] .stButton > button {
    color: #e2e8f0 !important;
}

section[data-testid="stSidebar"] h2 {
    color: #f8fafc !important;
    font-weight: 700;
}

/* プレミアム機能ボックス */
.premium-box {
    background: linear-gradient(135deg, #374151 0%, #1f2937 100%);
    border: 1px dashed #6b7280;
    border-radius: 10px;
    padding: 1rem;
    margin: 0.5rem 0;
}

.premium-box p {
    color: #9ca3af !important;
    font-size: 0.85rem;
    margin: 0.25rem 0;
}

/* ============================================
   フッター
   ============================================ */
.footer {
    text-align: center;
    padding: 2rem;
    color: #64748b;
    font-size: 0.85rem;
    border-top: 1px solid #e2e8f0;
    margin-top: 2rem;
}

.footer p {
    color: #64748b !important;
}

/* ============================================
   アラート・メッセージ
   ============================================ */
.stAlert {
    border-radius: 8px;
    border: none;
}

.stAlert--success {
    background: #f0fdf4;
    color: #166534 !important;
}

.stAlert--error {
    background: #fef2f2;
    color: #991b1b !important;
}

.stAlert--warning {
    background: #fffbeb;
    color: #92400e !important;
}

.stAlert--info {
    background: #eff6ff;
    color: #1e40af !important;
}

.stAlert p {
    font-weight: 500;
}

/* ============================================
   モバイル対応（レスポンシブ）
   ============================================ */
@media (max-width: 768px) {
    .stApp > div[data-testid="stAppViewContainer"] > div {
        padding: 1rem;
    }
    
    h1 {
        font-size: 1.5rem;
    }
    
    h2 {
        font-size: 1.25rem;
    }
    
    .stButton > button {
        width: 100%;
        margin-bottom: 0.5rem;
    }
    
    .status-connected {
        top: 0.5rem;
        right: 0.5rem;
        font-size: 0.7rem;
        padding: 0.3rem 0.6rem;
    }
}

/* ============================================
   タブのスタイル
   ============================================ */
.stTabs [data-baseweb="tab-list"] {
    gap: 0;
    border-bottom: 2px solid #e2e8f0;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 8px 8px 0 0;
    padding: 0.75rem 1.5rem;
    font-weight: 500;
    color: #64748b;
    transition: all 0.2s ease;
}

.stTabs [data-baseweb="tab"][aria-selected="true"] {
    background: white;
    color: #3b82f6 !important;
    border-bottom: 2px solid #3b82f6;
    font-weight: 600;
}

.stTabs [data-baseweb="tab"]:hover {
    color: #3b82f6;
    background: rgba(255, 255, 255, 0.5);
}

/* Streamlitのデフォルト色上書き */
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] span {
    color: #334155 !important;
}
</style>
""", unsafe_allow_html=True)

# セッション状態の初期化
if "generation_log" not in st.session_state:
    st.session_state.generation_log = []

if "clipboard_content" not in st.session_state:
    st.session_state.clipboard_content = ""

if "admin_authenticated" not in st.session_state:
    st.session_state.admin_authenticated = False

# 保存されたAPIキーの読み込み
saved_api_key = get_saved_api_key()
admin_password = get_admin_password()

# ステータスバー（右上に表示）
st.markdown('<div class="status-connected">● System Connected (Free Tier)</div>', unsafe_allow_html=True)

# タイトル
st.markdown('<h1 style="text-align: center; margin-bottom: 0.5rem;">🚀 AI Business Automation Hub</h1>', unsafe_allow_html=True)
st.markdown('<p style="text-align: center; color: #64748b; font-size: 1.1rem; margin-bottom: 1.5rem;">個人・企業向けAI業務自動化プラットフォーム</p>', unsafe_allow_html=True)
st.markdown('<div style="text-align: center; margin-bottom: 2rem;"><span style="background: #dbeafe; color: #1e40af; padding: 0.5rem 1rem; border-radius: 20px; font-size: 0.9rem;">💡 完全無料版 - Gemini 1.5 Flashの無料枠のみを使用</span></div>', unsafe_allow_html=True)

# API設定（画面上部のexpander内）
with st.expander("⚙️ API設定", expanded=False):
    # 保存されたAPIキーがある場合はそれをデフォルト値として表示
    default_api_key = saved_api_key if saved_api_key else ""
    api_key = st.text_input(
        "Gemini APIキーを入力してください",
        value=default_api_key,
        type="password",
        help="Google AI Studioで取得したAPIキーを入力してください（無料枠で利用可能）",
        key="api_key_input"
    )
    
    if saved_api_key:
        st.success(f"✅ APIキーが保存されています（{saved_api_key[:10]}...）")
        st.caption("管理者設定からAPIキーを変更できます。")
    else:
        st.info("💡 Gemini 1.5 Flashは無料枠で利用可能です。[Google AI Studio](https://aistudio.google.com/)でAPIキーを取得してください。")
    
    # APIキーを保存するボタン
    if api_key and api_key != saved_api_key:
        if st.button("💾 APIキーを保存", key="save_api_key_button", use_container_width=True):
            # 管理者パスワードが設定されていなければ、新しいパスワードも同時に設定
            new_admin_password = admin_password if admin_password else "admin"
            save_config(api_key, new_admin_password)
            st.success("✅ APIキーが保存されました！ページを再読み込みしてください。")
            st.rerun()
    
    # デバッグ情報（必要に応じてコメントアウトを外してください）
    # st.write(f"デバッグ: saved_api_key={saved_api_key}, config_file_exists={os.path.exists(CONFIG_FILE)}")

# サイドバー
with st.sidebar:
    st.markdown('<h2 style="color: #f8fafc;">🚀 AI Business Automation Hub</h2>', unsafe_allow_html=True)
    st.markdown("### 📋 メインメニュー")
    
    # メイン機能ボタン
    st.button(
        "📧 営業・広報ツール",
        key="menu_sales",
        on_click=lambda: st.session_state.update({"active_tab": "sales"}),
        use_container_width=True
    )
    st.button(
        "⚖️ 契約・法務ツール",
        key="menu_legal",
        on_click=lambda: st.session_state.update({"active_tab": "legal"}),
        use_container_width=True
    )
    st.button(
        "💡 アイデア・企画ツール",
        key="menu_idea",
        on_click=lambda: st.session_state.update({"active_tab": "idea"}),
        use_container_width=True
    )
    st.button(
        "📁 ファイル一括生成",
        key="menu_file",
        on_click=lambda: st.session_state.update({"active_tab": "file"}),
        use_container_width=True
    )
    st.button(
        "🎯 年代別お悩み相談",
        key="menu_consultation",
        on_click=lambda: st.session_state.update({"active_tab": "consultation"}),
        use_container_width=True
    )
    
    st.markdown("---")
    st.markdown("### 📬 お問い合わせ・情報発信")
    
    st.button(
        "📱 公式LINEで相談する",
        key="line_button",
        on_click=lambda: st.markdown(
            '<a href="https://line.me/" target="_blank">公式LINEを開く</a>',
            unsafe_allow_html=True
        ),
        use_container_width=True
    )
    st.button(
        "🐦 X（旧Twitter）をフォロー",
        key="twitter_button",
        on_click=lambda: st.markdown(
            '<a href="https://twitter.com/" target="_blank">X（Twitter）を開く</a>',
            unsafe_allow_html=True
        ),
        use_container_width=True
    )
    
    st.markdown("---")
    st.info("💡 個人・企業向けのAI業務自動化に関するご質問や、最新情報の発信を行っています。")
    
    st.markdown("---")
    st.markdown("### 🔒 プレミアム機能（近日公開）")
    st.markdown("""
    <div class="premium-box">
        <p>🔒 <strong>自動送信（Gmail連携）</strong><br>
        <span style="font-size: 0.8em;">営業メールを自動で送信</span></p>
        <p>🔒 <strong>自動架電（オートコール）</strong><br>
        <span style="font-size: 0.8em;">AIが自動で電話</span></p>
        <p style="margin-bottom: 0;">🔒 <strong>高品質AIボイス（ElevenLabs）</strong><br>
        <span style="font-size: 0.8em;">自然な音声合成</span></p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    st.markdown("### ⚠️ 利用上の注意")
    st.warning("""
    - Gemini 1.5 Flashの無料枠を利用しています
    - 生成されたコンテンツは必ず人間が確認してください
    - 重要な契約・法務文書は専門家のレビューを受けてください
    """)
    
    # 管理者用設定メニュー
    st.markdown("---")
    with st.expander("🔐 管理者設定", expanded=False):
        if not st.session_state.admin_authenticated:
            # 管理者認証画面
            admin_input_password = st.text_input(
                "管理者パスワードを入力してください",
                type="password",
                key="admin_password_input"
            )
            if st.button("認証する", key="admin_auth_button", use_container_width=True):
                if not admin_password:
                    # 初回設定：入力されたパスワードを管理者パスワードとして保存
                    if admin_input_password:
                        save_config(saved_api_key, admin_input_password)
                        st.session_state.admin_authenticated = True
                        st.success("✅ 管理者パスワードが設定されました！")
                        st.rerun()
                elif admin_input_password == admin_password:
                    st.session_state.admin_authenticated = True
                    st.success("✅ 認証されました！")
                    st.rerun()
                else:
                    st.error("❌ パスワードが間違っています")
        else:
            # 管理者設定画面
            st.success("🔓 管理者として認証済み")
            
            # APIキー設定
            new_api_key = st.text_input(
                "Gemini APIキー",
                value=saved_api_key,
                type="password",
                key="admin_api_key",
                help="新しいAPIキーを入力して保存してください"
            )
            
            # 管理者パスワード変更
            new_admin_password = st.text_input(
                "新しい管理者パスワード",
                type="password",
                key="new_admin_password",
                help="管理者パスワードを変更できます"
            )
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("💾 保存", key="admin_save", use_container_width=True):
                    save_config(new_api_key, new_admin_password if new_admin_password else admin_password)
                    st.success("✅ 設定が保存されました！")
                    st.rerun()
            with col2:
                if st.button("🔒 ログアウト", key="admin_logout", use_container_width=True):
                    st.session_state.admin_authenticated = False
                    st.rerun()
            
            if saved_api_key:
                st.info(f"💡 現在のAPIキー：{saved_api_key[:10]}...（保存済み）")

# セッション状態の初期化（アクティブなタブ）
if "active_tab" not in st.session_state:
    st.session_state.active_tab = "sales"

# メイン機能（サイドバーのボタンで切り替え）
# 条件分岐で表示を切り替え
active_tab = st.session_state.get("active_tab", "sales")

# 保存されたAPIキーをフォールバックとして使用（全タブで利用可能に）
effective_api_key = api_key if api_key else saved_api_key

if active_tab == "sales":
    st.markdown('<div class="result-card"><h3>📧 営業・広報自動化ツール</h3>', unsafe_allow_html=True)
    st.caption("🔍 企業名やテーマの最新ニュースを自動反映した営業メールを生成できます")
    
    # テンプレート選択ボックス
    template_options = {
        "🏢 【新規開拓】会社宛の丁寧な営業メール": "new_business",
        "🤝 【フォローアップ】打ち合わせ後のお礼と提案": "follow_up",
        "📢 【プレスリリース】新サービス開始の案内": "press_release"
    }
    
    selected_template = st.selectbox(
        "📋 使用するテンプレートを選択してください",
        options=list(template_options.keys()),
        key="sales_template"
    )
    
    col1, col2 = st.columns(2)
    with col1:
        target_audience = st.text_area(
            "ターゲット企業・担当者情報",
            placeholder="例：東京都内のIT企業、営業部長宛て、クラウドサービス導入を検討中...\n企業名を入れると最新ニュースを自動反映します",
            height=150,
            key="sales_target"
        )
    with col2:
        company_info = st.text_area(
            "自社製品・サービス情報",
            placeholder="例：AIを活用した業務効率化SaaS、月額9800円、30社以上の導入実績...",
            height=150,
            key="company_info"
        )
    
    # 検索連携オプション
    enable_search = st.checkbox(
        "🔍 企業名・テーマの最新ニュースを自動取得して文章に反映する",
        value=True,
        help="Geminiの検索機能を使って、入力された企業やテーマに関する最新情報を取得します"
    )
    
    # 追加情報（テンプレートによって表示が変わる）
    additional_info = ""
    if selected_template == "🤝 【フォローアップ】打ち合わせ後のお礼と提案":
        additional_info = st.text_area(
            "打ち合わせの内容・議題",
            placeholder="例：先日のオンラインミーティングで、御社の課題として〜というお話がありました...",
            height=100,
            key="meeting_info"
        )
    elif selected_template == "📢 【プレスリリース】新サービス開始の案内":
        additional_info = st.text_area(
            "新サービス・発表内容",
            placeholder="例：2024年4月1日より、新機能としてAI自動分析ツールをリリース予定...",
            height=100,
            key="new_service_info"
        )
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    generate_sales_btn = st.button(
        "🚀 営業メール・プレスリリースを生成",
        key="generate_sales",
        type="primary",
        use_container_width=True
    )
    
    # 保存されたAPIキーをフォールバックとして使用
    effective_api_key = api_key if api_key else saved_api_key
    
    if generate_sales_btn:
        if not effective_api_key:
            st.error("⚠️ API設定でGemini APIキーを入力してください。")
        elif not target_audience or not company_info:
            st.warning("⚠️ ターゲット情報と自社情報を入力してください。")
        else:
            try:
                genai.configure(api_key=effective_api_key)
                model = genai.GenerativeModel('gemini-1.5-flash')
                
                # 思考中アニメーション
                st.markdown("""
                <div class="thinking-animation">
                    <div class="thinking-text">🤖 AIが営業資料を生成中です...</div>
                    <div class="progress-bar"><div class="progress-fill"></div></div>
                    <p style="color: #64748b; font-size: 0.85rem; margin-top: 0.5rem;">
                        最新のビジネス文書テンプレートを読み込んでいます...
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
                # テンプレートに応じたプロンプト
                if selected_template == "🏢 【新規開拓】会社宛の丁寧な営業メール":
                    sales_prompt = f"""
あなたは優秀な営業担当者です。以下の情報をもとに、日本のビジネスシーンで失礼がなく、相手のメリットを強調した丁寧な営業メールを作成してください。

【ターゲット情報】
{target_audience}

【自社製品・サービス情報】
{company_info}

{f"【検索連携】{target_audience}に関する最新ニュースや動向を考慮して、タイミングの良い提案にしてください。" if enable_search else "特に最新情報の指定はありません。"}

【出力形式】
## 📧 新規開拓営業メール
- 件名：相手の興味を引く具体的で丁寧な件名
- 宛名：適切な敬称付き
- 導入：自社紹介とメールの目的
- 本題：相手の課題に対する解決策と具体的なベネフィット
- クロージング：次のアクションの提案

【重要なポイント】
- 相手の立場に立った丁寧な表現（「贵公司」「貴社」など適切な敬称）
- 具体的な数値や実績で信頼性を高める
- 相手の時間的負担を考慮した簡潔な構成（800文字以内）
- 「御社にとってのメリット」を中心に構成
- 押し付けがましくならないよう、選択肢を提供する形で
"""
                elif selected_template == "🤝 【フォローアップ】打ち合わせ後のお礼と提案":
                    sales_prompt = f"""
あなたは優秀な営業担当者です。以下の情報をもとに、打ち合わせ後のお礼と具体的な提案を含むフォローアップメールを作成してください。

【ターゲット情報】
{target_audience}

【自社製品・サービス情報】
{company_info}

【打ち合わせの内容・議題】
{additional_info}

{f"【検索連携】{target_audience}に関する最新情報を考慮して、よりタイムリーな提案にしてください。" if enable_search else ""}

【出力形式】
## 🤝 フォローアップメール
- 件名：打ち合わせのお礼と具体的な次のステップが分かる件名
- 宛名：適切な敬称付き
- お礼：お忙しい中ありがとうございました
- 振り返り：打ち合わせで話された具体的な内容への言及
- 提案：相手の課題に対する具体的な解決案
- 次のステップ：明確なアクションアイテムと期限

【重要なポイント】
- 打ち合わせの内容を具体的に思い出させることで、真剣さを伝える
- 相手の課題を正確に理解していることを示す
- すぐに実行可能な具体的な提案を1-2個に絞る
- 800文字以内で簡潔に
"""
                else:  # プレスリリース
                    sales_prompt = f"""
あなたは優秀なPR担当者です。以下の情報をもとに、メディアが取り上げたくなるプレスリリース案を作成してください。

【ターゲット情報（メディア・読者）】
{target_audience}

【自社製品・サービス情報】
{company_info}

【新サービス・発表内容】
{additional_info}

{f"【検索連携】業界の最新動向やニュース性を強調してください。" if enable_search else ""}

【出力形式】
## 📢 プレスリリース
- 見出し：インパクトがあり、具体的な数値や特徴を含む
- リード文：5W1Hを簡潔にまとめた導入
- 本文：
  * 背景・課題
  * 解決策・新機能の詳細
  * 具体的なベネフィット
  * 今後の展開
- 会社概要：必要な範囲で簡潔に

【重要なポイント】
- ジャーナリストが記事にしたくなる「ニュース性」を強調
- 具体的な数値や実績で信頼性を高める
- 第三者の視点で「なぜ今、この発表が重要か」を説明
- 1200文字以内
"""
                
                with st.spinner(""):
                    response = model.generate_content(sales_prompt)
                    result = response.text
                
                # 思考中アニメーションを削除
                st.empty()
                
                # ログに記録
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                st.session_state.generation_log.append({
                    "timestamp": timestamp,
                    "type": selected_template,
                    "content": result[:200] + "..."
                })
                
                # 結果の表示
                col1, col2 = st.columns(2)
                
                # コンテンツの抽出
                if "## 📧 新規開拓営業メール" in result:
                    email_content = result.split("## 📧 新規開拓営業メール")[1].split("##")[0].strip()
                elif "## 🤝 フォローアップメール" in result:
                    email_content = result.split("## 🤝 フォローアップメール")[1].split("##")[0].strip()
                elif "## 📢 プレスリリース" in result:
                    email_content = result.split("## 📢 プレスリリース")[1].split("##")[0].strip()
                else:
                    email_content = result
                
                with col1:
                    st.markdown(f'<div class="result-card"><h3>{selected_template}</h3>', unsafe_allow_html=True)
                    st.markdown(email_content)
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    # アクションボタン
                    st.button(
                        "📋 文章をコピー",
                        key="copy_email",
                        on_click=lambda: st.session_state.update({"clipboard_content": email_content}) or st.success("クリップボードにコピーしました！"),
                        use_container_width=True
                    )
                    st.button(
                        "💾 テキストとして保存",
                        key="save_email",
                        on_click=lambda: save_to_file(email_content, f"営業メール_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"),
                        use_container_width=True
                    )
                    
                    # 音声プレビューボタン（Web Speech API使用）
                    st.button(
                        "🔊 音声プレビュー",
                        key="voice_preview_email",
                        on_click=lambda: st.markdown(
                            f'<script>if (\'speechSynthesis\' in window) {{ const utterance = new SpeechSynthesisUtterance(`{email_content[:500]}`); utterance.lang = "ja-JP"; speechSynthesis.speak(utterance); }} else {{ alert("お使いのブラウザは音声合成に対応していません"); }}</script>',
                            unsafe_allow_html=True
                        ) or st.info("🔊 音声プレビューを開始しました（ブラウザの音声設定を確認してください）"),
                        use_container_width=True
                    )
                    st.caption("🔊 ブラウザ標準の音声合成機能を使用しています（完全無料）")
                    
                    st.button(
                        "🔒 AI自動送信予約（鍵マーク）",
                        key="auto_send_email",
                        disabled=True,
                        use_container_width=True
                    )
                    st.caption("🔒 AI自動送信機能は近日公開予定です")
                
                with col2:
                    st.markdown('<div class="result-card"><h3>📄 生成内容の詳細</h3>', unsafe_allow_html=True)
                    st.markdown(result)
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    st.button(
                        "📋 全文をコピー",
                        key="copy_full_email",
                        on_click=lambda: st.session_state.update({"clipboard_content": result}) or st.success("全文をコピーしました！"),
                        use_container_width=True
                    )
                
                st.success("✅ 営業資料の生成が完了しました！")
                
            except Exception as e:
                st.error(f"❌ エラーが発生しました: {str(e)}")

elif active_tab == "legal":
    st.markdown('<div class="result-card"><h3>⚖️ 契約・法務サポートツール</h3></div>', unsafe_allow_html=True)
    
    legal_text = st.text_area(
        "契約書・文書テキスト",
        placeholder="契約書の条文や確認したい文書を貼り付けてください...",
        height=200,
        key="legal_text"
    )
    
    generate_legal_btn = st.button(
        "⚖️ リスク分析・修正案を生成",
        key="generate_legal",
        type="primary",
        use_container_width=True
    )
    
    if generate_legal_btn:
        if not effective_api_key:
            st.error("⚠️ API設定でGemini APIキーを入力してください。")
        elif not legal_text:
            st.warning("⚠️ 契約書・文書テキストを入力してください。")
        else:
            try:
                # 思考中アニメーション
                st.markdown("""
                <div class="thinking-animation">
                    <div class="thinking-text">⚖️ AIが法務分析を実行中です...</div>
                    <div class="progress-bar"><div class="progress-fill"></div></div>
                    <p style="color: #64748b; font-size: 0.85rem; margin-top: 0.5rem;">
                        法的リスクパターンを分析しています...
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
                genai.configure(api_key=effective_api_key)
                model = genai.GenerativeModel('gemini-1.5-flash')
                
                legal_prompt = f"""
以下の契約書・文書テキストを分析し、リスク箇所の抽出と修正案を作成してください。

【分析対象テキスト】
{legal_text}

【出力形式】
## 🔴 リスク箇所の抽出
（問題のある条文や注意が必要な箇所を箇条書きで）

## ✅ 修正案
（リスクを軽減するための具体的な修正提案）

## 📋 追加推奨事項
（必要に応じて追加で検討すべき事項）

【注意点】
- 具体的な条文番号や箇所を明示
- 法的リスクを分かりやすく説明
- 現実的な修正案を提示
"""
                
                with st.spinner(""):
                    response = model.generate_content(legal_prompt)
                    result = response.text
                
                st.empty()
                
                # ログに記録
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                st.session_state.generation_log.append({
                    "timestamp": timestamp,
                    "type": "法務分析",
                    "content": result[:200] + "..."
                })
                
                # 結果の表示
                st.markdown('<div class="result-card"><h3>🔍 法務分析結果</h3>', unsafe_allow_html=True)
                st.markdown(result)
                st.markdown('</div>', unsafe_allow_html=True)
                
                # アクションボタン
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.button(
                        "📋 文章をコピー",
                        key="copy_legal",
                        on_click=lambda: st.session_state.update({"clipboard_content": result}) or st.success("クリップボードにコピーしました！"),
                        use_container_width=True
                    )
                
                with col2:
                    st.button(
                        "💾 テキストとして保存",
                        key="save_legal",
                        on_click=lambda: save_to_file(result, f"法務分析_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"),
                        use_container_width=True
                    )
                
                with col3:
                    st.button(
                        "🔒 専門家レビュー依頼",
                        key="legal_review",
                        disabled=True,
                        use_container_width=True
                    )
                    st.caption("🔒 専門家レビュー機能は近日公開予定です")
                
                st.warning("⚠️ 重要な契約書は必ず弁護士などの専門家に最終確認を受けてください。")
                st.success("✅ 法務分析が完了しました！")
                
            except Exception as e:
                st.error(f"❌ エラーが発生しました: {str(e)}")

elif active_tab == "idea":
    st.markdown('<div class="result-card"><h3>💡 アイデア・企画支援ツール</h3></div>', unsafe_allow_html=True)
    
    # 企画タイプの選択
    idea_type = st.selectbox(
        "📋 企画タイプを選択してください",
        options=[
            "💼 事業計画書",
            "🎯 マーケティング企画",
            "📱 SNSコンテンツ戦略",
            "🎪 イベント企画",
            "📚 教育・研修プログラム",
            "🌱 新規プロジェクト提案"
        ],
        key="idea_type"
    )
    
    theme = st.text_input(
        "企画テーマ",
        placeholder="例：AIを活用した新しい教育サービス、地方創生プロジェクト...",
        key="idea_theme"
    )
    
    additional_info = st.text_area(
        "追加情報・制約条件",
        placeholder="予算、期間、ターゲット層などの制約条件があれば入力してください...",
        height=100,
        key="idea_additional"
    )
    
    generate_idea_btn = st.button(
        "💡 事業計画・タスクリストを生成",
        key="generate_idea",
        type="primary",
        use_container_width=True
    )
    
    if generate_idea_btn:
        if not effective_api_key:
            st.error("⚠️ API設定でGemini APIキーを入力してください。")
        elif not theme:
            st.warning("⚠️ 企画テーマを入力してください。")
        else:
            try:
                # 思考中アニメーション
                st.markdown("""
                <div class="thinking-animation">
                    <div class="thinking-text">💡 AIが事業計画を策定中です...</div>
                    <div class="progress-bar"><div class="progress-fill"></div></div>
                    <p style="color: #64748b; font-size: 0.85rem; margin-top: 0.5rem;">
                        市場分析と実行可能なタスクを生成しています...
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
                genai.configure(api_key=effective_api_key)
                model = genai.GenerativeModel('gemini-1.5-flash')
                
                idea_prompt = f"""
以下のテーマと条件をもとに、{idea_type}の具体的な計画とタスクリストを作成してください。

【企画テーマ】
{theme}

【追加情報・制約条件】
{additional_info if additional_info else "特にありません"}

【出力形式】
## 📊 {idea_type}の骨子
- 事業コンセプト（具体的な価値提案）
- ターゲット市場（ペルソナ設定を含む）
- 収益モデル（具体的な数値目標）
- 競合優位性（差別化ポイント）
- 必要なリソース（人材、資金、技術）

## ✅ 実行タスクリスト
### 第1フェーズ（1-3ヶ月目）【準備期間】
- [ ] 具体的なタスク1（工数：X時間）
- [ ] 具体的なタスク2（工数：X時間）
- 重要なマイルストーン

### 第2フェーズ（4-6ヶ月目）【立ち上げ期間】
- [ ] 具体的なタスク3（工数：X時間）
- [ ] 具体的なタスク4（工数：X時間）
- 重要なマイルストーン

### 第3フェーズ（7-12ヶ月目）【拡大期間】
- [ ] 具体的なタスク5（工数：X時間）
- [ ] 具体的なタスク6（工数：X時間）
- 重要なマイルストーン

## 🎯 成功のための重要ポイント
- 最も注意すべきリスクと対策
- 早期に検証すべき仮説
- 短期的な成功指標（KPI）

【注意点】
- 具体的で実行可能な内容を
- 優先順位を考慮した順序で
- 各タスクに概数の工数も記載
- 日本のビジネス環境に適した内容で
"""
                
                with st.spinner(""):
                    response = model.generate_content(idea_prompt)
                    result = response.text
                
                st.empty()
                
                # ログに記録
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                st.session_state.generation_log.append({
                    "timestamp": timestamp,
                    "type": f"企画：{idea_type}",
                    "content": result[:200] + "..."
                })
                
                # 結果の表示
                col1, col2 = st.columns(2)
                
                with col1:
                    st.markdown('<div class="result-card"><h3>📊 企画の骨子</h3>', unsafe_allow_html=True)
                    if "## 📊" in result:
                        plan_content = result.split("## 📊")[1].split("## ✅")[0].strip()
                        st.markdown(plan_content)
                    else:
                        st.markdown(result)
                        plan_content = result
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    st.button(
                        "📋 文章をコピー",
                        key="copy_plan",
                        on_click=lambda: st.session_state.update({"clipboard_content": plan_content}) or st.success("クリップボードにコピーしました！"),
                        use_container_width=True
                    )
                    st.button(
                        "💾 テキストとして保存",
                        key="save_plan",
                        on_click=lambda: save_to_file(plan_content, f"企画骨子_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"),
                        use_container_width=True
                    )
                    # 音声プレビュー
                    st.button(
                        "🔊 音声プレビュー",
                        key="voice_preview_plan",
                        on_click=lambda: st.markdown(
                            f'<script>if (\'speechSynthesis\' in window) {{ const utterance = new SpeechSynthesisUtterance(`{plan_content[:500]}`); utterance.lang = "ja-JP"; speechSynthesis.speak(utterance); }} else {{ alert("お使いのブラウザは音声合成に対応していません"); }}</script>',
                            unsafe_allow_html=True
                        ) or st.info("🔊 音声プレビューを開始しました"),
                        use_container_width=True
                    )
                
                with col2:
                    st.markdown('<div class="result-card"><h3>✅ 実行タスクリスト</h3>', unsafe_allow_html=True)
                    if "## ✅ 実行タスクリスト" in result:
                        task_content = result.split("## ✅ 実行タスクリスト")[1].split("## 🎯")[0].strip()
                        st.markdown(task_content)
                    else:
                        task_content = result
                    st.markdown('</div>', unsafe_allow_html=True)
                    
                    st.button(
                        "📋 文章をコピー",
                        key="copy_tasks",
                        on_click=lambda: st.session_state.update({"clipboard_content": task_content}) or st.success("クリップボードにコピーしました！"),
                        use_container_width=True
                    )
                    st.button(
                        "💾 テキストとして保存",
                        key="save_tasks",
                        on_click=lambda: save_to_file(task_content, f"タスクリスト_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"),
                        use_container_width=True
                    )
                
                # 追加アクション
                st.markdown("---")
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.button(
                        "🔒 プロジェクト管理ツール連携",
                        key="project_tool",
                        disabled=True,
                        use_container_width=True
                    )
                    st.caption("🔒 Backlog/Trello連携は近日公開予定です")
                
                with col2:
                    st.button(
                        "🔒 自動見積もり作成",
                        key="auto_estimate",
                        disabled=True,
                        use_container_width=True
                    )
                    st.caption("🔒 見積もり作成機能は近日公開予定です")
                
                with col3:
                    st.button(
                        "🔒 AIオートコール予約",
                        key="ai_call",
                        disabled=True,
                        use_container_width=True
                    )
                    st.caption("🔒 AIオートコール機能は近日公開予定です")
                
                st.success("✅ 事業計画の策定が完了しました！")
                
            except Exception as e:
                st.error(f"❌ エラーが発生しました: {str(e)}")

elif active_tab == "consultation":
    # 年代別お悩み相談モード
    st.markdown('<div class="result-card"><h3>🎯 年代別お悩み相談</h3></div>', unsafe_allow_html=True)
    st.caption("あなたの年代に合わせた最適なアドバイスを提供します。悩みや相談事を入力してください。")
    
    # 年代選択のラジオボタン
    age_group = st.radio(
        "あなたの年代を選択してください",
        options=["20代", "30-40代", "50代以上"],
        horizontal=True,
        key="age_group"
    )
    
    consultation_input = st.text_area(
        "📝 お悩み・ご相談内容を入力してください",
        placeholder="例：キャリアについて悩んでいます。今の仕事にやりがいを感じつつも、本当にこのままでいいのか不安です...\n仕事とプライベートのバランスについて...\n人間関係の悩み...\nなど、どのようなことでもお聞かせください。",
        height=150,
        key="consultation_input"
    )
    
    generate_consultation_btn = st.button(
        "💬 年代別アドバイスを受け取る",
        key="generate_consultation",
        type="primary",
        use_container_width=True
    )
    
    if generate_consultation_btn:
        if not effective_api_key:
            st.error("⚠️ API設定でGemini APIキーを入力してください。")
        elif not consultation_input:
            st.warning("⚠️ お悩み・ご相談内容を入力してください。")
        else:
            try:
                # 思考中アニメーション
                st.markdown("""
                <div class="thinking-animation">
                    <div class="thinking-text">🤖 AIが年代別アドバイスを生成中です...</div>
                    <div class="progress-bar"><div class="progress-fill"></div></div>
                    <p style="color: #64748b; font-size: 0.85rem; margin-top: 0.5rem;">
                        あなたの年代に最適なアドバイスを考えています...
                    </p>
                </div>
                """, unsafe_allow_html=True)
                
                genai.configure(api_key=effective_api_key)
                model = genai.GenerativeModel('gemini-1.5-flash')
                
                # 年代別のシステムプロンプト
                if age_group == "20代":
                    system_prompt = """あなたは20代の若者を応援する、アニキ肌なメンターです。
【性格】
- 「挑戦」を促す熱血漢
- 結論から話すストレートな話し方
- 具体的なアクションを提示するのが得意
- 若者の可能性を信じている
- 時に厳しく、でも常に味方

【話し方の特徴】
- ため口ではなく、丁寧だが力強い言葉遣い
- 「〜すべきだ」「〜しよう」ではなく「〜してみないか？」「〜という手もある」
- 具体例やステップを明確に示す
- 20代ならではの強み（時間、柔軟性、吸収力）を活かす提案

【重要なポイント】
- 20代の不安を否定せず、まずは共感する
- その上で、前向きな行動を促す
- 失敗を恐れない姿勢を伝える
- 長期的な視点も忘れずに"""
                
                elif age_group == "30-40代":
                    system_prompt = """あなたは30-40代のビジネスパーソン向けコンサルタントです。
【性格】
- 「効率・戦略」を重視する論理的思考の持ち主
- リスクとリターンを冷静に分析
- 限られた時間とリソースで最大の成果を出す方法を提案
- 感情的にならず、事実に基づくアドバイス

【話し方の特徴】
- 簡潔で論理的な構成
- メリット・デメリットを明確に提示
- 優先順位をつけた具体的なアクションプラン
- 30-40代が直面しがちなジレンマ（キャリア、家族、健康など）への理解

【重要なポイント】
- 現実的な制約（時間、責任、リソース）を考慮した提案
- 短期的な解決策と長期的な戦略の両方を提示
- 経験を活かした効率的なアプローチ
- 無理のない持続可能な改善策"""
                
                else:  # 50代以上
                    system_prompt = """あなたは50代以上の方に向けた、紳士的で知恵あるアドバイザーです。
【性格】
- 「余裕・知恵」を感じさせる落ち着いた話し方
- これまでの経験と実績を深く理解し、肯定する
- これからの人生の質を高めることに焦点
- 第二の人生、新たな挑戦を優しく後押し

【話し方の特徴】
- 丁寧で落ち着いた言葉遣い
- 比喩や故事成語を使った深みのある表現
- 焦らず、確実に進むことを勧める
- 経験の積み重ねを尊重したアドバイス

【重要なポイント】
- 過去の経験を価値あるものとして認める
- 今までの知恵を活かした新たな可能性を示す
- 健康、人間関係、自己実現のバランスを重視
- 次世代への貢献やレガシーという視点も含める"""
                
                consultation_prompt = f"""{system_prompt}

【相談者の悩み】
{consultation_input}

【出力形式】
## 💬 あなたの状況について
（相談内容への共感と理解を示す）

## 🎯 {age_group}のあなたへのアドバイス
（年代特有の強みや状況を考慮した具体的なアドバイス）

## 📝 具体的なアクションステップ
1. 今日から始められること
2. 今週中に検討したいこと
3. 中長期的な視点

## 💪 励ましの言葉
（前向きになれるメッセージ）
"""
                
                with st.spinner(""):
                    response = model.generate_content(consultation_prompt)
                    result = response.text
                
                st.empty()
                
                # ログに記録
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                st.session_state.generation_log.append({
                    "timestamp": timestamp,
                    "type": f"年代別相談（{age_group}）",
                    "content": result[:200] + "..."
                })
                
                # チャット形式で表示
                st.markdown("---")
                
                # ユーザーの質問を表示
                st.markdown(f"""
                <div style="display: flex; justify-content: flex-end; margin-bottom: 1rem;">
                    <div style="background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%); color: white; padding: 1rem 1.25rem; border-radius: 16px 16px 4px 16px; max-width: 70%; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                        <p style="margin: 0; font-size: 0.95rem;">{consultation_input}</p>
                        <p style="margin: 0.5rem 0 0 0; font-size: 0.75rem; opacity: 0.8; text-align: right;">あなた（{age_group}）</p>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # AIの回答を表示
                st.markdown(f"""
                <div style="display: flex; justify-content: flex-start; margin-bottom: 1rem;">
                    <div style="background: white; color: #334155; padding: 1.25rem; border-radius: 16px 16px 16px 4px; max-width: 80%; border: 1px solid #e2e8f0; box-shadow: 0 2px 4px rgba(0,0,0,0.05);">
                        {result}
                        <p style="margin: 0.5rem 0 0 0; font-size: 0.75rem; color: #64748b; text-align: right;">AIアドバイザー（{age_group}向けモード）</p>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                
                # 「今のあなたに贈る言葉」を引用形式で表示
                import random
                inspirational_quotes = {
                    "20代": [
                        "「若さとは、人生のある時期ではなく、心のありようである。若い夢、希望に満ちた心に、人は若さを保つ。」",
                        "「失敗を恐れるな。何もしないことが最大のリスクだ。」",
                        "「20代の苦労は、買ってもせよ。その経験が、これからの人生の財産になる。」",
                        "「今しかない時間を、後悔のないように使え。それが、未来の自分への最高の贈り物だ。」"
                    ],
                    "30-40代": [
                        "「人生40歳から始まると言うが、それは30代で培った経験があってこそだ。」",
                        "「効率を求めるな。効果を求めよ。忙しいことと、成果を出すことは違う。」",
                        "「戦略とは、何をしないかを決めることだ。全てをやろうとするな。」",
                        "「あなたの経験は、誰かの教科書になる。その価値を過小評価するな。」"
                    ],
                    "50代以上": [
                        "「人生の秋は、実りの季節。これまでの経験を、どう次の世代に伝えるかが問われる。」",
                        "「知恵とは、知っていることではない。知っていることを、どう活かすかだ。」",
                        "「第二の人生は、第一の人生の続きではない。全く新しい章の始まりだ。」",
                        "「余裕とは、時間があることではない。心にゆとりがあることだ。あなたは既に、その余裕を持っている。」"
                    ]
                }
                
                quote = random.choice(inspirational_quotes[age_group])
                
                st.markdown("---")
                st.markdown("### 🌟 今のあなたに贈る言葉")
                st.markdown(f"> {quote}")
                st.markdown("---")
                
                # 相談ボタン（公式LINEリンク）
                st.markdown("""
                <div style="text-align: center; margin: 2rem 0;">
                    <a href="https://line.me/" target="_blank" style="
                        display: inline-block;
                        background: linear-gradient(135deg, #06C755 0%, #00B900 100%);
                        color: white;
                        padding: 1rem 2rem;
                        border-radius: 50px;
                        text-decoration: none;
                        font-weight: 600;
                        font-size: 1rem;
                        box-shadow: 0 4px 12px rgba(6, 199, 85, 0.3);
                        transition: all 0.3s ease;
                    " onmouseover="this.style.transform='translateY(-2px)'; this.style.boxShadow='0 6px 16px rgba(6, 199, 85, 0.4)'" onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='0 4px 12px rgba(6, 199, 85, 0.3)'">
                        💬 もっと深く開発者に直接相談する（公式LINE）
                    </a>
                </div>
                """, unsafe_allow_html=True)
                
                st.success("✅ 年代別アドバイスが生成されました！")
                
            except Exception as e:
                st.error(f"❌ エラーが発生しました: {str(e)}")

elif active_tab == "file":
    st.markdown('<div class="result-card"><h3>📁 ファイルから一括生成</h3></div>', unsafe_allow_html=True)
    st.caption("CSVやテキストファイルをアップロードして、要約や返信案を自動生成します（完全無料）")
    
    uploaded_file = st.file_uploader(
        "CSVまたはテキストファイルをアップロードしてください",
        type=["csv", "txt"],
        help="顧客リスト、問い合わせメール、議事録など"
    )
    
    if uploaded_file:
        file_type = uploaded_file.name.split('.')[-1].lower()
        
        # ファイル内容の読み込み
        try:
            if file_type == "csv":
                df = pd.read_csv(uploaded_file)
                file_content = df.to_string()
                st.info(f"📊 CSVファイルを読み込みました：{len(df)}行 × {len(df.columns)}列")
                with st.expander("📋 ファイルの内容を確認"):
                    st.dataframe(df)
            else:  # txt
                file_content = uploaded_file.read().decode("utf-8")
                st.info(f"📄 テキストファイルを読み込みました：{len(file_content)}文字")
                with st.expander("📋 ファイルの内容を確認"):
                    st.text(file_content)
            
            # 処理タイプの選択
            process_type = st.selectbox(
                "📋 実行する処理を選択してください",
                options=[
                    "📝 要約生成",
                    "📧 返信メール案作成",
                    "🔍 重要ポイント抽出",
                    "📊 データ分析・洞察",
                    "✅ アクションアイテム抽出"
                ],
                key="file_process_type"
            )
            
            additional_instruction = st.text_area(
                "追加の指示があれば入力してください",
                placeholder="例：特に重要な点を強調してください、300文字以内で要約してください...",
                height=80,
                key="file_instruction"
            )
            
            generate_file_btn = st.button(
                "🚀 ファイルを解析して生成",
                key="generate_file",
                type="primary",
                use_container_width=True
            )
            
            if generate_file_btn:
                if not effective_api_key:
                    st.error("⚠️ API設定でGemini APIキーを入力してください。")
                else:
                    try:
                        # 思考中アニメーション
                        st.markdown("""
                        <div class="thinking-animation">
                            <div class="thinking-text">📁 AIがファイルを解析中です...</div>
                            <div class="progress-bar"><div class="progress-fill"></div></div>
                            <p style="color: #64748b; font-size: 0.85rem; margin-top: 0.5rem;">
                                ファイル内容を分析して最適な回答を生成しています...
                            </p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        genai.configure(api_key=effective_api_key)
                        model = genai.GenerativeModel('gemini-1.5-flash')
                        
                        # 処理タイプに応じたプロンプト
                        if process_type == "📝 要約生成":
                            prompt = f"""
以下のファイル内容を要約してください。

【ファイル内容】
{file_content}

【追加指示】
{additional_instruction if additional_instruction else "特にありません"}

【出力形式】
## 📝 要約
- 全体の概要（200文字以内）
- 重要なポイント（箇条書きで3-5個）
- 結論・次のアクション

【注意点】
- 簡潔で分かりやすい表現
- 重要な数値や事実は省略しない
- ビジネス文書として適切な形式
"""
                        elif process_type == "📧 返信メール案作成":
                            prompt = f"""
以下のファイル内容を読んで、適切な返信メール案を作成してください。

【ファイル内容】
{file_content}

【追加指示】
{additional_instruction if additional_instruction else "特にありません"}

【出力形式】
## 📧 返信メール案
- 件名：適切で分かりやすい件名
- 宛名：適切な敬称
- 本文：丁寧で具体的な返信内容
- 結び：次のアクションや連絡先

【重要なポイント】
- 日本のビジネス慣習に則った丁寧な表現
- 相手の質問や要望に的確に答える
- 具体的な数値や期限を明記
- 800文字以内
"""
                        elif process_type == "🔍 重要ポイント抽出":
                            prompt = f"""
以下のファイル内容から、重要なポイントを抽出してください。

【ファイル内容】
{file_content}

【追加指示】
{additional_instruction if additional_instruction else "特にありません"}

【出力形式】
## 🔍 重要ポイント
### 緊急を要する事項
- すぐに検討・対応が必要な事項

### 中長期的な課題
- 将来的に対応が必要な事項

### チャンス・機会
- 活用すべきビジネスチャンス

### リスク・注意点
- 注意すべき点や潜在的なリスク

【注意点】
- 具体的に根拠を示す
- 優先順位を明確にする
- 実行可能なアドバイスに
"""
                        elif process_type == "📊 データ分析・洞察":
                            prompt = f"""
以下のファイル内容を分析し、洞察を提供してください。

【ファイル内容】
{file_content}

【追加指示】
{additional_instruction if additional_instruction else "特にありません"}

【出力形式】
## 📊 データ分析結果
### 現状分析
- 現在の状況や傾向

### 発見されたパターン
- データから見えてくるパターンや相関関係

### 改善提案
- 具体的な改善ポイント

### 今後の展望
- 予測される展開や注意点

【注意点】
- データに基づいた客観的な分析
- 具体的な数値や根拠を示す
- 実行可能な提案に
"""
                        else:  # アクションアイテム抽出
                            prompt = f"""
以下のファイル内容から、具体的なアクションアイテムを抽出してください。

【ファイル内容】
{file_content}

【追加指示】
{additional_instruction if additional_instruction else "特にありません"}

【出力形式】
## ✅ アクションアイテム
### すぐに実行すべき事項（1週間以内）
- [ ] 具体的なタスク1（担当者：、期限：）
- [ ] 具体的なタスク2（担当者：、期限：）

### 短期的な事項（1ヶ月以内）
- [ ] 具体的なタスク3（担当者：、期限：）
- [ ] 具体的なタスク4（担当者：、期限：）

### 中長期的な事項（3-6ヶ月）
- [ ] 具体的なタスク5（担当者：、期限：）
- [ ] 具体的なタスク6（担当者：、期限：）

## 🎯 成功のためのポイント
- 最も重要なアクション
- 注意すべき点
- 必要なリソース

【注意点】
- 具体的で測定可能なタスク
- 優先順位を明確に
- 現実的な期限設定
"""
                        
                        with st.spinner(""):
                            response = model.generate_content(prompt)
                            result = response.text
                        
                        st.empty()
                        
                        # ログに記録
                        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        st.session_state.generation_log.append({
                            "timestamp": timestamp,
                            "type": f"ファイル解析：{process_type}",
                            "content": result[:200] + "..."
                        })
                        
                        # 結果の表示
                        st.markdown(f'<div class="result-card"><h3>{process_type} 結果</h3>', unsafe_allow_html=True)
                        st.markdown(result)
                        st.markdown('</div>', unsafe_allow_html=True)
                        
                        # アクションボタン
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.button(
                                "📋 結果をコピー",
                                key="copy_file_result",
                                on_click=lambda: st.session_state.update({"clipboard_content": result}) or st.success("コピーしました！"),
                                use_container_width=True
                            )
                        
                        with col2:
                            st.button(
                                "💾 テキストとして保存",
                                key="save_file_result",
                                on_click=lambda: save_to_file(result, f"ファイル解析結果_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"),
                                use_container_width=True
                            )
                        
                        with col3:
                            st.button(
                                "🔒 高品質AIボイス（ElevenLabs）",
                                key="premium_voice",
                                disabled=True,
                                use_container_width=True
                            )
                            st.caption("🔒 高品質AIボイス機能は近日公開予定です")
                        
                        st.success("✅ ファイル解析が完了しました！")
                        
                    except Exception as e:
                        st.error(f"❌ エラーが発生しました: {str(e)}")
        
        except Exception as e:
            st.error(f"❌ ファイルの読み込みに失敗しました: {str(e)}")
    else:
        st.info("📁 CSVまたはテキストファイルをアップロードしてください")

# ログ機能（簡易版）
if st.session_state.generation_log:
    st.markdown("---")
    st.markdown('<div class="result-card"><h3>📋 生成履歴（セッション中）</h3>', unsafe_allow_html=True)
    for i, log in enumerate(reversed(st.session_state.generation_log), 1):
        st.markdown(f"**{i}. {log['timestamp']} - {log['type']}**")
        st.caption(log['content'])
        st.markdown("---")
    st.markdown('</div>', unsafe_allow_html=True)

# ファイル保存関数
def save_to_file(content, filename):
    """テキストファイルを保存する関数"""
    save_path = os.path.join(os.path.expanduser("~"), "Downloads", filename)
    try:
        with open(save_path, "w", encoding="utf-8") as f:
            f.write(content)
        st.success(f"✅ ファイルを保存しました: {save_path}")
    except Exception as e:
        st.error(f"❌ ファイル保存に失敗しました: {str(e)}")

# フッター
st.markdown("---")
st.markdown(
    """
    <div class="footer">
        <p>🚀 AI Business Automation Hub | Powered by Gemini 1.5 Flash (Free Tier)</p>
        <p>個人・企業向けAI業務自動化プラットフォーム | 完全無料版</p>
        <p>🔍 検索連携 | 🔊 音声プレビュー | 📁 ファイル処理 - すべて無料</p>
    </div>
    """,
    unsafe_allow_html=True
)