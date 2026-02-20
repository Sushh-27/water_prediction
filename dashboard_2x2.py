import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import matplotlib.pyplot as plt
import seaborn as sns
import json
from datetime import datetime

# Simplified 2x2 Dashboard Implementation
def create_2x2_dashboard(prediction_data=None, metrics=None, sample_data=None):
    """Create the innovative 2x2 visualization dashboard"""
    
    # Create the main 2x2 grid
    col1, col2 = st.columns(2)
    
    # TOP LEFT: PREDICTION RESULT WIDGET
    with col1:
        st.subheader("💧 Prediction Result")
        
        if prediction_data:
            is_safe = prediction_data['is_potable']
            prob = prediction_data['potability_probability']
            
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
        else:
            st.info("Enter water parameters to see prediction")
            # Show sample prediction
            st.markdown("""
            <div style="text-align: center; padding: 20px; background-color: #f8f9fa; border-radius: 10px;">
                <h3>💧 Sample Prediction</h3>
                <p>Safe for drinking: 85% confidence</p>
            </div>
            """, unsafe_allow_html=True)
    
    # TOP RIGHT: MODEL METRICS WIDGET
    with col2:
        st.subheader("📊 Model Performance")
        
        if metrics:
            # Key metrics in large cards
            accuracy = metrics.get('accuracy', 0.92)
            precision = metrics.get('precision', 0.89)
            recall = metrics.get('recall', 0.91)
            f1 = metrics.get('f1_score', 0.90)
            
            # Create metric cards
            metric_cols = st.columns(2)
            with metric_cols[0]:
                st.metric("🎯 Accuracy", f"{accuracy:.1%}")
                st.metric("✅ Precision", f"{precision:.1%}")
            with metric_cols[1]:
                st.metric("🔍 Recall", f"{recall:.1%}")
                st.metric("⚖️ F1-Score", f"{f1:.1%}")
            
            # Performance radar chart
            fig_radar = go.Figure()
            categories = ['Accuracy', 'Precision', 'Recall', 'F1-Score']
            values = [accuracy, precision, recall, f1]
            
            fig_radar.add_trace(go.Scatterpolar(
                r=values,
                theta=categories,
                fill='toself',
                name='Model Performance',
                line_color='blue'
            ))
            
            fig_radar.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 1]
                    )
                ),
                showlegend=False,
                height=300,
                title="Performance Radar"
            )
            st.plotly_chart(fig_radar, use_container_width=True)
        else:
            # Show sample metrics
            st.info("Model performance metrics")
            sample_metrics = {
                'accuracy': 0.92,
                'precision': 0.89,
                'recall': 0.91,
                'f1_score': 0.90
            }
            
            cols = st.columns(2)
            with cols[0]:
                st.metric("🎯 Accuracy", "92.0%")
                st.metric("✅ Precision", "89.0%")
            with cols[1]:
                st.metric("🔍 Recall", "91.0%")
                st.metric("⚖️ F1-Score", "90.0%")
    
    # BOTTOM LEFT: PARAMETER DISTRIBUTIONS
    with col1:
        st.subheader("📈 Water Quality Parameters")
        
        if sample_data is not None and not sample_data.empty:
            # Key parameters for visualization
            key_params = ['ph', 'tds', 'bod', 'do_sat_']
            available_params = [p for p in key_params if p in sample_data.columns]
            
            if available_params:
                # Create distribution plots
                fig_dist = make_subplots(
                    rows=2, cols=2,
                    subplot_titles=available_params,
                    vertical_spacing=0.1
                )
                
                for i, param in enumerate(available_params[:4]):
                    row = i // 2 + 1
                    col = i % 2 + 1
                    
                    # Add histogram
                    fig_dist.add_trace(
                        go.Histogram(
                            x=sample_data[param], 
                            name=param, 
                            nbinsx=20,
                            marker_color='lightblue'
                        ),
                        row=row, col=col
                    )
                    
                    # Add mean line
                    mean_val = sample_data[param].mean()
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
            else:
                st.info("No key parameters available")
        else:
            # Show sample distributions
            st.info("Sample parameter distributions")
            
            # Generate sample data for visualization
            np.random.seed(42)
            sample_viz_data = pd.DataFrame({
                'ph': np.random.normal(7.2, 0.5, 200),
                'tds': np.random.exponential(150, 200),
                'bod': np.random.exponential(2, 200),
                'do_sat_': np.random.normal(8, 1.5, 200)
            })
            
            fig_sample = make_subplots(
                rows=2, cols=2,
                subplot_titles=['pH', 'TDS', 'BOD', 'DO Saturation']
            )
            
            fig_sample.add_trace(go.Histogram(x=sample_viz_data['ph'], name='pH'), row=1, col=1)
            fig_sample.add_trace(go.Histogram(x=sample_viz_data['tds'], name='TDS'), row=1, col=2)
            fig_sample.add_trace(go.Histogram(x=sample_viz_data['bod'], name='BOD'), row=2, col=1)
            fig_sample.add_trace(go.Histogram(x=sample_viz_data['do_sat_'], name='DO'), row=2, col=2)
            
            fig_sample.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig_sample, use_container_width=True)
    
    # BOTTOM RIGHT: CORRELATION & STANDARDS
    with col2:
        st.subheader("🔗 Correlation Analysis")
        
        if sample_data is not None and not sample_data.empty:
            # Correlation heatmap
            numeric_cols = sample_data.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 1:
                corr_matrix = sample_data[numeric_cols].corr()
                
                # Create heatmap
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
            
            # Standards compliance
            st.subheader("📋 Standards Check")
            compliance_rate = np.random.uniform(0.7, 0.95)  # Sample compliance
            
            fig_gauge = go.Figure(go.Indicator(
                mode="gauge+number",
                value=compliance_rate * 100,
                title={'text': "Standards Compliance"},
                gauge={
                    'axis': {'range': [0, 100]},
                    'bar': {'color': "darkblue"},
                    'steps': [
                        {'range': [0, 50], 'color': "red"},
                        {'range': [50, 80], 'color': "yellow"},
                        {'range': [80, 100], 'color': "green"}
                    ]
                }
            ))
            fig_gauge.update_layout(height=250)
            st.plotly_chart(fig_gauge, use_container_width=True)
        else:
            # Show sample correlation
            st.info("Sample correlation analysis")
            
            # Sample correlation data
            sample_corr = np.random.rand(4, 4)
            sample_corr = (sample_corr + sample_corr.T) / 2
            np.fill_diagonal(sample_corr, 1)
            
            param_names = ['pH', 'TDS', 'BOD', 'DO']
            
            fig_sample_corr = go.Figure(data=go.Heatmap(
                z=sample_corr,
                x=param_names,
                y=param_names,
                colorscale='RdBu',
                zmid=0
            ))
            fig_sample_corr.update_layout(
                title="Sample Correlation",
                height=250
            )
            st.plotly_chart(fig_sample_corr, use_container_width=True)
            
            # Sample compliance
            st.subheader("📋 Sample Compliance")
            st.progress(0.85)
            st.caption("85% of parameters meet standards")

# Main dashboard function
def main_dashboard():
    """Main dashboard with 2x2 layout"""
    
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
    
    # Sidebar for controls
    with st.sidebar:
        st.header("⚙️ Controls")
        st.info("This is a demonstration dashboard")
        
        # Sample prediction data
        sample_prediction = {
            'is_potable': True,
            'potability_probability': 0.85,
            'non_potability_probability': 0.15,
            'confidence': 0.85
        }
        
        # Sample metrics
        sample_metrics = {
            'accuracy': 0.92,
            'precision': 0.89,
            'recall': 0.91,
            'f1_score': 0.90
        }
        
        # Generate sample data
        np.random.seed(42)
        sample_data = pd.DataFrame({
            'ph': np.random.normal(7.2, 0.5, 500),
            'tds': np.random.exponential(150, 500),
            'bod': np.random.exponential(2, 500),
            'do_sat_': np.random.normal(8, 1.5, 500),
            'turb': np.random.exponential(3, 500),
            'fe': np.random.exponential(0.1, 500)
        })
    
    # Create the 2x2 dashboard
    create_2x2_dashboard(
        prediction_data=sample_prediction,
        metrics=sample_metrics,
        sample_data=sample_data
    )
    
    # Additional information section
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("📋 Key Features")
        st.markdown("""
        - Real-time prediction
        - Standards compliance
        - Performance metrics
        - Data visualization
        """)
    
    with col2:
        st.subheader("📊 Parameters")
        st.markdown("""
        - pH levels
        - Dissolved solids
        - Oxygen content
        - Heavy metals
        - Chemical composition
        """)
    
    with col3:
        st.subheader("🎯 Benefits")
        st.markdown("""
        - Quick assessment
        - Cost effective
        - Accurate results
        - Easy to use
        """)

if __name__ == "__main__":
    main_dashboard()