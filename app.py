import gspread
from oauth2client.service_account import ServiceAccountCredentials
import pandas as pd
import requests
import streamlit as st

# ১. পেজ কনফিগারেশন (সবার উপরে থাকতে হবে)
st.set_page_config(
    page_title="Banking & Insurance LMS", page_icon="🏛️", layout="wide"
)

# ২. পিডিফ অনুযায়ী কাস্টম CSS ডিজাইন, হাইলাইটেড সার্চ বক্স, হোভার ইফেক্ট ও সেন্টার্ড ডিটেইল্ড ফুটার
st.markdown(
    """
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    .stApp {
        background-color: #f1f5f9;
        color: #0f172a;
    }

    .pdf-header-card {
        background: linear-gradient(135deg, #1b365d 0%, #274c77 100%);
        padding: 24px 28px;
        border-radius: 12px;
        color: #ffffff;
        text-align: center;
        margin-bottom: 20px;
        box-shadow: 0 4px 14px rgba(15, 23, 42, 0.12);
    }
    .pdf-header-card h1 {
        margin: 0;
        font-size: 28px;
        font-weight: 700;
        color: #ffffff;
    }
    .pdf-header-card p {
        margin: 6px 0 0 0;
        font-size: 14.5px;
        color: #e2e8f0;
    }

    /* সব বাটন ও ফর্ম সাবমিট বাটনের ওপর কারসার নিলে নীল রঙ */
    div.stButton > button:hover,
    div.stFormSubmitButton > button:hover {
        background-color: #1b365d !important;
        color: #ffffff !important;
        border-color: #1b365d !important;
        transition: all 0.2s ease-in-out;
    }

    /* বাম পাশের TOTAL BOOK TITLES কার্ড */
    .pdf-stat-card {
        background-color: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 12px;
        padding: 20px 18px;
        text-align: center;
        margin-bottom: 12px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
    }
    .pdf-stat-label {
        font-size: 11.5px;
        font-weight: 700;
        color: #475569;
        letter-spacing: 0.9px;
        text-transform: uppercase;
        margin-bottom: 6px;
    }
    .pdf-stat-num {
        font-size: 38px;
        font-weight: 800;
        color: #0f172a;
        line-height: 1.1;
    }
    .pdf-stat-sub {
        font-size: 12.5px;
        color: #64748b;
        margin-top: 6px;
    }

    /* বাম পাশের CATALOG SCOPE কার্ড */
    .pdf-scope-card {
        background-color: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 12px;
        padding: 12px 16px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
    }
    .pdf-scope-title {
        font-size: 11px;
        font-weight: 700;
        color: #475569;
        letter-spacing: 0.8px;
        text-transform: uppercase;
    }
    .pdf-scope-val {
        background-color: #dcfce7;
        color: #15803d;
        border: 1px solid #86efac;
        font-size: 12px;
        font-weight: 700;
        padding: 2px 10px;
        border-radius: 999px;
    }

    /* ডান পাশের WELCOME কার্ড */
    .pdf-welcome-card {
        background-color: #ffffff;
        border: 1px solid #cbd5e1;
        border-radius: 12px;
        padding: 20px 24px;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.05);
    }
    .pdf-hours-tag {
        display: inline-block;
        background-color: #f1f5f9;
        border: 1px solid #cbd5e1;
        color: #334155;
        font-size: 12px;
        font-weight: 600;
        padding: 4px 12px;
        border-radius: 8px;
        margin-bottom: 10px;
    }
    .pdf-welcome-title {
        margin: 0 0 8px 0;
        font-size: 18px;
        font-weight: 800;
        color: #0f172a;
        letter-spacing: 0.4px;
        text-transform: uppercase;
    }
    .pdf-welcome-desc {
        margin: 0 0 14px 0;
        font-size: 14px;
        color: #334155;
        line-height: 1.5;
    }
    .pdf-welcome-bottom {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 10px;
        padding-top: 10px;
        border-top: 1px solid #e2e8f0;
    }
    .pdf-latest-text {
        font-size: 13px;
        color: #0f172a;
    }
    .pdf-latest-text strong {
        color: #1b365d;
    }
    .pdf-indexed-badge {
        background-color: #eff6ff;
        color: #1d4ed8;
        border: 1px solid #bfdbfe;
        font-size: 12px;
        font-weight: 600;
        padding: 3px 10px;
        border-radius: 999px;
    }

    /* চোখে পড়ার মতো হাইলাইটেড সার্চ কার্ড ও ভেতরে বসা Selectbox */
    .pdf-search-card {
        background: linear-gradient(135deg, #ffffff 0%, #eff6ff 100%);
        border: 1.5px solid #93c5fd;
        border-left: 6px solid #1b365d;
        border-radius: 14px;
        padding: 18px 22px 62px 22px;
        margin-top: 18px;
        margin-bottom: -14px;
        box-shadow: 0 6px 18px rgba(27, 54, 93, 0.10);
        transition: all 0.25s ease-in-out;
        position: relative;
        z-index: 1;
    }
    .pdf-search-card:hover {
        background: linear-gradient(135deg, #f8fbff 0%, #dbeafe 100%);
        border-color: #2563eb;
        border-left-color: #0f294a;
        box-shadow: 0 10px 24px rgba(29, 78, 216, 0.18);
    }
    .pdf-search-top {
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        margin-bottom: 6px;
    }
    .pdf-search-title {
        margin: 0;
        font-size: 19px;
        font-weight: 800;
        color: #1b365d;
    }
    .pdf-search-badge {
        background-color: #1b365d;
        color: #ffffff;
        font-size: 11.5px;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
        letter-spacing: 0.3px;
        transition: background-color 0.25s ease-in-out;
    }
    .pdf-search-card:hover .pdf-search-badge {
        background-color: #1d4ed8;
    }
    .pdf-search-hint {
        margin: 0;
        font-size: 13px;
        color: #334155;
    }

    /* সার্চ কার্ডের ঠিক নিচের selectbox-কে কার্ডের ভেতরে নিয়ে আসা */
    .pdf-search-card + div[data-testid="stSelectbox"],
    div:has(> .pdf-search-card) + div[data-testid="stSelectbox"] {
        margin-top: -46px !important;
        padding: 0 22px 14px 22px !important;
        position: relative !important;
        z-index: 5 !important;
    }
    div[data-testid="stSelectbox"]:has(> label) {
        margin-top: -46px;
        padding-left: 22px;
        padding-right: 22px;
        position: relative;
        z-index: 5;
    }
    div[data-testid="stSelectbox"] label p {
        font-size: 14px !important;
        font-weight: 700 !important;
        color: #0f172a !important;
        transition: color 0.2s ease-in-out !important;
    }
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
        background-color: #ffffff !important;
        border-radius: 10px !important;
        border: 2px solid #1b365d !important;
        min-height: 46px !important;
        box-shadow: 0 3px 10px rgba(27, 54, 93, 0.08) !important;
        transition: all 0.22s ease-in-out !important;
    }
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div:hover {
        background-color: #eff6ff !important;
        border-color: #1d4ed8 !important;
        box-shadow: 0 6px 16px rgba(29, 78, 216, 0.22) !important;
    }
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div:focus-within {
        background-color: #ffffff !important;
        border-color: #1d4ed8 !important;
        box-shadow: 0 0 0 4px rgba(29, 78, 216, 0.22) !important;
    }

    /* ক্যাটালগ সেকশনের Shelf Filter-এর সাধারণ স্টাইল ও ওভাররাইড */
    .catalog-filter-wrap div[data-testid="stSelectbox"] {
        margin-top: 0 !important;
        padding-left: 0 !important;
        padding-right: 0 !important;
    }
    .catalog-filter-wrap div[data-baseweb="select"] > div {
        background-color: #ffffff !important;
        border-radius: 8px !important;
        border: 1px solid #cbd5e1 !important;
        min-height: 42px !important;
        box-shadow: none !important;
    }
    .catalog-filter-wrap div[data-baseweb="select"] > div:hover {
        border-color: #1b365d !important;
        background-color: #f8fafc !important;
    }

    /* ক্যাটালগ কার্ড হেডার */
    .pdf-catalog-head {
        display: flex;
        flex-wrap: wrap;
        align-items: baseline;
        gap: 8px;
        margin-bottom: 8px;
    }
    .pdf-catalog-title {
        font-size: 19px;
        font-weight: 700;
        color: #0f172a;
    }
    .pdf-catalog-sub {
        font-size: 13px;
        color: #64748b;
    }

    /* বুক কার্ড ও হেডিংয়ের টেক্সট কালার স্পষ্ট রাখা */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #ffffff !important;
        border: 1px solid #cbd5e1 !important;
        border-radius: 12px !important;
        color: #0f172a !important;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.05) !important;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] p,
    div[data-testid="stVerticalBlockBorderWrapper"] h1,
    div[data-testid="stVerticalBlockBorderWrapper"] h2,
    div[data-testid="stVerticalBlockBorderWrapper"] h3,
    div[data-testid="stVerticalBlockBorderWrapper"] span,
    div[data-testid="stVerticalBlockBorderWrapper"] strong,
    div[data-testid="stVerticalBlockBorderWrapper"] small,
    div[data-testid="stImageCaption"] {
        color: #0f172a !important;
        opacity: 1 !important;
    }
    div[data-testid="stVerticalBlockBorderWrapper"] code {
        background-color: #e2e8f0 !important;
        color: #1b365d !important;
        font-weight: 700 !important;
        padding: 3px 8px !important;
        border-radius: 6px !important;
    }
    h3, .stMarkdown h3 {
        color: #1b365d !important;
        opacity: 1 !important;
    }

    /* সেন্টার্ড ও ডিটেইল্ড ফুটার */
    .pdf-footer {
        margin-top: 28px;
        padding: 18px 22px;
        background-color: #ffffff;
        border: 1px solid #cbd5e1;
        border-top: 3px solid #1b365d;
        border-radius: 12px;
        text-align: center;
        font-size: 12.5px;
        color: #475569;
        box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
    }
    .pdf-footer-title {
        font-size: 13.5px;
        font-weight: 700;
        color: #1b365d;
        margin-bottom: 6px;
    }
    .pdf-footer-meta {
        margin-bottom: 6px;
        line-height: 1.6;
        color: #334155;
    }
    .pdf-footer-copy {
        font-size: 11.5px;
        color: #64748b;
        border-top: 1px solid #e2e8f0;
        padding-top: 8px;
        margin-top: 6px;
    }
    </style>

    <div class="pdf-header-card">
        <h1>Departmental Library Management System</h1>
        <p>Department of Banking &amp; Insurance &bull; University of Chittagong</p>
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

  title_val = (
      str(book.get("Title", "")).strip() if pd.notna(book.get("Title")) else ""
  )
  author_val = (
      str(book.get("Author", "")).strip()
      if pd.notna(book.get("Author"))
      else ""
  )
  subject_val = (
      str(book.get("Subject", "")).strip()
      if pd.notna(book.get("Subject"))
      else ""
  )
  shelf_val = (
      str(book.get("Shelf_No", "")).strip()
      if pd.notna(book.get("Shelf_No"))
      else ""
  )

  avail_raw = book.get("Available_Copies", 0)
  avail_val = (
      int(avail_raw)
      if pd.notna(avail_raw) and str(avail_raw).strip() != ""
      else 0
  )

  with st.container(border=True):
    img_col, info_col = st.columns([1, 3])

    with img_col:
      st.image(
          cover_url,
          caption=title_val if title_val else "Book Cover",
          use_container_width=True,
      )

    with info_col:
      st.markdown(f"### 📘 {title_val if title_val else 'N/A'}")
      c1, c2 = st.columns(2)
      c1.markdown(
          f"**✍️ Author:**  \n{author_val if author_val else 'Unknown Author'}"
      )
      c2.markdown(f"**🏷️ Subject:**  \n{subject_val if subject_val else 'N/A'}")

      c3, c4 = st.columns(2)
      c3.markdown(
          f"**📍 Shelf No:**  \n`{shelf_val if shelf_val else 'N/A'}`"
      )
      c4.markdown(f"**📦 Available:**  \n{avail_val} Copies")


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
  st.session_state.book_reviews = []

# ৫. সাইডবার নেভিগেশন
st.sidebar.title("Navigation")
menu = st.sidebar.radio(
    "Go to",
    [
        "🔍 Book Search",
        "📖 Book Issue Request",
        "📝 New Book Request",
        "📌 Notice Board & Hours",
        "⭐ Book Reviews & Ratings",
        "🔒 Admin Portal",
    ],
)

# ৬. বই অনুসন্ধান
if menu == "🔍 Book Search":
  if not catalog.empty:
    latest_book_title = "N/A"
    if "Title" in catalog.columns:
      non_empty_titles = catalog["Title"].dropna().astype(str).str.strip()
      non_empty_titles = non_empty_titles[non_empty_titles != ""]
      if not non_empty_titles.empty:
        latest_book_title = non_empty_titles.iloc[-1]

    left_col, right_col = st.columns([1.15, 2.85], vertical_alignment="top")

    with left_col:
      st.markdown(
          f"""
          <div class="pdf-stat-card">
              <div class="pdf-stat-label">TOTAL BOOK TITLES</div>
              <div class="pdf-stat-num">{len(catalog)}</div>
              <div class="pdf-stat-sub">Cataloged in Library</div>
          </div>
          <div class="pdf-scope-card">
              <span class="pdf-scope-title">CATALOG SCOPE</span>
              <span class="pdf-scope-val">Active</span>
          </div>
          """,
          unsafe_allow_html=True,
      )

    with right_col:
      st.markdown(
          f"""
          <div class="pdf-welcome-card">
              <div class="pdf-hours-tag">Library Hours: Sun-Thu, 9:00 AM &ndash; 4:00 PM</div>
              <div class="pdf-welcome-title">WELCOME TO BANKING &amp; INSURANCE LIBRARY</div>
              <div class="pdf-welcome-desc">
                  Search by book title or author in the box below, or click any row in the catalog to inspect shelf location and cover.
              </div>
              <div class="pdf-welcome-bottom">
                  <div class="pdf-latest-text">
                      <strong>Latest Added:</strong> {latest_book_title}
                  </div>
                  <span class="pdf-indexed-badge">Physical Shelf Indexed</span>
              </div>
          </div>
          """,
          unsafe_allow_html=True,
      )

    # Library Book and Shelf Location Search বক্সের ভেতরে Search by book title or author বক্স
    st.markdown(
        """
        <div class="pdf-search-card">
            <div class="pdf-search-top">
                <div class="pdf-search-title">🔍 Library Book and Shelf Location Search</div>
                <span class="pdf-search-badge">Instant Shelf &amp; Cover Lookup</span>
            </div>
            <div class="pdf-search-hint">Click the search box below and type a book title or author name to locate its shelf immediately.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    search_options = [
        f"{row.get('Title', '')} — {row.get('Author') if str(row.get('Author', '')).strip() else 'Unknown Author'}"
        for _, row in catalog.iterrows()
    ]

    selected_option = st.selectbox(
        "Search by book title or author:",
        options=search_options,
        index=None,
        placeholder="Start typing book title or author...",
    )

    st.markdown("<br>", unsafe_allow_html=True)

    # ক্যাটালগ হেডার ও Shelf Filter
    head_left, head_right = st.columns([2.8, 1.2], vertical_alignment="center")
    with head_left:
      st.markdown(
          """
          <div class="pdf-catalog-head">
              <span class="pdf-catalog-title">Complete Book Catalog</span>
              <span class="pdf-catalog-sub">&mdash; Tip: Click any row in the table below to view its details and cover.</span>
          </div>
          """,
          unsafe_allow_html=True,
      )
    with head_right:
      st.markdown('<div class="catalog-filter-wrap">', unsafe_allow_html=True)
      if "Shelf_No" in catalog.columns:
        shelves = sorted([
            str(s).strip()
            for s in catalog["Shelf_No"].dropna().unique()
            if str(s).strip() != ""
        ])
        shelf_choice = st.selectbox(
            "Shelf Filter:",
            options=["All Shelves"] + shelves,
            index=0,
        )
      else:
        shelf_choice = "All Shelves"
      st.markdown("</div>", unsafe_allow_html=True)

    filtered_catalog = (
        catalog[
            catalog["Shelf_No"].astype(str).str.strip() == shelf_choice
        ].copy()
        if (shelf_choice != "All Shelves" and "Shelf_No" in catalog.columns)
        else catalog.copy()
    )

    if selected_option:
      selected_idx = search_options.index(selected_option)
      matched_books = catalog.iloc[[selected_idx]]
      book = catalog.iloc[selected_idx]

      render_book_card(book)

      st.markdown("### 📋 Filtered Record")
      st.dataframe(matched_books, use_container_width=True)
    else:
      try:
        event = st.dataframe(
            filtered_catalog,
            use_container_width=True,
            on_select="rerun",
            selection_mode="single-row",
            key="catalog_table",
        )
        selected_rows = (
            event.selection.rows if event and event.selection else []
        )
        if selected_rows:
          row_idx = selected_rows[0]
          render_book_card(filtered_catalog.iloc[row_idx])
      except TypeError:
        st.dataframe(filtered_catalog, use_container_width=True)

    # সেন্টার্ড ও ডিটেইল্ড ফুটার
    st.markdown(
        f"""
        <div class="pdf-footer">
            <div class="pdf-footer-title">🏛️ Departmental Library Management System</div>
            <div class="pdf-footer-meta">
                Department of Banking &amp; Insurance &bull; University of Chittagong<br>
                📍 Room No. 304 &bull; ⏰ Open: Sun&ndash;Thu (9:00 AM &ndash; 4:00 PM) &bull; 📚 Total Indexed Titles: {len(catalog)}
            </div>
            <div class="pdf-footer-copy">
                Live Google Sheets Catalog &bull; Academic Reference &amp; Shelf Locator Portal &bull; Page 1 of 1
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
  else:
    st.info("No books available in the catalog.")

# ৭. বই ইস্যু রিকোয়েস্ট
elif menu == "📖 Book Issue Request":
  st.subheader("📖 Book Issue / Borrow Request System")
  st.write(
      "Fill out the form below to request a book borrow ticket from the"
      " library."
  )

  with st.form("issue_form"):
    student_name = st.text_input("Full Name")
    student_id = st.text_input("Student ID / Roll")
    book_title = (
        st.selectbox("Select Book Title", catalog["Title"].dropna().tolist())
        if not catalog.empty and "Title" in catalog.columns
        else st.text_input("Book Title")
    )
    issue_days = st.slider(
        "Requested Duration (Days)", min_value=1, max_value=14, value=7
    )
    submit_issue = st.form_submit_button("Submit Borrow Request")

    if submit_issue:
      if student_name and student_id:
        st.session_state.issue_requests.append({
            "Name": student_name,
            "ID": student_id,
            "Book": book_title,
            "Duration": f"{issue_days} Days",
            "Status": "Pending Approval",
        })
        st.success(
            "✅ Your borrow request has been successfully submitted to the"
            " library admin!"
        )
      else:
        st.warning("⚠️ Please fill in all required fields.")

  if st.session_state.issue_requests:
    st.markdown("### 📋 Active Borrow Requests (Session)")
    st.dataframe(
        pd.DataFrame(st.session_state.issue_requests), use_container_width=True
    )

# ৮. নতুন বইয়ের রিকোয়েস্ট
elif menu == "📝 New Book Request":
  st.subheader("📝 New Book Purchase Requisition Form")
  st.write(
      "Can't find a book in the library? Request the department to purchase"
      " it."
  )

  with st.form("req_form"):
    req_name = st.text_input("Your Name (Student/Faculty)")
    req_book = st.text_input("Suggested Book Title")
    req_author = st.text_input("Author Name")
    req_reason = st.text_area(
        "Why is this book necessary for the course/department?"
    )
    submit_req = st.form_submit_button("Send Book Request")

    if submit_req:
      if req_name and req_book:
        st.session_state.book_requisitions.append({
            "Requester": req_name,
            "Book": req_book,
            "Author": req_author,
            "Reason": req_reason,
            "Status": "Under Review",
        })
        st.success(
            "✅ Book purchase request submitted successfully! The library"
            " committee will review it."
        )
      else:
        st.warning("⚠️ Please enter your name and book title.")

  if st.session_state.book_requisitions:
    st.markdown("### 📋 Submitted Requisitions")
    st.dataframe(
        pd.DataFrame(st.session_state.book_requisitions),
        use_container_width=True,
    )

# ৯. নোটিশ বোর্ড ও সময়সূচী
elif menu == "📌 Notice Board & Hours":
  st.subheader("📌 Digital Notice Board & Library Hours")

  col1, col2 = st.columns(2)

  with col1:
    with st.container(border=True):
      st.markdown("### ⏰ Library Schedule & Hours")
      st.markdown("""
            - **Sunday - Thursday:** 9:00 AM – 4:00 PM
            - **Friday - Saturday:** Closed (Weekend)
            - **Break Time:** 1:00 PM – 2:00 PM
            - **Location:** Room No. 304, Department of Banking & Insurance, CU
            """)

  with col2:
    with st.container(border=True):
      st.markdown("### 📢 Important Announcements")
      st.markdown("""
            - **New Arrivals:** 25+ new books on Financial Econometrics and Risk Management have been added to Shelf #4.
            - **Return Policy:** Books must be returned within 7 days of issue to avoid late fines.
            - **Quiet Zone:** Maintain strict silence inside the reading room.
            """)

# ১০. বই রিভিউ ও রেটিং
elif menu == "⭐ Book Reviews & Ratings":
  st.subheader("⭐ Book Ratings & Student Reviews")

  with st.form("review_form"):
    rev_book = (
        st.selectbox("Select Book to Review", catalog["Title"].dropna().tolist())
        if not catalog.empty and "Title" in catalog.columns
        else st.text_input("Book Title")
    )
    rev_user = st.text_input("Your Name")
    rating = st.slider("Rating (Stars)", 1, 5, 5)
    review_text = st.text_area("Write your feedback or review")
    submit_review = st.form_submit_button("Post Review")

    if submit_review:
      if rev_user and review_text:
        st.session_state.book_reviews.append({
            "Book": rev_book,
            "Reviewer": rev_user,
            "Rating": f"{'⭐' * rating} ({rating}/5)",
            "Review": review_text,
        })
        st.success("✅ Thank you for your valuable review!")
      else:
        st.warning("⚠️ Please enter your name and review text.")

  if st.session_state.book_reviews:
    st.markdown("### 📚 Recent Book Reviews")
    for r in st.session_state.book_reviews:
      with st.container(border=True):
        st.markdown(f"**📘 Book:** {r['Book']} | **Rating:** {r['Rating']}")
        st.markdown(f"*{r['Review']}* — **{r['Reviewer']}**")

# ১১. অ্যাডমিন পোর্টাল
elif menu == "🔒 Admin Portal":
  st.subheader("🔐 Administrator Login")
  admin_pass = st.text_input("Enter Admin Password", type="password")

  if admin_pass == "admin123":
    st.success("✅ Logged in successfully as Administrator!")
    st.markdown("### ⚙️ Library Management Dashboard")

    tab1, tab2, tab3 = st.tabs(
        ["📚 Catalog Management", "📖 Borrow Requests", "📝 Book Requisitions"]
    )

    with tab1:
      st.markdown("### Complete Book Catalog from Google Sheets")
      if not catalog.empty:
        st.dataframe(catalog, use_container_width=True)
      else:
        st.info("No data found.")

    with tab2:
      st.markdown("### Student Borrow Requests")
      if st.session_state.issue_requests:
        st.dataframe(
            pd.DataFrame(st.session_state.issue_requests),
            use_container_width=True,
        )
      else:
        st.info("No borrow requests pending.")

    with tab3:
      st.markdown("### Book Purchase Requisitions")
      if st.session_state.book_requisitions:
        st.dataframe(
            pd.DataFrame(st.session_state.book_requisitions),
            use_container_width=True,
        )
      else:
        st.info("No purchase requisitions found.")

  elif admin_pass:
    st.error("❌ Incorrect Password!")
  else:
    st.warning("⚠️ Please enter the password to access admin controls.")
