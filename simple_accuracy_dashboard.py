import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

def simple_accuracy_dashboard():
    st.set_page_config(page_title="Water Quality Accuracy", layout="wide")
    
    st.title("💧 Water Quality Accuracy Dashboard")
    
    # File upload
    uploaded_file = st.file_uploader("Upload CSV with ph, tds, turb columns", type="csv")
    
    if uploaded_file is not None:
        try:
            # Load data
            df = pd.read_csv(uploaded_file)
            st.success(f"✅ Loaded {len(df)} records")
            
            # Show data preview
            st.subheader("Data Preview")
            st.dataframe(df.head())
            
            # Check required columns
            required_cols = ['ph', 'tds', 'turb']
            missing_cols = [col for col in required_cols if col not in df.columns]
            
            if missing_cols:
                st.error(f"❌ Missing columns: {missing_cols}")
                st.info("Required columns: ph, tds, turb")
                return
            
            # Apply standards and calculate accuracy
            conditions = (
                ((df['ph'] < 6.5) | (df['ph'] > 8.5)) |
                (df['tds'] > 300) |
                (df['turb'] > 5)
            )
            
            df['safe_drinking'] = (~conditions).map({True: 'Safe', False: 'Unsafe'})
            
            # Calculate metrics
            safe_count = (df['safe_drinking'] == 'Safe').sum()
            unsafe_count = (df['safe_drinking'] == 'Unsafe').sum()
            total_count = len(df)
            accuracy = (safe_count / total_count) * 100
            
            # Display main metrics
            st.subheader("🎯 Water Quality Results")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("✅ Safe", safe_count)
            with col2:
                st.metric("❌ Unsafe", unsafe_count)
            with col3:
                st.metric("📊 Total", total_count)
            with col4:
                st.metric("🎯 Accuracy", f"{accuracy:.1f}%")
            
            # Show detailed breakdown
            st.subheader("📋 Detailed Analysis")
            
            # Safety chart
            fig = go.Figure(data=[
                go.Bar(
                    x=['Safe', 'Unsafe'],
                    y=[safe_count, unsafe_count],
                    marker_color=['green', 'red'],
                    text=[f'{safe_count} ({accuracy:.1f}%)', f'{unsafe_count} ({100-accuracy:.1f}%)'],
                    textposition='auto'
                )
            ])
            fig.update_layout(
                title="Safe vs Unsafe Distribution",
                height=300,
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Show classified data
            st.subheader("🔍 Classified Results")
            result_df = df[['ph', 'tds', 'turb', 'safe_drinking']].copy()
            st.dataframe(result_df)
            
            # Accuracy explanation
            st.info(f"📊 Accuracy calculation: {safe_count} safe samples out of {total_count} total samples = {accuracy:.1f}%")
            
        except Exception as e:
            st.error(f"Error processing file: {str(e)}")
    else:
        st.info("⬆️ Please upload a CSV file to analyze water quality")

def main():
    simple_accuracy_dashboard()

if __name__ == "__main__":
    main()