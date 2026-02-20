import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from h2o_water_model import WaterQualityH2OModel

def enhanced_h2o_dashboard():
    st.set_page_config(page_title="💧 Water Quality H2O Dashboard", layout="wide")
    st.title("💧 Water Quality Prediction with H2O AutoML")
    
    # Initialize H2O model
    if 'h2o_model' not in st.session_state:
        st.session_state.h2o_model = WaterQualityH2OModel()
    
    # File upload
    uploaded_file = st.file_uploader("Upload CSV with ph, tds, turb columns", type="csv")
    
    if uploaded_file is not None:
        try:
            # Load data
            df = pd.read_csv(uploaded_file)
            st.success(f"✅ Loaded {len(df)} records")
            
            # Validate required columns
            required_cols = ['ph', 'tds', 'turb']
            if not all(col in df.columns for col in required_cols):
                missing = [col for col in required_cols if col not in df.columns]
                st.error(f"❌ Missing columns: {missing}")
                return
            
            # Show data preview
            st.subheader("Dataset Preview")
            st.dataframe(df.head(10))
            
            # Rule-based classification
            st.subheader("📋 Rule-Based Classification")
            conditions = (
                ((df['ph'] < 6.5) | (df['ph'] > 8.5)) |
                (df['tds'] > 300) |
                (df['turb'] > 5)
            )
            df['rule_based_safe'] = (~conditions).map({True: 'Safe', False: 'Unsafe'})
            
            # H2O AutoML prediction (if model is trained)
            st.subheader("🤖 H2O AutoML Prediction")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("Train H2O Model"):
                    with st.spinner("Training H2O AutoML model..."):
                        try:
                            leaderboard = st.session_state.h2o_model.train_model(df)
                            st.success("✅ H2O Model trained successfully!")
                            st.write("Leaderboard:")
                            st.dataframe(leaderboard)
                        except Exception as e:
                            st.error(f"Training failed: {str(e)}")
                
                if st.session_state.h2o_model.is_trained:
                    if st.button("Make H2O Predictions"):
                        try:
                            h2o_predictions = st.session_state.h2o_model.predict(df)
                            df['h2o_prediction'] = h2o_predictions['predict'].map({0: 'Unsafe', 1: 'Safe'})
                            df['h2o_probability'] = h2o_predictions['p1']
                            st.success("✅ H2O predictions generated!")
                        except Exception as e:
                            st.error(f"Prediction failed: {str(e)}")
            
            # Display results
            st.subheader("📊 Comparison Results")
            
            # Rule-based results
            rule_safe = (df['rule_based_safe'] == 'Safe').sum()
            rule_unsafe = (df['rule_based_safe'] == 'Unsafe').sum()
            rule_accuracy = (rule_safe / len(df)) * 100
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.metric("✅ Rule-Based Safe", rule_safe)
                st.metric("❌ Rule-Based Unsafe", rule_unsafe)
                st.metric("🎯 Rule Accuracy", f"{rule_accuracy:.1f}%")
            
            # H2O results (if available)
            if 'h2o_prediction' in df.columns:
                h2o_safe = (df['h2o_prediction'] == 'Safe').sum()
                h2o_unsafe = (df['h2o_prediction'] == 'Unsafe').sum()
                h2o_accuracy = (h2o_safe / len(df)) * 100
                
                with col2:
                    st.metric("✅ H2O Safe", h2o_safe)
                    st.metric("❌ H2O Unsafe", h2o_unsafe)
                    st.metric("🎯 H2O Accuracy", f"{h2o_accuracy:.1f}%")
                
                # Comparison chart
                comparison_data = pd.DataFrame({
                    'Method': ['Rule-Based', 'H2O AutoML'],
                    'Safe': [rule_safe, h2o_safe],
                    'Unsafe': [rule_unsafe, h2o_unsafe],
                    'Accuracy': [rule_accuracy, h2o_accuracy]
                })
                
                st.subheader("⚖️ Method Comparison")
                st.dataframe(comparison_data)
                
                # Visualization
                fig = go.Figure(data=[
                    go.Bar(name='Safe', x=comparison_data['Method'], y=comparison_data['Safe'], marker_color='green'),
                    go.Bar(name='Unsafe', x=comparison_data['Method'], y=comparison_data['Unsafe'], marker_color='red')
                ])
                fig.update_layout(barmode='group', title='Safe vs Unsafe Comparison')
                st.plotly_chart(fig, use_container_width=True)
            
            # Show detailed results
            st.subheader("🔍 Detailed Results")
            result_cols = ['ph', 'tds', 'turb', 'rule_based_safe']
            if 'h2o_prediction' in df.columns:
                result_cols.extend(['h2o_prediction', 'h2o_probability'])
            
            st.dataframe(df[result_cols])
            
        except Exception as e:
            st.error(f"Error processing file: {str(e)}")
    else:
        st.info("⬆️ Please upload a CSV file to analyze water quality")
        
        # Show example
        if st.button("Show Example Data"):
            example_data = pd.DataFrame({
                'ph': [7.2, 6.8, 5.5, 9.1, 7.0],
                'tds': [150, 200, 350, 400, 180],
                'turb': [3.2, 4.1, 6.2, 7.1, 2.8]
            })
            st.write("Example Dataset:")
            st.dataframe(example_data)

def main():
    enhanced_h2o_dashboard()

if __name__ == "__main__":
    main()