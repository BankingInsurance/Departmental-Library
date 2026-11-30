import gspread
from oauth2client.service_account import ServiceAccountCredentials
import pandas as pd
import requests
import streamlit as st

# ১. পেজ কনফিগারেশন (সবার উপরে থাকতে হবে)
st.set_page_config(
    page_title="Banking & Insurance LMS", page_icon="🏛️", layout="wide"
)

# ২. কাস্টম CSS ডিজাইন, বাটন হোভার, ওয়েলকাম ব্যানার ও হেডার
st.markdown(
    """
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    .header-box {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 25px;
        border-radius: 12px;
        color: white;
        text-align: center;
        margin-bottom: 25px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    }
    .header-box h1 {
        margin: 0;
        font-size: 28px;
        font-weight: 700;
        color: #ffffff;
    }
    .header-box p {
        margin: 5px 0 0 0;
        font-size: 15px;
        color: #e0e8f5;
    }

    /* সব বাটন ও ফর্ম সাবমিট বাটনের ওপর কারসার নিলে নীল রঙ */
    div.stButton > button:hover,
    div.stFormSubmitButton > button:hover {
        background-color: #1e3c72 !important;
        color: #ffffff !important;
        border-color: #1e3c72 !important;
        transition: all 0.2s ease-in-out;
    }

    /* ওয়েলকাম ও নোটিশ ব্যানার */
    .welcome-banner {
        background: linear-gradient(135deg, #f8fafc 0%, #eef2ff 100%);
        border-left: 5px solid #1e3c72;
        border-top: 1px solid #e2e8f0;
        border-right: 1px solid #e2e8f0;
        border-bottom: 1px solid #e2e8f0;
        padding: 18px 22px;
        border-radius: 12px;
        color: #0f172a;
        box-shadow: 0 3px 10px rgba(30, 60, 114, 0.08);
    }
    .welcome-banner h4 {
        margin: 0 0 6px 0;
        color: #1e3c72;
        font-size: 18px;
        font-weight: 700;
    }
    .welcome-banner p {
        margin: 0 0 10px 0;
        font-size: 14px;
        color: #334155;
        line-height: 1.5;
    }
    .latest-book-pill {
        display: inline-block;
        background-color: #1e3c72;
        color: #ffffff;
        padding: 6px 12px;
        border-radius: 8px;
        font-size: 13px;
        font-weight: 600;
    }
    </style>

    <div class="header-box">
        <h1>🏛️ Departmental Library Management System</h1>
        <p>Department of Banking & Insurance • University of Chittagong</p>
    </div>
""",
    unsafe_allow_html=True,
)


# ৩. গুগল শিট কানেকশন ফাংশন (কলাম স্পেস ক্লিনিং সহ)
@st.cache_resource
def load_data():
  scope = [
      "https://spreadsheets.google.com/feeds",
      "https://www.googleapis.com/auth/drive",
  ]
  creds_dict = dict(st.secrets["gcp_service_account"])
  creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
  client = gspread.authorize(creds)

  sheet = client.open("library_data").sheet1
  data = sheet.get_all_records()
  df = pd.DataFrame(data)
  df.columns = df.columns.str.strip()
  return df


# ৪. বইয়ের নাম ও লেখক থেকে নিজে থেকে নেট থেকে মলাট খোঁজার ফাংশন
@st.cache_data(show_spinner=False)
def fetch_book_cover(title, author=""):
  fallback_img = "https://img.icons8.com/color/240/open-book--v2.png"
  # আপনার GitHub রিপোজিটরিতে আপলোড করা জার্নালের মলাটের Raw লিংক নিচে বসান
  cu_journal_cover = "আপনার_কপি_করা_RAW_লিংকটি_এখানে_বসান"

  try:
    clean_title = str(title).strip() if pd.notna(title) else ""
    clean_author = str(author).strip() if pd.notna(author) else ""

    # জার্নালের নামের সাথে মিললে সব সময় নির্দিষ্ট মলাট দেখাবে
    if cu_journal_cover.startswith(("http://", "https://")) and (
        "journal of business administration" in clean_title.lower()
        or "chittagong university journal" in clean_title.lower()
    ):
      return cu_journal_cover

    query = f"{clean_title} {clean_author}".strip()
    if not query:
      return fallback_img

    url = f"https://openlibrary.org/search.json?q={requests.utils.quote(query)}&limit=1"
    resp = requests.get(url, timeout=5)
    if resp.status_code == 200:
      data = resp.json()
      docs = data.get("docs", [])
      if docs and docs[0].get("cover_i"):
        cover_id = docs[0]["cover_i"]
        return f"https://covers.openlibrary.org/b/id/{cover_id}-L.jpg"
  except Exception:
    pass
  return fallback_img


# বইয়ের বিস্তারিত তথ্য ও মলাট কার্ড দেখানোর হেল্পার ফাংশন
def render_book_card(book):
  cover_url = fetch_book_cover(book.get("Title", ""), book.get("Author", ""))

  with st.container(border=True):
    img_col, info_col = st.columns([1, 3])

    with img_col:
      st.image(
          cover_url,
          caption=str(book.get("Title", "Book Cover")),
          use_container_width=True,
      )

    with info_col:
      st.markdown(f"### 📘 {book.get('Title', 'N/A')}")
      c1, c2 = st.columns(2)
      c1.markdown(f"**✍️ Author:**  \n{book.get('Author', 'N/A')}")
      c2.markdown(f"**🏷️ Subject:**  \n{book.get('Subject', 'N/A')}")

      c3, c4 = st.columns(2)
      c3.markdown(f"**📍 Shelf No:**  \n`{book.get('Shelf_No', 'N/A')}`")
      c4.markdown(f"**📦 Available:**  \n{book.get('Available_Copies', 0)} Copies")


try:
  catalog = load_data()
except Exception as e:
  st.error(
      f"Database connection error! Please check your Secrets configuration."
      f" Details: {e}"
  )
  catalog = pd.DataFrame()

# Session State for Request & Review storage
if "issue_requests" not in st.session_state:
  st.session_state.issue_requests = []
if "book_requisitions" not in st.session_state:
  st.session_state.book_requisitions = []
if "book_reviews" not in st.session_state:
  st.session
