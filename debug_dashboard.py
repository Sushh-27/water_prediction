import streamlit as st
import pandas as pd
import numpy as np

st.title("🔍 Debug Water Quality Calculator")

# File upload
uploaded_file = st.file_uploader("Upload CSV file", type="csv")

if uploaded_file is not None:
    try:
        # Read file
        df = pd.read_csv(uploaded_file)
        st.success("✅ File loaded successfully")
        
        # Show file info
        st.subheader("File Information")
        st.write(f"Rows: {len(df)}")
        st.write(f"Columns: {list(df.columns)}")
        st.write("Data types:")
        st.write(df.dtypes)
        
        # Show first few rows
        st.subheader("First 5 rows")
        st.dataframe(df.head())
        
        # Check required columns
        required = ['ph', 'tds', 'turb']
        missing = [col for col in required if col not in df.columns]
        
        if missing:
            st.error(f"Missing columns: {missing}")
        else:
            st.success("✅ All required columns present")
            
            # Apply standards
            st.subheader("Standards Check")
            conditions = (
                ((df['ph'] < 6.5) | (df['ph'] > 8.5)) |
                (df['tds'] > 300) |
                (df['turb'] > 5)
            )
            
            # Show individual checks
            df_check = df[required].copy()
            df_check['ph_outside_range'] = (df['ph'] < 6.5) | (df['ph'] > 8.5)
            df_check['tds_too_high'] = df['tds'] > 300
            df_check['turb_too_high'] = df['turb'] > 5
            df_check['unsafe'] = conditions
            df_check['safe'] = ~conditions
            
            st.write("Detailed checks:")
            st.dataframe(df_check)
            
            # Calculate accuracy
            safe_count = conditions.sum()
            total_count = len(df)
            accuracy = (safe_count / total_count) * 100
            
            st.subheader("🎯 Results")
            st.metric("Safe Samples", safe_count)
            st.metric("Total Samples", total_count)
            st.metric("Accuracy", f"{accuracy:.1f}%")
            
            st.success(f"Calculation: {safe_count}/{total_count} = {accuracy:.1f}%")
            
    except Exception as e:
        st.error(f"Error: {str(e)}")
        st.write("Error details:")
        st.exception(e)
else:
    st.info("Please upload a CSV file")

# Test with sample data button
if st.button("Test with sample data"):
    sample_data = pd.DataFrame({
        'ph': [7.2, 6.8, 5.5, 9.1],
        'tds': [150, 200, 350, 400],
        'turb': [3.2, 4.1, 6.2, 7.1]
    })
    
    conditions = (
        (sample_data['ph'].between(6.5, 8.5)) &
        (sample_data['tds'] <= 300) &
        (sample_data['turb'] <= 5)
    )
    
    safe_count = conditions.sum()
    total_count = len(sample_data)
    accuracy = (safe_count / total_count) * 100
    
    st.write("Sample data:")
    st.dataframe(sample_data)
    st.write(f"Safe: {safe_count}, Total: {total_count}, Accuracy: {accuracy:.1f}%")