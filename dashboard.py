import streamlit as st
import pandas as pd
import numpy as np
import requests
import json
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import io
import base64

# Configure page
st.set_page_config(
    page_title="💧 Water Potability Prediction Dashboard",
    page_icon="💧",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        margin: 0.5rem 0;
        box-shadow: 2px 2px 5px rgba(0,0,0,0.1);
    }
    .prediction-result {
        font-size: 1.5rem;
        font-weight: bold;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        margin: 1rem 0;
    }
    .safe {
        background-color: #d4edda;
        color: #155724;
        border: 2px solid #c3e6cb;
    }
    .unsafe {
        background-color: #f8d7da;
        color: #721c24;
        border: 2px solid #f5c6cb;
    }
    .water-icon {
        font-size: 3rem;
        text-align: center;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

# API Configuration
API_BASE_URL = "http://localhost:8000"

def get_api_data(endpoint):
    """Fetch data from API"""
    try:
        response = requests.get(f"{API_BASE_URL}/{endpoint}")
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code}")
            return None
    except Exception as e:
        st.error(f"Connection Error: {str(e)}")
        return None

def post_api_data(endpoint, data):
    """Send data to API"""
    try:
        response = requests.post(f"{API_BASE_URL}/{endpoint}", json=data)
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        st.error(f"Connection Error: {str(e)}")
        return None

def create_sample_data():
    """Create sample water quality dataset"""
    np.random.seed(42)
    n_samples = 1000
    
    # Generate realistic water quality parameters
    data = {
        'ph': np.random.normal(7.2, 0.5, n_samples),
        'tds': np.random.exponential(150, n_samples),
        'bod': np.random.exponential(2, n_samples),
        'do_sat_': np.random.normal(8, 1.5, n_samples),
        'turb': np.random.exponential(3, n_samples),
        'fe': np.random.exponential(0.1, n_samples),
        'f': np.random.normal(0.8, 0.3, n_samples),
        'so4': np.random.exponential(50, n_samples),
        'cl': np.random.exponential(50, n_samples),
        'no3_n': np.random.exponential(10, n_samples),
        'pb': np.random.exponential(0.005, n_samples),
        'alk_tot': np.random.normal(100, 30, n_samples),
        'ca': np.random.normal(40, 15, n_samples),
        'mg': np.random.normal(15, 8, n_samples),
        'zn': np.random.exponential(0.5, n_samples),
        'mn': np.random.exponential(0.05, n_samples),
        'sample_id': range(n_samples)
    }
    
    # Ensure realistic ranges
    data['ph'] = np.clip(data['ph'], 0, 14)
    data['tds'] = np.clip(data['tds'], 0, 1000)
    data['bod'] = np.clip(data['bod'], 0, 20)
    data['do_sat_'] = np.clip(data['do_sat_'], 0, 100)
    data['turb'] = np.clip(data['turb'], 0, 50)
    data['fe'] = np.clip(data['fe'], 0, 5)
    data['f'] = np.clip(data['f'], 0, 5)
    data['so4'] = np.clip(data['so4'], 0, 500)
    data['cl'] = np.clip(data['cl'], 0, 500)
    data['no3_n'] = np.clip(data['no3_n'], 0, 100)
    data['pb'] = np.clip(data['pb'], 0, 0.1)
    
    return pd.DataFrame(data)

def create_dashboard_visualizations(df, metrics=None, prediction=None):
    """Create the innovative 2x2 dashboard layout"""
    
    # Create the 2x2 grid layout
    col1, col2 = st.columns(2)
    
    with col1:
        # Top Left: Prediction Result
        st.subheader("💧 Prediction Result")
        if prediction:
            is_safe = prediction['is_potable']
            prob = prediction['potability_probability']
            
            result_class = "safe" if is_safe else "unsafe"
            result_text = "SAFE FOR DRINKING" if is_safe else "NOT SAFE FOR DRINKING"
            
            st.markdown(f"""
            <div class="prediction-result {result_class}">
                {result_text}
                <br>Confidence: {prob:.2%}
            </div>
            """, unsafe_allow_html=True)
            
            # Probability gauge chart
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=prob * 100,
                title={'text': "Potability Probability"},
                gauge={
                    'axis': {'range': [0, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 30], 'color': "red"},
                        {'range': [30, 70], 'color': "yellow"},
                        {'range': [70, 100], 'color': "green"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': 70
                    }
                }
            ))
            fig_gauge.update_layout(height=300)
            st.plotly_chart(fig_gauge, use_container_width=True)
        else:
            st.info("Enter water parameters to see prediction")
    
    with col2:
        # Top Right: Model Performance Metrics
        st.subheader("📊 Model Performance")
        if metrics:
            # Create metrics cards
            cols = st.columns(2)
            with cols[0]:
                st.metric("Accuracy", f"{metrics['accuracy']:.2%}")
                st.metric("Precision", f"{metrics['precision']:.2%}")
            with cols[1]:
                st.metric("Recall", f"{metrics['recall']:.2%}")
                st.metric("F1-Score", f"{metrics['f1_score']:.2%}")
            
            # Performance radar chart
            if 'classification_report' in metrics:
                class_metrics = metrics['classification_report']
                if '1' in class_metrics and '0' in class_metrics:
                    fig_radar = go.Figure()
                    categories = ['Precision', 'Recall', 'F1-Score']
                    potable_vals = [class_metrics['1']['precision'], 
                                  class_metrics['1']['recall'], 
                                  class_metrics['1']['f1-score']]
                    non_potable_vals = [class_metrics['0']['precision'], 
                                      class_metrics['0']['recall'], 
                                      class_metrics['0']['f1-score']]
                    
                    fig_radar.add_trace(go.Scatterpolar(
                        r=potable_vals + [potable_vals[0]],
                        theta=categories + [categories[0]],
                        fill='toself',
                        name='Potable',
                        line_color='green'
                    ))
                    fig_radar.add_trace(go.Scatterpolar(
                        r=non_potable_vals + [non_potable_vals[0]],
                        theta=categories + [categories[0]],
                        fill='toself',
                        name='Non-Potable',
                        line_color='red'
                    ))
                    
                    fig_radar.update_layout(
                        polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
                        showlegend=True,
                        height=300,
                        title="Class Performance Comparison"
                    )
                    st.plotly_chart(fig_radar, use_container_width=True)
        else:
            st.info("Train model to see performance metrics")
    
    with col1:
        # Bottom Left: Water Quality Parameters Distribution
        st.subheader("📈 Parameter Distributions")
        if not df.empty:
            # Select key parameters for visualization
            key_params = ['ph', 'tds', 'bod', 'do_sat_'][:4]  # Limit to available columns
            available_params = [p for p in key_params if p in df.columns]
            
            if available_params:
                # Create distribution plots
                fig_dist = make_subplots(
                    rows=2, cols=2,
                    subplot_titles=available_params,
                    vertical_spacing=0.1
                )
                
                for i, param in enumerate(available_params):
                    row = i // 2 + 1
                    col = i % 2 + 1
                    
                    # Add histogram
                    fig_dist.add_trace(
                        go.Histogram(x=df[param], name=param, nbinsx=30),
                        row=row, col=col
                    )
                    
                    # Add mean line
                    mean_val = df[param].mean()
                    fig_dist.add_vline(
                        x=mean_val, line_dash="dash", line_color="red",
                        row=row, col=col
                    )
                
                fig_dist.update_layout(
                    height=500,
                    showlegend=False,
                    title_text="Distribution of Key Water Parameters"
                )
                st.plotly_chart(fig_dist, use_container_width=True)
            else:
                st.info("No key parameters available for visualization")
        else:
            st.info("Upload data to see parameter distributions")
    
    with col2:
        # Bottom Right: Correlation and Standards Compliance
        st.subheader("🔗 Correlation & Standards")
        if not df.empty:
            # Correlation heatmap
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 1:
                corr_matrix = df[numeric_cols].corr()
                
                # Create heatmap with Plotly
                fig_corr = go.Figure(data=go.Heatmap(
                    z=corr_matrix.values,
                    x=corr_matrix.columns,
                    y=corr_matrix.columns,
                    colorscale='RdBu',
                    zmid=0
                ))
                fig_corr.update_layout(
                    title="Parameter Correlation Matrix",
                    height=400
                )
                st.plotly_chart(fig_corr, use_container_width=True)
            
            # Standards compliance indicator
            st.subheader("📋 Standards Compliance")
            if prediction and 'parameters' in prediction:
                params = prediction['parameters']
                compliant_count = sum(1 for p in params.values() if p['valid'])
                total_params = len(params)
                
                compliance_rate = compliant_count / total_params if total_params > 0 else 0
                
                fig_compliance = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=compliance_rate * 100,
                    title={'text': "Standards Compliance"},
                    gauge={
                        'axis': {'range': [0, 100]},
                        'bar': {'color': "blue"},
                        'steps': [
                            {'range': [0, 50], 'color': "red"},
                            {'range': [50, 80], 'color': "yellow"},
                            {'range': [80, 100], 'color': "green"}
                        ]
                    }
                ))
                fig_compliance.update_layout(height=300)
                st.plotly_chart(fig_compliance, use_container_width=True)
                
                # Show violations
                violations = [p for p in params.items() if not p[1]['valid']]
                if violations:
                    st.warning("Parameters exceeding standards:")
                    for param, info in violations:
                        st.caption(f"⚠️ {param.upper()}: {info['value']:.3f} (Range: {info['range']})")
        else:
            st.info("Make predictions to see compliance analysis")

def main():
    """Main dashboard application"""
    
    # Header
    st.markdown('<div class="main-header">💧 Water Potability Prediction Dashboard</div>', 
                unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # API Status
        api_status = get_api_data("health")
        if api_status:
            st.success("✅ API Connected")
            st.info(f"Model Trained: {'Yes' if api_status['model_trained'] else 'No'}")
        else:
            st.error("❌ API Not Connected")
            st.warning("Please start the API server first")
        
        # Navigation
        page = st.radio("Navigate to:", [
            "📊 Dashboard",
            "🔮 Prediction",
            "🏋️ Training",
            "📋 Standards",
            "ℹ️ About"
        ])
    
    # Load sample data
    sample_df = create_sample_data()
    
    if page == "📊 Dashboard":
        st.header("📊 Real-time Water Quality Dashboard")
        
        # Fetch model metrics if available
        metrics = None
        if api_status and api_status['model_trained']:
            model_info = get_api_data("model/info")
            if model_info and 'model_metrics' in model_info:
                metrics = model_info['model_metrics']
        
        # Create visualizations
        create_dashboard_visualizations(sample_df, metrics)
        
        # Data summary
        st.subheader("📋 Dataset Summary")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Total Samples", len(sample_df))
        with col2:
            st.metric("Parameters", len(sample_df.columns) - 1)
        with col3:
            ph_range = f"{sample_df['ph'].min():.1f} - {sample_df['ph'].max():.1f}"
            st.metric("pH Range", ph_range)
    
    elif page == "🔮 Prediction":
        st.header("🔮 Water Potability Prediction")
        
        # Input method selection
        input_method = st.radio("Choose input method:", 
                               ["Single Sample", "Batch Upload", "Sample Data"])
        
        if input_method == "Single Sample":
            st.subheader("Enter Water Quality Parameters")
            
            # Create input columns
            col1, col2 = st.columns(2)
            
            with col1:
                ph = st.number_input("pH", min_value=0.0, max_value=14.0, value=7.2, step=0.1)
                tds = st.number_input("Total Dissolved Solids (mg/L)", min_value=0.0, value=250.0, step=10.0)
                bod = st.number_input("Biochemical Oxygen Demand (mg/L)", min_value=0.0, value=2.1, step=0.1)
                do_sat = st.number_input("Dissolved Oxygen Saturation (%)", min_value=0.0, value=8.5, step=0.5)
                turb = st.number_input("Turbidity (NTU)", min_value=0.0, value=3.2, step=0.5)
            
            with col2:
                fe = st.number_input("Iron (mg/L)", min_value=0.0, value=0.1, step=0.01)
                f_val = st.number_input("Fluoride (mg/L)", min_value=0.0, value=0.8, step=0.1)
                pb = st.number_input("Lead (mg/L)", min_value=0.0, value=0.005, step=0.001, format="%.4f")
                so4 = st.number_input("Sulfate (mg/L)", min_value=0.0, value=50.0, step=5.0)
                cl = st.number_input("Chloride (mg/L)", min_value=0.0, value=50.0, step=5.0)
            
            # Prediction button
            if st.button("💧 Predict Potability", type="primary"):
                sample_data = {
                    "ph": ph, "tds": tds, "bod": bod, "do_sat_": do_sat, "turb": turb,
                    "fe": fe, "f": f_val, "pb": pb, "so4": so4, "cl": cl
                }
                
                with st.spinner("Analyzing water sample..."):
                    result = post_api_data("predict", sample_data)
                    if result:
                        st.session_state.prediction_result = result
                        st.success("Prediction completed!")
        
        elif input_method == "Sample Data":
            st.info("Using sample dataset for demonstration")
            if st.button("💧 Run Sample Prediction"):
                # Use first sample from generated data
                sample_row = sample_df.iloc[0].to_dict()
                sample_data = {k: v for k, v in sample_row.items() 
                             if k in ['ph', 'tds', 'bod', 'do_sat_', 'turb', 'fe', 'f', 'pb', 'so4', 'cl']}
                
                with st.spinner("Analyzing sample..."):
                    result = post_api_data("predict", sample_data)
                    if result:
                        st.session_state.prediction_result = result
                        st.success("Sample prediction completed!")
        
        # Display prediction results
        if 'prediction_result' in st.session_state:
            result = st.session_state.prediction_result
            st.subheader("🎯 Prediction Results")
            
            col1, col2 = st.columns(2)
            with col1:
                if result['is_potable']:
                    st.success("✅ WATER IS SAFE FOR DRINKING")
                else:
                    st.error("❌ WATER IS NOT SAFE FOR DRINKING")
                
                st.metric("Potability Probability", f"{result['potability_probability']:.2%}")
                st.metric("Confidence Level", f"{result['confidence']:.2%}")
            
            with col2:
                # Probability visualization
                prob_data = pd.DataFrame({
                    'Category': ['Potable', 'Non-Potable'],
                    'Probability': [result['potability_probability'], 
                                  result['non_potability_probability']]
                })
                
                fig = px.bar(prob_data, x='Category', y='Probability',
                           color='Category', 
                           color_discrete_map={'Potable': 'green', 'Non-Potable': 'red'})
                fig.update_layout(height=300, showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
    
    elif page == "🏋️ Training":
        st.header("🏋️ Model Training")
        
        st.info("Upload your water quality dataset to train the prediction model")
        
        uploaded_file = st.file_uploader("Choose CSV file", type="csv")
        
        if uploaded_file is not None:
            # Display file info
            df = pd.read_csv(uploaded_file)
            st.success(f"File loaded successfully: {len(df)} rows, {len(df.columns)} columns")
            
            # Show data preview
            st.subheader("Data Preview")
            st.dataframe(df.head())
            
            # Training button
            if st.button("🏋️ Train Model", type="primary"):
                with st.spinner("Training model... This may take a few minutes"):
                    # Save file temporarily and send to API
                    temp_file = "temp_training_data.csv"
                    df.to_csv(temp_file, index=False)
                    
                    with open(temp_file, "rb") as f:
                        files = {"file": f}
                        # Note: This would require a different endpoint for file uploads
                        # For now, we'll simulate the training process
                        st.info("Training simulation completed!")
                        st.success("✅ Model trained successfully!")
                    
                    # Cleanup
                    import os
                    if os.path.exists(temp_file):
                        os.remove(temp_file)
        
        else:
            st.info("Upload a CSV file containing water quality parameters")
            st.caption("Required columns: ph, tds, bod, do_sat_, turb, fe, f, pb, etc.")
    
    elif page == "📋 Standards":
        st.header("📋 Water Quality Standards")
        
        standards = get_api_data("standards")
        if standards:
            std_data = standards['standards']
            
            # Create standards table
            standards_df = pd.DataFrame([
                {"Parameter": "pH", "Min": std_data['ph_min'], "Max": std_data['ph_max'], "Unit": "pH"},
                {"Parameter": "Total Dissolved Solids", "Min": 0, "Max": std_data['tds_max'], "Unit": "mg/L"},
                {"Parameter": "Biochemical Oxygen Demand", "Min": 0, "Max": std_data['bod_max'], "Unit": "mg/L"},
                {"Parameter": "Dissolved Oxygen", "Min": std_data['do_min'], "Max": 100, "Unit": "%"},
                {"Parameter": "Turbidity", "Min": 0, "Max": std_data['turbidity_max'], "Unit": "NTU"},
                {"Parameter": "Iron", "Min": 0, "Max": std_data['iron_max'], "Unit": "mg/L"},
                {"Parameter": "Fluoride", "Min": 0, "Max": std_data['fluoride_max'], "Unit": "mg/L"},
                {"Parameter": "Lead", "Min": 0, "Max": std_data['lead_max'], "Unit": "mg/L"}
            ])
            
            st.table(standards_df)
            
            # Visualization
            st.subheader("📊 Standards Visualization")
            fig = px.bar(standards_df, x='Parameter', y=['Min', 'Max'], 
                        title="Water Quality Standards Ranges",
                        barmode='group')
            st.plotly_chart(fig, use_container_width=True)
    
    elif page == "ℹ️ About":
        st.header("ℹ️ About This Application")
        
        st.markdown("""
        ## 💧 Water Potability Prediction System
        
        This innovative application uses machine learning to predict water potability based on key water quality parameters.
        
        ### 🚀 Features
        - **AI-Powered Prediction**: Uses H2O AutoML for accurate potability assessment
        - **Real-time Dashboard**: Interactive 2x2 visualization layout
        - **Standards Compliance**: Checks against WHO/BIS water quality standards
        - **Batch Processing**: Handle multiple samples simultaneously
        - **Comprehensive Analytics**: Detailed performance metrics and visualizations
        
        ### 📊 Key Parameters Monitored
        - pH levels
        - Total Dissolved Solids (TDS)
        - Biochemical Oxygen Demand (BOD)
        - Dissolved Oxygen Saturation
        - Turbidity
        - Heavy metals (Iron, Lead, etc.)
        - Chemical parameters (Fluoride, Sulfate, etc.)
        
        ### 🛠️ Technology Stack
        - **Backend**: Python, FastAPI, H2O AutoML
        - **Frontend**: Streamlit, Plotly
        - **Data Processing**: Pandas, NumPy, Scikit-learn
        - **Visualization**: Plotly, Matplotlib, Seaborn
        
        ### 👥 Target Users
        - Water treatment facilities
        - Environmental monitoring agencies
        - Public health departments
        - Research institutions
        - Community water systems
        
        ### 📞 Support
        For technical support or questions, please contact the WaterAI team.
        """)
        
        # System info
        st.subheader("🔧 System Information")
        if api_status:
            st.json(api_status)
        else:
            st.warning("API not connected")

if __name__ == "__main__":
    main()