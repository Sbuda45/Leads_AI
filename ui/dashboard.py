"""
Streamlit dashboard for SmartLead.
Provides a web UI for viewing and managing lead summaries.
"""
import streamlit as st
import sys
from pathlib import Path

# Add parent directory to path to import src modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.app import SmartLeadApp
from src.database import LeadDatabase
import pandas as pd
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="SmartLead Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'app' not in st.session_state:
    st.session_state.app = None

# Initialize app
@st.cache_resource
def init_app(db_path="data/leads.db", model_type="transformers"):
    """Initialize the SmartLead app (cached)."""
    return SmartLeadApp(db_path=db_path, model_type=model_type)

def main():
    """Main dashboard function."""
    st.title("📊 SmartLead Dashboard")
    st.markdown("**AI-Powered Lead Summarizer** - View and manage your processed leads")
    
    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        db_path = st.text_input("Database Path", value="data/leads.db")
        model_type = st.selectbox("Model Type", ["transformers", "ollama"], index=0)
        
        if st.button("Initialize App"):
            try:
                st.session_state.app = init_app(db_path=db_path, model_type=model_type)
                st.success("App initialized successfully!")
            except Exception as e:
                st.error(f"Error initializing app: {e}")
        
        st.markdown("---")
        st.markdown("### 📝 Process New Lead")
        
        with st.form("new_lead_form"):
            lead_text = st.text_area("Enter lead text/email:", height=200)
            submit = st.form_submit_button("Process Lead")
            
            if submit and lead_text:
                if st.session_state.app is None:
                    st.session_state.app = init_app(db_path=db_path, model_type=model_type)
                
                with st.spinner("Processing lead..."):
                    try:
                        result = st.session_state.app.process_lead(lead_text)
                        st.success(f"Lead processed successfully! ID: {result['id']}")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error processing lead: {e}")
    
    # Main content
    if st.session_state.app is None:
        st.info("👈 Please initialize the app from the sidebar to get started.")
        return
    
    # Tabs for different views
    tab1, tab2, tab3, tab4 = st.tabs(["📋 All Leads", "📊 Statistics", "🔍 Search", "📤 Import"])
    
    with tab1:
        st.header("All Processed Leads")
        
        # Get all leads
        try:
            leads = st.session_state.app.get_all_leads()
            
            if not leads:
                st.info("No leads processed yet. Add a lead using the sidebar form.")
            else:
                # Display filters
                col1, col2 = st.columns(2)
                
                with col1:
                    categories = ['All'] + list(set(lead.get('category') for lead in leads if lead.get('category')))
                    selected_category = st.selectbox("Filter by Category", categories)
                
                with col2:
                    sentiments = ['All'] + list(set(lead.get('sentiment') for lead in leads if lead.get('sentiment')))
                    selected_sentiment = st.selectbox("Filter by Sentiment", sentiments)
                
                # Filter leads
                filtered_leads = leads
                if selected_category != 'All':
                    filtered_leads = [l for l in filtered_leads if l.get('category') == selected_category]
                if selected_sentiment != 'All':
                    filtered_leads = [l for l in filtered_leads if l.get('sentiment') == selected_sentiment]
                
                st.metric("Total Leads", len(filtered_leads))
                
                # Display leads
                for lead in filtered_leads:
                    with st.expander(
                        f"Lead #{lead['id']} - {lead.get('name', 'Unknown')} | "
                        f"{lead.get('category', 'N/A').upper()} | "
                        f"{lead.get('sentiment', 'N/A').upper()}"
                    ):
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.markdown(f"**Name:** {lead.get('name', 'N/A')}")
                            st.markdown(f"**Email:** {lead.get('email', 'N/A')}")
                            st.markdown(f"**Company:** {lead.get('company', 'N/A')}")
                        
                        with col2:
                            st.markdown(f"**Category:** {lead.get('category', 'N/A')}")
                            st.markdown(f"**Sentiment:** {lead.get('sentiment', 'N/A')}")
                            st.markdown(f"**Created:** {lead.get('created_at', 'N/A')}")
                        
                        st.markdown("**Summary:**")
                        st.write(lead.get('summary', 'N/A'))
                        
                        with st.expander("View Raw Text"):
                            st.text(lead.get('raw_text', 'N/A'))
        except Exception as e:
            st.error(f"Error loading leads: {e}")
    
    with tab2:
        st.header("Statistics Dashboard")
        
        try:
            stats = st.session_state.app.get_statistics()
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Leads", stats.get('total_leads', 0))
            
            with col2:
                st.metric("Categories", len(stats.get('by_category', {})))
            
            with col3:
                st.metric("Sentiments", len(stats.get('by_sentiment', {})))
            
            # Category distribution
            if stats.get('by_category'):
                st.subheader("Leads by Category")
                category_df = pd.DataFrame(
                    list(stats['by_category'].items()),
                    columns=['Category', 'Count']
                )
                st.bar_chart(category_df.set_index('Category'))
            
            # Sentiment distribution
            if stats.get('by_sentiment'):
                st.subheader("Leads by Sentiment")
                sentiment_df = pd.DataFrame(
                    list(stats['by_sentiment'].items()),
                    columns=['Sentiment', 'Count']
                )
                st.bar_chart(sentiment_df.set_index('Sentiment'))
        except Exception as e:
            st.error(f"Error loading statistics: {e}")
    
    with tab3:
        st.header("Search Leads")
        
        search_query = st.text_input("Search in summaries, names, emails, or companies:")
        
        if search_query:
            try:
                leads = st.session_state.app.get_all_leads()
                search_lower = search_query.lower()
                
                filtered = [
                    lead for lead in leads
                    if (search_lower in lead.get('summary', '').lower() or
                        search_lower in lead.get('name', '').lower() or
                        search_lower in lead.get('email', '').lower() or
                        search_lower in lead.get('company', '').lower())
                ]
                
                st.write(f"Found {len(filtered)} matching leads")
                
                for lead in filtered:
                    with st.expander(f"Lead #{lead['id']} - {lead.get('name', 'Unknown')}"):
                        st.json(lead)
            except Exception as e:
                st.error(f"Error searching: {e}")
    
    with tab4:
        st.header("Import Leads from File")
        
        uploaded_file = st.file_uploader("Upload JSON file with leads", type=['json'])
        
        if uploaded_file is not None:
            if st.button("Process File"):
                try:
                    import json
                    import tempfile
                    
                    # Save uploaded file temporarily
                    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.json') as f:
                        json.dump(json.load(uploaded_file), f)
                        temp_path = f.name
                    
                    with st.spinner("Processing leads from file..."):
                        results = st.session_state.app.process_leads_from_file(temp_path)
                        st.success(f"Successfully processed {len(results)} leads!")
                        st.rerun()
                except Exception as e:
                    st.error(f"Error processing file: {e}")


if __name__ == '__main__':
    main()


