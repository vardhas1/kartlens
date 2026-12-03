import streamlit as st
import pandas as pd

st.set_page_config(page_title="KartLens", page_icon="🛒", layout="wide")

st.title("🛒 KartLens")
st.markdown("Compare live grocery prices between **Blinkit** and **Zepto** instantly.")

# Load the CSV into memory
@st.cache_data(ttl=3600) 
def load_data():
    try:
        df = pd.read_csv("prices.csv")
        return df
    except FileNotFoundError:
        return pd.DataFrame()

df = load_data()

search_query = st.text_input("Search for a product (e.g., Amul Milk, Lays):")

if search_query:
    if df.empty:
        st.error("No data available yet. Please wait for GitHub to generate the CSV.")
    else:
        # Filter the dataframe (This is what makes it 0.1 seconds fast)
        results = df[df['Category'].str.contains(search_query, case=False)]
        
        if results.empty:
            st.warning("No products found for that search.")
        else:
            st.success(f"Found {len(results)} results instantly!")
            
            # Show the table
            st.dataframe(
                results[['Platform', 'Product', 'Size', 'Price']],
                use_container_width=True,
                hide_index=True
            )