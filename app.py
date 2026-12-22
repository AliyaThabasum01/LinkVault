
import streamlit as st
import pandas as pd
import qrcode
import io
import secrets
import string
from datetime import datetime

st.set_page_config(
    page_title="LinkVault",
    page_icon="🔗",
    layout="wide"
)

# ---------- DESIGN ----------
st.markdown("""
<style>
.stApp {
    background: #0b1020;
    color: #f1f5f9;
}
[data-testid="stSidebar"] {
    background: #111a30;
}
h1, h2, h3 {
    color: #e2e8f0;
}
div.stButton > button {
    background: #7657f6;
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
}
div.stButton > button:hover {
    background: #6042df;
    color: white;
}
.metric-card {
    background: #151f36;
    border: 1px solid #263653;
    padding: 20px;
    border-radius: 14px;
}
.small-muted {
    color: #94a3b8;
}
</style>
""", unsafe_allow_html=True)

# ---------- SESSION DATA ----------
if "links" not in st.session_state:
    st.session_state.links = []

def create_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(secrets.choice(chars) for _ in range(length))

def create_qr(url):
    qr = qrcode.QRCode(box_size=10, border=3)
    qr.add_data(url)
    qr.make(fit=True)
    image = qr.make_image(fill_color="#111827", back_color="white")
    output = io.BytesIO()
    image.save(output, format="PNG")
    output.seek(0)
    return output

# ---------- SIDEBAR ----------
st.sidebar.title("🔗 LinkVault")
st.sidebar.caption("Your links. Organized.")
page = st.sidebar.radio(
    "NAVIGATION",
    ["Dashboard", "Create Link", "My Links", "QR Studio", "Analytics"]
)

st.sidebar.divider()
st.sidebar.caption("LINK MANAGEMENT STUDIO")
st.sidebar.caption("Version 1.0")

# ---------- DASHBOARD ----------
if page == "Dashboard":
    st.title("Welcome to LinkVault 👋")
    st.write("Your personal workspace for managing and organizing links.")

    links = st.session_state.links
    total = len(links)
    clicks = sum(item["clicks"] for item in links)

    c1, c2, c3 = st.columns(3)
    c1.metric("Total Links", total)
    c2.metric("Total Clicks", clicks)
    c3.metric("Categories", len(set(
        item["category"] for item in links
    )) if links else 0)

    st.divider()
    st.subheader("✨ Quick Actions")

    a, b = st.columns(2)
    with a:
        if st.button("➕ Create a New Link", use_container_width=True):
            st.session_state.page = "Create Link"
            st.rerun()
    with b:
        if st.button("📂 View My Links", use_container_width=True):
            st.session_state.page = "My Links"
            st.rerun()

    st.subheader("Recent Links")
    if links:
        for item in links[-5:][::-1]:
            st.markdown(f"**{item['title']}**")
            st.caption(f"{item['url']} • {item['category']}")
    else:
        st.info("No links yet. Create your first link!")

# ---------- CREATE LINK ----------
elif page == "Create Link":
    st.title("➕ Create a Link")
    st.write("Save and organize a URL with a custom short code.")

    with st.form("create_link_form"):
        title = st.text_input("Link Title", placeholder="My Portfolio")
        url = st.text_input("Destination URL", placeholder="https://example.com")
        category = st.selectbox(
            "Category",
            ["Personal", "Work", "Education", "Social Media", "Other"]
        )
        notes = st.text_area("Notes (optional)")
        submitted = st.form_submit_button("Create Link", use_container_width=True)

    if submitted:
        if not title.strip() or not url.strip():
            st.error("Please enter both a title and URL.")
        elif not url.startswith(("http://", "https://")):
            st.error("URL must begin with http:// or https://")
        elif any(x["url"] == url for x in st.session_state.links):
            st.warning("This destination URL is already saved.")
        else:
            st.session_state.links.append({
                "title": title.strip(),
                "url": url.strip(),
                "code": create_code(),
                "category": category,
                "notes": notes,
                "clicks": 0,
                "created": datetime.now().strftime("%d %b %Y")
            })
            st.success("Your link has been saved!")
            st.balloons()

# ---------- MY LINKS ----------
elif page == "My Links":
    st.title("📂 My Links")
    links = st.session_state.links

    if not links:
        st.info("Your link collection is empty.")
    else:
        search = st.text_input("🔍 Search links by title or URL")
        filtered = [
            item for item in links
            if search.lower() in item["title"].lower()
            or search.lower() in item["url"].lower()
        ]

        for item in filtered:
            with st.container(border=True):
                st.subheader(item["title"])
                st.caption(item["url"])
                st.write(
                    f"Category: {item['category']}  |  "
                    f"Code: `{item['code']}`  |  "
                    f"Clicks: {item['clicks']}"
                )
                st.caption(f"Added: {item['created']}")
                if item["notes"]:
                    st.write(item["notes"])

                col1, col2 = st.columns(2)
                with col1:
                    if st.button("Open Destination", key="open_" + item["code"]):
                        item["clicks"] += 1
                        st.markdown(
                            f'<meta http-equiv="refresh" content="0;url={item["url"]}">',
                            unsafe_allow_html=True
                        )
                with col2:
                    if st.button("Delete", key="delete_" + item["code"]):
                        st.session_state.links.remove(item)
                        st.rerun()

        if filtered:
            df = pd.DataFrame(filtered)
            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "⬇️ Export Links as CSV",
                csv,
                "linkvault_links.csv",
                "text/csv"
            )

# ---------- QR STUDIO ----------
elif page == "QR Studio":
    st.title("📱 QR Code Studio")
    st.write("Generate downloadable QR codes for your saved links.")

    links = st.session_state.links
    if not links:
        st.info("Create a link first to generate its QR code.")
    else:
        selected = st.selectbox(
            "Select a link",
            links,
            format_func=lambda x: x["title"]
        )
        st.write(f"Destination: {selected['url']}")
        qr_image = create_qr(selected["url"])
        st.image(qr_image, width=240)
        st.download_button(
            "⬇️ Download QR Code",
            qr_image.getvalue(),
            file_name=f"{selected['code']}_QR.png",
            mime="image/png"
        )

# ---------- ANALYTICS ----------
elif page == "Analytics":
    st.title("📊 Link Analytics")
    links = st.session_state.links

    if not links:
        st.info("Analytics will appear once you create links.")
    else:
        df = pd.DataFrame(links)
        st.metric("Total saved links", len(df))
        st.metric("Total recorded opens", int(df["clicks"].sum()))

        st.subheader("Links by Category")
        st.bar_chart(df["category"].value_counts())

        st.subheader("Top Links by Recorded Opens")
        top = df.sort_values("clicks", ascending=False)
        st.dataframe(
            top[["title", "category", "clicks"]],
            use_container_width=True,
            hide_index=True
        )

st.sidebar.divider()
st.sidebar.caption("Built with Streamlit ❤️")
