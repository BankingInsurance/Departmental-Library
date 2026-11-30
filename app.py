import gspread
from oauth2client.service_account import ServiceAccountCredentials
import pandas as pd
import requests
import streamlit as st

# ১. পেজ কনফিগারেশন (সবার উপরে থাকতে হবে)
st.set_page_config(
    page_title="Banking & Insurance LMS", page_icon="🏛️", layout="wide"
)

# ২. কাস্টম CSS ডিজাইন, বাটন হোভার, কার্ড, ব্যানার, সার্চ বক্স ও ফুটার
st.markdown(
    """
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    .header-box {
        background: linear-gradient(135deg, #1b365d 0%, #26497a 100%);
        padding: 24px 28px;
        border-radius: 12px;
        color: #ffffff;
        text-align: center;
        margin-bottom: 22px;
        box-shadow: 0 4px 12px rgba(27, 54, 93, 0.16);
    }
    .header-box h1 {
        margin: 0;
        font-size: 28px;
        font-weight: 700;
        color: #ffffff;
        letter-spacing: 0.2px;
    }
    .header-box p {
        margin: 6px 0 0 0;
        font-size: 14.5px;
        color: #dce6f5;
    }

    /* সব বাটন ও ফর্ম সাবমিট বাটনের ওপর কারসার নিলে নীল রঙ */
    div.stButton > button:hover,
    div.stFormSubmitButton > button:hover {
        background-color: #1b365d !important;
        color: #ffffff !important;
        border-color: #1b365d !important;
        transition: all 0.2s ease-in-out;
    }

    /* পাশাপাশি থাকা কলামগুলোকে সমান উচ্চতায় রাখা */
    div[data-testid="stHorizontalBlock"] {
        align-items: stretch !important;
    }
    div[data-testid="stHorizontalBlock"] > div[data-testid="column"] > div {
        height: 100% !important;
    }
    div[data-testid="stHorizontalBlock"] > div[data-testid="column"] > div > div[data-testid="stMarkdownContainer"] {
        height: 100% !important;
    }

    /* বাম পাশের স্ট্যাক কন্টেইনার */
    .left-stack {
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        gap: 14px;
        height: 100%;
    }

    /* TOTAL BOOK TITLES কার্ড */
    .total-books-card {
        background: #ffffff;
        border: 1px solid #cbd5e1;
        border-top: 4px solid #1b365d;
        border-radius: 12px;
        padding: 18px 20px;
        text-align: center;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.06);
        flex: 1;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    .total-books-label {
        font-size: 12px;
        font-weight: 700;
        color: #475569;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        margin-bottom: 6px;
    }
    .total-books-number {
        font-size: 40px;
        font-weight: 800;
        color: #1b365d;
        line-height: 1.1;
    }
    .total-books-sub {
        font-size: 12.5px;
        color: #64748b;
        margin-top: 6px;
    }

    /* CATALOG SCOPE কার্ড */
    .scope-card {
        background: #f8fafc;
        border: 1px solid #cbd5e1;
        border-radius: 12px;
        padding: 12px 16px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }
    .scope-label {
        font-size: 11.5px;
        font-weight: 700;
        color: #475569;
        letter-spacing: 0.7px;
        text-transform: uppercase;
    }
    .scope-badge {
        background-color: #dcfce7;
        color: #166534;
        border: 1px solid #86efac;
        font-size: 12px;
        font-weight: 700;
        padding: 3px 10px;
        border-radius: 999px;
    }

    /* ডান পাশের ওয়েলকাম ও নোটিশ ব্যানার */
    .welcome-banner {
        background: linear-gradient(135deg, #ffffff 0%, #f1f5f9 100%);
        border: 1px solid #cbd5e1;
        border-left: 5px solid #1b365d;
        border-radius: 12px;
        padding: 20px 24px;
        height: 100%;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        color: #0f172a;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.06);
    }
    .hours-pill {
        display: inline-block;
        background-color: #e2e8f0;
        color: #1e293b;
        font-size: 12px;
        font-weight: 600;
        padding: 5px 12px;
        border-radius: 8px;
        margin-bottom: 10px;
    }
    .welcome-banner h4 {
        margin: 0 0 8px 0;
        color: #1b365d;
        font-size: 18px;
        font-weight: 800;
        letter-spacing: 0.3px;
        text-transform: uppercase;
    }
    .welcome-banner p {
        margin: 0 0 14px 0;
        font-size: 14px;
        color: #334155;
        line-height: 1.55;
    }
    .banner-footer-row {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        padding-top: 8px;
        border-top: 1px solid #e2e8f0;
    }
    .latest-book-wrap {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        gap: 8px;
    }
    .latest-book-label {
        font-size: 12px;
        font-weight: 700;
        color: #1b365d;
    }
    .latest-book-value {
        font-size: 13px;
        font-weight: 600;
        color: #0f172a;
        background-color: #ffffff;
        padding: 4px 10px;
        border-radius: 6px;
        border: 1px solid #cbd5e1;
    }
    .shelf-indexed-badge {
        font-size: 12px;
        font-weight: 600;
        color: #1b365d;
        background-color: #e0e7ff;
        border: 1px solid #c7d2fe;
        padding: 4px 10px;
        border-radius: 6px;
    }

    /* সার্চ সেকশন ও স্টাইলিশ বক্স */
    .search-section-box {
        background: #ffffff;
        border: 1px solid #cbd5e1;
        border-top: 4px solid #1b365d;
        border-radius: 12px;
        padding: 18px 22px 10px 22px;
        margin-bottom: 16px;
        box-shadow: 0 3px 10px rgba(15, 23, 42, 0.05);
    }
    .search-heading {
        margin: 0 0 10px 0;
        font-size: 19px;
        font-weight: 700;
        color: #1b365d;
    }
    div[data-baseweb="select"] > div {
        background-color: #ffffff !important;
        border-radius: 10px !important;
        border: 1.5px solid #94a3b8 !important;
        min-height: 44px !important;
        box-shadow: 0 2px 6px rgba(27, 54, 93, 0.05) !important;
        transition: all 0.2s ease-in-out !important;
    }
    div[data-baseweb="select"] > div:hover {
        border-color: #1b365d !important;
        box-shadow: 0 4px 10px rgba(27, 54, 93, 0.12) !important;
    }
    div[data-baseweb="select"] > div:focus-within {
        border-color: #1b365d !important;
        box-shadow: 0 0 0 3px rgba(27, 54, 93, 0.16) !important;
    }

    /* ক্যাটালগ হেডার ও ফিল্টার রো */
    .catalog-title-row {
        display: flex;
        flex-wrap: wrap;
        align-items: baseline;
        gap: 10px;
        margin-bottom: 6px;
    }
    .catalog-title-main {
        font-size: 20px;
        font-weight: 700;
        color: #0f172a;
        margin: 0;
    }
    .catalog-title-tip {
        font-size: 13px;
        color: #64748b;
    }

    /* ফুটার স্টাইল */
    .app-footer {
        margin-top: 28px;
        padding: 14px 18px;
        background-color: #f8fafc;
        border-top: 1px solid #cbd5e1;
        border-radius: 10px;
        display: flex;
        flex-wrap: wrap;
        justify-content: space-between;
        align-items: center;
        font-size: 12.5px;
        color: #475569;
    }
    </style>

    <div class="header-box">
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

# ৬. বই অনুসন্ধান (PDF লেআউট অনুযায়ী সাজানো)
if menu == "🔍 Book Search":
  if not catalog.empty:
    # সর্বশেষ যুক্ত হওয়া বইয়ের টাইটেল নিরাপদে খুঁজে বের করা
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
          <div class="left-stack">
              <div class="total-books-card">
                  <div class="total-books-label">TOTAL BOOK TITLES</div>
                  <div class="total-books-number">{len(catalog)}</div>
                  <div class="total-books-sub">Cataloged in Library</div>
              </div>
              <div class="scope-card">
                  <span class="scope-label">CATALOG SCOPE</span>
                  <span class="scope-badge">Active</span>
              </div>
          </div>
          """,
          unsafe_allow_html=True,
      )

    with right_col:
      st.markdown(
          f"""
          <div class="welcome-banner">
              <div>
                  <div class="hours-pill">Library Hours: Sun&ndash;Thu, 9:00 AM &ndash; 4:00 PM</div>
                  <h4>WELCOME TO BANKING &amp; INSURANCE LIBRARY</h4>
                  <p>
                      Search by book title or author in the box below, or click any row in the catalog to inspect shelf location and cover.
                  </p>
              </div>
              <div class="banner-footer-row">
                  <div class="latest-book-wrap">
                      <span class="latest-book-label">Latest Added:</span>
                      <span class="latest-book-value">{latest_book_title}</span>
                  </div>
                  <span class="shelf-indexed-badge">Physical Shelf Indexed</span>
              </div>
          </div>
          """,
          unsafe_allow_html=True,
      )

    st.markdown("<br>", unsafe_allow_html=True)

    # সার্চ সেকশন ও স্টাইলিশ সার্চ বক্স
    st.markdown(
        """
        <div class="search-section-box">
            <div class="search-heading">Library Book and Shelf Location Search</div>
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

    # ক্যাটালগ হেডার ও Shelf Filter ড্রপডাউন
    cat_left, cat_right = st.columns([2.8, 1.2], vertical_alignment="center")
    with cat_left:
      st.markdown(
          """
          <div class="catalog-title-row">
              <span class="catalog-title-main">Complete Book Catalog</span>
              <span class="catalog-title-tip">&mdash; Tip: Click any row in the table below to view its details and cover.</span>
          </div>
          """,
          unsafe_allow_html=True,
      )

    with cat_right:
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

    # ফুটার বার
    st.markdown(
        """
        <div class="app-footer">
            <span><strong>Departmental Library Management System</strong> &bull; Department of Banking &amp; Insurance, University of Chittagong</span>
            <span>Page 1 of 1</span>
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
