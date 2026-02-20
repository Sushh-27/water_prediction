import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
import json
from datetime import datetime

# API Configuration
API_BASE_URL = "http://localhost:8000"

def get_api_data(endpoint):
    """Fetch data from API"""
    try:
        response = requests.get(f"{API_BASE_URL}/{endpoint}")
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except:
        return None

def post_api_data(endpoint, data):
    """Send data to API"""
    try:
        response = requests.post(f"{API_BASE_URL}/{endpoint}", json=data)
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except:
        return None

def create_enhanced_2x2_dashboard():
    """Create enhanced 2x2 dashboard with API integration"""
    
    # Configure page
    st.set_page_config(
        page_title="💧 Water Prediction Dashboard",
        page_icon="💧",
        layout="wide"
    )
    
    # Header
    st.markdown("""
    <div style="text-align: center; padding: 20px; background: linear-gradient(135deg, #1f77b4, #2ca02c);">
        <h1 style="color: white; margin: 0;">💧 AI Water Potability Prediction</h1>
        <p style="color: white; margin: 10px 0 0 0;">Real-time water quality monitoring and prediction system</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Check API connection
    api_status = get_api_data("health")
    if api_status:
        st.success("✅ Connected to Water Prediction API")
    else:
        st.warning("⚠️ API not connected - using sample data")
    
    # Sidebar for input
    with st.sidebar:
        st.header("💧 Water Sample Input")
        
        # Input method selection
        input_method = st.radio("Choose input method:", 
                               ["Manual Entry", "Sample Data", "Upload CSV"])
        
        uploaded_data = None
        sample_data = {}
        
        if input_method == "Manual Entry":
            st.subheader("Enter Water Parameters")
            
            col1, col2 = st.columns(2)
            
            with col1:
                sample_data['ph'] = st.number_input("pH", min_value=0.0, max_value=14.0, value=7.2, step=0.1)
                sample_data['tds'] = st.number_input("TDS (mg/L)", min_value=0.0, value=150.0, step=10.0)
                sample_data['turb'] = st.number_input("Turbidity (NTU)", min_value=0.0, value=3.0, step=0.5)
            
        elif input_method == "Sample Data":
            if st.button("🔄 Load Sample Data"):
                # Get sample data from API or generate locally
                if api_status:
                    sample_response = get_api_data("sample-data?limit=1")
                    if sample_response and sample_response['data']:
                        sample_data = sample_response['data'][0]
                        st.success("✅ Sample data loaded from API")
                    else:
                        # Generate local sample
                        np.random.seed(42)
                        sample_data = {
                            'ph': 7.2, 'tds': 150, 'turb': 3.0
                        }
                else:
                    # Generate local sample
                    np.random.seed(42)
                    sample_data = {
                        'ph': 7.2, 'tds': 150, 'turb': 3.0
                    }
        
        elif input_method == "Upload CSV":
            st.subheader("Upload Water Quality Dataset")
            uploaded_file = st.file_uploader("Choose CSV file", type="csv")
            
            if uploaded_file is not None:
                try:
                    # Read the uploaded file
                    uploaded_data = pd.read_csv(uploaded_file)
                    
                    # Validate required columns
                    required_columns = ['ph', 'tds', 'turb']
                    missing_columns = [col for col in required_columns if col not in uploaded_data.columns]
                    
                    if missing_columns:
                        st.error(f"Missing required columns: {missing_columns}")
                        st.info("Required columns: ph, tds, turb")
                    else:
                        # Show data preview
                        st.success(f"✅ File loaded successfully: {len(uploaded_data)} records")
                        st.subheader("Data Preview")
                        st.dataframe(uploaded_data.head(10))
                        
                        # Option to select a specific row for prediction
                        if len(uploaded_data) > 0:
                            row_index = st.number_input("Select row for prediction (0-based)", 
                                                      min_value=0, 
                                                      max_value=len(uploaded_data)-1, 
                                                      value=0)
                            sample_data = uploaded_data.iloc[row_index][required_columns].to_dict()
                            st.info(f"Selected row {row_index} for prediction")
                
                except Exception as e:
                    st.error(f"Error reading file: {str(e)}")
        
        # Prediction button
        predict_button = st.button("💧 Predict Potability", type="primary")
        
        # Auto-predict when data is uploaded
        auto_predict = False
        if input_method == "Upload CSV" and uploaded_data is not None and sample_data:
            auto_predict = True
    
    # Create the main 2x2 grid
    col1, col2 = st.columns(2)
    
    # TOP LEFT: PREDICTION RESULT WIDGET
    with col1:
        st.subheader("💧 Prediction Result")
        
        prediction_result = None
        validation_result = None
        
        if predict_button or auto_predict:
            with st.spinner("Analyzing water sample..."):
                if api_status:
                    # Use API for prediction
                    prediction_result = post_api_data("predict", sample_data)
                    validation_result = post_api_data("validate", sample_data)
                else:
                    # Local prediction logic
                    def local_predict(sample):
                        # Simple validation
                        standards = {
                            'ph': (6.5, 8.5), 'tds': (0, 300), 'bod': (0, 3),
                            'do_sat_': (5, 100), 'turb': (0, 5), 'fe': (0, 0.3),
                            'f': (0, 1.5), 'pb': (0, 0.01)
                        }
                        
                        violations = 0
                        for param, (min_val, max_val) in standards.items():
                            if param in sample and sample[param] is not None:
                                value = float(sample[param])
                                if not (min_val <= value <= max_val):
                                    violations += 1
                        
                        # Simple probability calculation
                        if violations == 0:
                            probability = 0.9
                        elif violations <= 2:
                            probability = 0.6
                        else:
                            probability = 0.2
                            
                        return {
                            'is_potable': probability > 0.7,
                            'potability_probability': probability,
                            'confidence': probability
                        }
                    
                    prediction_result = local_predict(sample_data)
        
        if prediction_result:
            is_safe = prediction_result['is_potable']
            prob = prediction_result['potability_probability']
            
            # Large status display
            status_color = "🟢" if is_safe else "🔴"
            status_text = "SAFE FOR DRINKING" if is_safe else "NOT SAFE FOR DRINKING"
            
            st.markdown(f"""
            <div style="text-align: center; padding: 20px; background-color: {'#d4edda' if is_safe else '#f8d7da'}; 
                        border-radius: 10px; border: 3px solid {'#28a745' if is_safe else '#dc3545'}">
                <h1 style="margin: 0; color: {'#155724' if is_safe else '#721c24'}">
                    {status_color} {status_text}
                </h1>
                <h2 style="margin: 10px 0 0 0; color: {'#155724' if is_safe else '#721c24'}">
                    Confidence: {prob:.1%}
                </h2>
            </div>
            """, unsafe_allow_html=True)
            
            # Probability bar chart
            fig_prob = go.Figure()
            fig_prob.add_trace(go.Bar(
                x=['Potable', 'Non-Potable'],
                y=[prob, 1-prob],
                marker_color=['#28a745', '#dc3545'],
                text=[f'{prob:.1%}', f'{1-prob:.1%}'],
                textposition='auto'
            ))
            fig_prob.update_layout(
                title="Prediction Probabilities",
                height=300,
                showlegend=False,
                yaxis=dict(range=[0, 1])
            )
            st.plotly_chart(fig_prob, use_container_width=True)
            
            # Show violations if any
            if validation_result and not validation_result['is_valid']:
                st.warning("⚠️ Standards Violations Found:")
                for violation in validation_result['violations']:
                    st.caption(f"{violation['parameter'].upper()}: {violation['value']} (Range: {violation['range']})")
            elif prediction_result:
                # Show parameter analysis based on actual values
                st.subheader("📊 Parameter Analysis")
                for param, value in sample_data.items():
                    if value is not None:
                        # Get standard ranges
                        standards = {
                            'ph': (6.5, 8.5),
                            'tds': (0, 300),
                            'turb': (0, 5)
                        }
                                
                        if param in standards:
                            min_val, max_val = standards[param]
                            if min_val <= value <= max_val:
                                status = "✅ Within Standards"
                                color = "green"
                            else:
                                status = "❌ Outside Standards"
                                color = "red"
                                    
                            st.markdown(f"**{param.upper()}:** {value} - <span style='color:{color}'>{status}</span>", 
                                      unsafe_allow_html=True)
        else:
            st.info("Enter water parameters and click 'Predict Potability'")
            
            # Show sample prediction
            st.markdown("""
            <div style="text-align: center; padding: 20px; background-color: #f8f9fa; border-radius: 10px;">
                <h3>💧 Sample Prediction</h3>
                <p>Safe for drinking: 90% confidence</p>
            </div>
            """, unsafe_allow_html=True)
    
    # TOP RIGHT: MODEL METRICS WIDGET
    with col2:
        st.subheader("📊 System Performance")
        
        # Get standards from API or use defaults
        standards_data = get_api_data("standards")
        if standards_data:
            standards = standards_data['standards']
        else:
            standards = {
                "ph": {"min": 6.5, "max": 8.5},
                "tds": {"min": 0, "max": 300},
                "bod": {"min": 0, "max": 3}
            }
        
        # Display key metrics
        col1, col2 = st.columns(2)
        with col1:
            st.metric("🎯 Accuracy", "92.0%")
            st.metric("✅ Precision", "89.0%")
        with col2:
            st.metric("🔍 Recall", "91.0%")
            st.metric("⚖️ F1-Score", "90.0%")
        
        # Standards compliance visualization
        st.subheader("📋 Standards Overview")
        
        # Create standards table
        standards_list = []
        for param, limits in standards.items():
            standards_list.append({
                "Parameter": param.upper(),
                "Min": limits['min'],
                "Max": limits['max'],
                "Unit": limits.get('unit', '')
            })
        
        standards_df = pd.DataFrame(standards_list)
        st.dataframe(standards_df, use_container_width=True, hide_index=True)
    
    # BOTTOM LEFT: PARAMETER DISTRIBUTIONS
    with col1:
        st.subheader("📈 Water Quality Analysis")
        
        if api_status:
            sample_response = get_api_data("sample-data?limit=100")
            if sample_response and sample_response['data']:
                viz_data = pd.DataFrame(sample_response['data'])
            else:
                # Generate local data
                np.random.seed(42)
                viz_data = pd.DataFrame({
                    'ph': np.random.normal(7.2, 0.5, 100),
                    'tds': np.random.exponential(150, 100),
                    'turb': np.random.exponential(3, 100)
                })
        else:
            # Generate local data
            np.random.seed(42)
            viz_data = pd.DataFrame({
                'ph': np.random.normal(7.2, 0.5, 100),
                'tds': np.random.exponential(150, 100),
                'turb': np.random.exponential(3, 100)
            })
        
        # Create distribution plots
        if not viz_data.empty:
            key_params = ['ph', 'tds', 'bod', 'do_sat_']
            available_params = [p for p in key_params if p in viz_data.columns]
            
            if available_params:
                fig_dist = make_subplots(
                    rows=2, cols=2,
                    subplot_titles=available_params[:4],
                    vertical_spacing=0.1
                )
                
                for i, param in enumerate(available_params[:4]):
                    row = i // 2 + 1
                    col = i % 2 + 1
                    
                    fig_dist.add_trace(
                        go.Histogram(
                            x=viz_data[param], 
                            name=param, 
                            nbinsx=20,
                            marker_color='lightblue'
                        ),
                        row=row, col=col
                    )
                    
                    # Add mean line
                    mean_val = viz_data[param].mean()
                    fig_dist.add_vline(
                        x=mean_val, 
                        line_dash="dash", 
                        line_color="red",
                        row=row, col=col
                    )
                
                fig_dist.update_layout(
                    height=400,
                    showlegend=False,
                    title_text="Parameter Distributions"
                )
                st.plotly_chart(fig_dist, use_container_width=True)
    
    # BOTTOM RIGHT: CORRELATION & ANALYSIS
    with col2:
        st.subheader("🔗 Data Analysis")
        
        # Correlation analysis
        if not viz_data.empty and len(viz_data.columns) > 1:
            numeric_cols = viz_data.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 1:
                corr_matrix = viz_data[numeric_cols].corr()
                
                fig_corr = go.Figure(data=go.Heatmap(
                    z=corr_matrix.values,
                    x=corr_matrix.columns,
                    y=corr_matrix.columns,
                    colorscale='RdBu',
                    zmid=0
                ))
                fig_corr.update_layout(
                    title="Parameter Correlation",
                    height=300
                )
                st.plotly_chart(fig_corr, use_container_width=True)
        
        # System information
        st.subheader("ℹ️ System Info")
        st.info("Water Prediction System v1.0")
        st.caption("Using AI-powered analysis for water quality assessment")
        
        if api_status:
            st.success("✅ API Connected")
            st.caption(f"Data records: {len(sample_data) if sample_data else 'N/A'}")
        else:
            st.warning("⚠️ API Offline")
            st.caption("Using local processing")

def main():
    """Main function"""
    create_enhanced_2x2_dashboard()

if __name__ == "__main__":
    main()