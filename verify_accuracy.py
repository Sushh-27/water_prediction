import streamlit as st
import pandas as pd
import numpy as np

def verify_accuracy_dashboard():
    st.set_page_config(page_title="Accuracy Verification", layout="wide")
    st.title("🎯 Water Quality Accuracy Calculator")
    
    # File upload
    uploaded_file = st.file_uploader("Upload CSV with ph, tds, turb columns", type="csv")
    
    if uploaded_file is not None:
        try:
            # Load and display data
            df = pd.read_csv(uploaded_file)
            st.success(f"✅ Loaded {len(df)} records")
            
            # Show data
            st.subheader("Your Dataset")
            st.dataframe(df)
            
            # Verify required columns
            required_cols = ['ph', 'tds', 'turb']
            if not all(col in df.columns for col in required_cols):
                missing = [col for col in required_cols if col not in df.columns]
                st.error(f"❌ Missing columns: {missing}")
                st.info("Required columns: ph, tds, turb")
                return
            
            # Apply WHO standards
            st.subheader("🔍 Standards Check")
            conditions = (
                ((df['ph'] < 6.5) | (df['ph'] > 8.5)) |
                (df['tds'] > 300) |
                (df['turb'] > 5)
            )
            
            # Create classification
            df['safe_drinking'] = (~conditions).map({True: 'Safe', False: 'Unsafe'})
            
            # Show detailed results
            st.write("Detailed Classification:")
            result_df = df[required_cols + ['safe_drinking']].copy()
            st.dataframe(result_df)
            
            # Calculate accuracy
            safe_count = (df['safe_drinking'] == 'Safe').sum()
            unsafe_count = (df['safe_drinking'] == 'Unsafe').sum()
            total_count = len(df)
            accuracy = (safe_count / total_count) * 100
            
            # Display results
            st.subheader("📊 Accuracy Results")
            
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("✅ Safe Samples", safe_count)
            with col2:
                st.metric("❌ Unsafe Samples", unsafe_count)
            with col3:
                st.metric("📊 Total Samples", total_count)
            with col4:
                st.metric("🎯 Accuracy", f"{accuracy:.1f}%")
            
            # Explanation
            st.info(f"Calculation: {safe_count} safe samples out of {total_count} total samples = {accuracy:.1f}% accuracy")
            
            # Show which samples fail standards
            if unsafe_count > 0:
                st.subheader("⚠️ Samples Not Meeting Standards")
                unsafe_samples = df[df['safe_drinking'] == 'Unsafe']
                violations = []
                
                for idx, row in unsafe_samples.iterrows():
                    issues = []
                    if not (6.5 <= row['ph'] <= 8.5):
                        issues.append(f"pH: {row['ph']:.2f}")
                    if row['tds'] > 300:
                        issues.append(f"TDS: {row['tds']:.1f}")
                    if row['turb'] > 5:
                        issues.append(f"Turbidity: {row['turb']:.2f}")
                    violations.append({
                        'Sample': idx,
                        'Issues': ', '.join(issues)
                    })
                
                st.dataframe(pd.DataFrame(violations))
            
        except Exception as e:
            st.error(f"Error processing file: {str(e)}")
            st.exception(e)
    else:
        st.info("⬆️ Please upload a CSV file to calculate accuracy")
        
        # Show test example
        if st.button("Show Test Example"):
            test_data = pd.DataFrame({
                'ph': [7.2, 6.8, 5.5, 9.1, 7.0],
                'tds': [150, 200, 350, 400, 180],
                'turb': [3.2, 4.1, 6.2, 7.1, 2.8]
            })
            
            conditions = (
                (test_data['ph'].between(6.5, 8.5)) &
                (test_data['tds'] <= 300) &
                (test_data['turb'] <= 5)
            )
            
            test_data['safe_drinking'] = conditions.map({True: 'Safe', False: 'Unsafe'})
            
            safe_count = (test_data['safe_drinking'] == 'Safe').sum()
            total_count = len(test_data)
            accuracy = (safe_count / total_count) * 100
            
            st.write("Test Data:")
            st.dataframe(test_data)
            st.success(f"Test Accuracy: {accuracy:.1f}% ({safe_count}/{total_count})")

def main():
    verify_accuracy_dashboard()

if __name__ == "__main__":
    main()