import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots

def create_dataset_responsive_dashboard():
    """Create dashboard that fully responds to uploaded dataset"""
    
    st.set_page_config(
        page_title="💧 Water Quality Dashboard",
        page_icon="💧",
        layout="wide"
    )
    
    # Header
    st.markdown("""
    <div style="text-align: center; padding: 20px; background: linear-gradient(135deg, #1f77b4, #2ca02c);">
        <h1 style="color: white; margin: 0;">💧 Water Quality Analysis Dashboard</h1>
        <p style="color: white; margin: 10px 0 0 0;">Dataset-Driven Water Quality Monitoring</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar for dataset upload
    with st.sidebar:
        st.header("📁 Upload Your Dataset")
        uploaded_file = st.file_uploader("Choose CSV file", type="csv")
        
        # Dataset info
        dataset = None
        if uploaded_file is not None:
            try:
                dataset = pd.read_csv(uploaded_file)
                st.success(f"✅ Loaded {len(dataset)} records")
                st.info(f"Columns: {len(dataset.columns)}")
                
                # Show data preview
                st.subheader("Data Preview")
                st.dataframe(dataset.head(10))
                
                # Show column types
                st.subheader("Column Types")
                for col in dataset.columns:
                    st.caption(f"{col}: {dataset[col].dtype}")
                
                # Add Safe/Unsafe classification if not present
                if 'safe_drinking' not in dataset.columns:
                    # Check for required parameters
                    required_params = ['ph', 'tds', 'turb']
                    available_params = [p for p in required_params if p in dataset.columns]
                    
                    if len(available_params) == len(required_params):
                        # Apply WHO/BIS standards
                        conditions = (
                            ((dataset['ph'] < 6.5) | (dataset['ph'] > 8.5)) |
                            (dataset['tds'] > 300) |
                            (dataset['turb'] > 5)
                        )
                        dataset['safe_drinking'] = (~conditions).map({True: 'Safe', False: 'Unsafe'})
                        st.success("✅ Added 'safe_drinking' column based on WHO standards")
                    else:
                        st.warning(f"Missing required columns: {set(required_params) - set(available_params)}")
                        st.info("Required: ph, tds, turb")
                    
            except Exception as e:
                st.error(f"Error: {str(e)}")
                dataset = None
        else:
            st.info("Please upload a CSV file to begin analysis")
    
    # Main dashboard content
    if dataset is not None and not dataset.empty:
        # Analyze the actual dataset
        st.header("📊 Dataset Analysis")
        
        # Create 2x2 grid
        col1, col2 = st.columns(2)
        
        with col1:
            # TOP LEFT: Dataset Overview
            st.subheader("📋 Dataset Overview")
            
            # Basic statistics
            total_records = len(dataset)
            numeric_cols = dataset.select_dtypes(include=[np.number]).columns
            text_cols = dataset.select_dtypes(include=['object']).columns
            
            st.metric("Total Records", total_records)
            st.metric("Numeric Columns", len(numeric_cols))
            st.metric("Text Columns", len(text_cols))
        
        with col2:
            # TOP RIGHT: Water Quality Standards Check
            st.subheader("✅ Standards Compliance")
            
            # Define WHO/BIS standards for common parameters
            standards = {
                'ph': {'min': 6.5, 'max': 8.5, 'unit': 'pH'},
                'tds': {'min': 0, 'max': 300, 'unit': 'mg/L'},
                'turb': {'min': 0, 'max': 5, 'unit': 'NTU'},
                'bod': {'min': 0, 'max': 3, 'unit': 'mg/L'},
                'conductivity': {'min': 0, 'max': 1500, 'unit': 'μS/cm'}
            }
            
            compliance_results = {}
            available_standards = [param for param in standards.keys() if param in numeric_cols]
            
            if available_standards:
                for param in available_standards:
                    values = dataset[param].dropna()
                    if len(values) > 0:
                        within_range = values.between(standards[param]['min'], standards[param]['max'])
                        compliance_rate = within_range.mean() * 100
                        compliance_results[param] = compliance_rate
                        
                        # Display compliance for each parameter
                        color = "green" if compliance_rate >= 80 else "orange" if compliance_rate >= 60 else "red"
                        st.markdown(f"**{param.upper()}:** <span style='color:{color}'>{compliance_rate:.1f}%</span> compliant", 
                                  unsafe_allow_html=True)
                
                # Overall compliance gauge
                if compliance_results:
                    overall_compliance = np.mean(list(compliance_results.values()))
                    fig_gauge = go.Figure(go.Indicator(
                        mode="gauge+number",
                        value=overall_compliance,
                        title={'text': "Overall Standards Compliance"},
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
                st.info("No standard water quality parameters found in dataset")
        
        with col1:
            # BOTTOM LEFT: Parameter Distributions (Dynamic)
            st.subheader("📈 Parameter Distributions")
            
            # Select numeric water quality parameters
            water_params = ['ph', 'tds', 'turb', 'bod', 'conductivity', 'temperature']
            available_params = [p for p in water_params if p in numeric_cols]
            
            if available_params:
                # Show distributions for available parameters
                n_params = min(4, len(available_params))
                rows = 2 if n_params > 2 else 1
                cols = 2 if n_params > 1 else 1
                
                if rows > 0 and cols > 0:
                    fig_dist = make_subplots(
                        rows=rows, cols=cols,
                        subplot_titles=available_params[:n_params],
                        vertical_spacing=0.1
                    )
                    
                    for i, param in enumerate(available_params[:n_params]):
                        row = i // cols + 1
                        col = i % cols + 1
                        
                        # Add histogram
                        fig_dist.add_trace(
                            go.Histogram(
                                x=dataset[param].dropna(), 
                                name=param, 
                                nbinsx=30,
                                marker_color='lightblue'
                            ),
                            row=row, col=col
                        )
                        
                        # Add mean line
                        mean_val = dataset[param].mean()
                        fig_dist.add_vline(
                            x=mean_val, 
                            line_dash="dash", 
                            line_color="red",
                            row=row, col=col
                        )
                    
                    fig_dist.update_layout(
                        height=400,
                        showlegend=False,
                        title_text="Water Quality Parameter Distributions"
                    )
                    st.plotly_chart(fig_dist, use_container_width=True)
            else:
                # Show distributions for any numeric columns
                numeric_sample = numeric_cols[:4] if len(numeric_cols) > 0 else []
                if numeric_sample:
                    st.info("Showing distributions for available numeric columns:")
                    for col in numeric_sample:
                        st.caption(f"• {col}: mean={dataset[col].mean():.2f}, std={dataset[col].std():.2f}")
                else:
                    st.info("No numeric columns available for distribution analysis")
        
        with col2:
            # BOTTOM RIGHT: Correlation Analysis (Dynamic)
            st.subheader("🔗 Correlation Analysis")
            
            # Use only numeric columns for correlation
            numeric_data = dataset.select_dtypes(include=[np.number])
            
            if len(numeric_data.columns) > 1:
                # Calculate correlation matrix
                corr_matrix = numeric_data.corr()
                
                # Create heatmap
                fig_corr = go.Figure(data=go.Heatmap(
                    z=corr_matrix.values,
                    x=corr_matrix.columns,
                    y=corr_matrix.columns,
                    colorscale='RdBu',
                    zmid=0,
                    text=np.round(corr_matrix.values, 2),
                    texttemplate="%{text}",
                    textfont={"size": 10}
                ))
                fig_corr.update_layout(
                    title="Parameter Correlation Matrix",
                    height=400
                )
                st.plotly_chart(fig_corr, use_container_width=True)
                
                # Show strongest correlations
                st.subheader("📊 Key Correlations")
                corr_pairs = []
                for i in range(len(corr_matrix.columns)):
                    for j in range(i+1, len(corr_matrix.columns)):
                        corr_val = corr_matrix.iloc[i, j]
                        if abs(corr_val) > 0.5:  # Strong correlation threshold
                            corr_pairs.append({
                                'param1': corr_matrix.columns[i],
                                'param2': corr_matrix.columns[j],
                                'correlation': corr_val
                            })
                            
                if corr_pairs:
                    corr_df = pd.DataFrame(corr_pairs)
                    corr_df = corr_df.reindex(corr_df['correlation'].abs().sort_values(ascending=False).index)
                    st.dataframe(corr_df.head(5))
                else:
                    st.info("No strong correlations found (|r| > 0.5)")
                                
                # Safe/Unsafe Drinking Water Analysis
                if 'safe_drinking' in dataset.columns:
                    st.subheader("💧 Safe vs Unsafe Drinking Water")
                                    
                    safe_count = (dataset['safe_drinking'] == 'Safe').sum()
                    unsafe_count = (dataset['safe_drinking'] == 'Unsafe').sum()
                    total_count = len(dataset)
                    accuracy_percentage = (safe_count / total_count) * 100
                                    
                    # Display metrics with clear labels
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("✅ Safe Samples", safe_count)
                    with col2:
                        st.metric("❌ Unsafe Samples", unsafe_count)
                    with col3:
                        st.metric("📊 Total Samples", total_count)
                    with col4:
                        st.metric("🎯 Accuracy Rate", f"{accuracy_percentage:.1f}%")
                                    
                    # Add accuracy explanation
                    st.caption(f"Accuracy calculated from your dataset: {safe_count}/{total_count} samples meet WHO/BIS standards")
                                
                    # Safety distribution chart
                    safety_data = pd.DataFrame({
                        'Status': ['Safe', 'Unsafe'],
                        'Count': [safe_count, unsafe_count],
                        'Percentage': [safe_count/total_count*100, unsafe_count/total_count*100]
                    })
                                
                    fig_safety = go.Figure(data=[
                        go.Bar(
                            x=safety_data['Status'],
                            y=safety_data['Count'],
                            marker_color=['green', 'red'],
                            text=safety_data['Percentage'].round(1).astype(str) + '%',
                            textposition='auto'
                        )
                    ])
                    fig_safety.update_layout(
                        title="Safe vs Unsafe Drinking Water Distribution",
                        height=300,
                        showlegend=False
                    )
                    st.plotly_chart(fig_safety, use_container_width=True)
                                
                    # Detailed safety breakdown
                    st.subheader("📋 Detailed Safety Analysis")
                    if safe_count > 0:
                        safe_samples = dataset[dataset['safe_drinking'] == 'Safe']
                        st.success(f"✅ {safe_count} samples are SAFE for drinking")
                        with st.expander("View Safe Samples"):
                            st.dataframe(safe_samples[['ph', 'tds', 'turb', 'safe_drinking']].head(10))
                                
                    if unsafe_count > 0:
                        unsafe_samples = dataset[dataset['safe_drinking'] == 'Unsafe']
                        st.error(f"❌ {unsafe_count} samples are NOT safe for drinking")
                        with st.expander("View Unsafe Samples"):
                            st.dataframe(unsafe_samples[['ph', 'tds', 'turb', 'safe_drinking']].head(10))
                                        
                            # Show which parameters violate standards
                            st.subheader("⚠️ Violation Details")
                            violations = []
                            for idx, row in unsafe_samples.iterrows():
                                issues = []
                                if not (6.5 <= row['ph'] <= 8.5):
                                    issues.append(f"pH: {row['ph']:.2f}")
                                if row['tds'] > 300:
                                    issues.append(f"TDS: {row['tds']:.1f}")
                                if row['turb'] > 5:
                                    issues.append(f"Turbidity: {row['turb']:.2f}")
                                if issues:
                                    violations.append({
                                        'Sample': idx,
                                        'Issues': ', '.join(issues)
                                    })
                                        
                            if violations:
                                st.dataframe(pd.DataFrame(violations).head(10))
                    
            else:
                st.info("Need at least 2 numeric columns for correlation analysis")
        
        # Additional dataset insights
        st.markdown("---")
        st.header("🔍 Detailed Insights")
        
        tab1, tab2, tab3 = st.tabs(["Summary Statistics", "Data Quality", "Parameter Analysis"])
        
        with tab1:
            st.subheader("📊 Summary Statistics")
            if len(numeric_cols) > 0:
                st.dataframe(dataset[numeric_cols].describe())
            else:
                st.info("No numeric columns for statistical summary")
        
        with tab2:
            st.subheader("🔍 Data Quality Report")
            quality_report = pd.DataFrame({
                'Column': dataset.columns,
                'Data Type': [str(dataset[col].dtype) for col in dataset.columns],
                'Missing Values': [dataset[col].isnull().sum() for col in dataset.columns],
                'Missing %': [f"{dataset[col].isnull().sum()/len(dataset)*100:.1f}%" for col in dataset.columns],
                'Unique Values': [dataset[col].nunique() for col in dataset.columns]
            })
            st.dataframe(quality_report)
        
        with tab3:
            st.subheader("🔬 Parameter Analysis")
            if available_params:
                for param in available_params:
                    st.markdown(f"**{param.upper()}:**")
                    param_data = dataset[param].dropna()
                    if len(param_data) > 0:
                        st.caption(f"Range: {param_data.min():.2f} - {param_data.max():.2f}")
                        st.caption(f"Mean: {param_data.mean():.2f}")
                        st.caption(f"Std Dev: {param_data.std():.2f}")
                        st.progress(min(1.0, param_data.std() / (param_data.max() - param_data.min() + 1)))
                    st.markdown("---")
            else:
                st.info("No standard water quality parameters found for detailed analysis")
                
    else:
        # Show demo content when no dataset is uploaded
        st.header("💧 Welcome to Water Quality Dashboard")
        st.info("Please upload a CSV dataset to begin analysis")
        
        # Demo visualization
        st.subheader("📋 Sample Analysis Preview")
        
        # Generate sample data
        np.random.seed(42)
        demo_data = pd.DataFrame({
            'ph': np.random.normal(7.2, 0.5, 100),
            'tds': np.random.exponential(150, 100),
            'turb': np.random.exponential(3, 100),
            'location': [f'Location_{i}' for i in range(100)]
        })
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Sample Records", len(demo_data))
            st.metric("Parameters", 3)
        with col2:
            fig_demo = go.Figure(data=go.Histogram(x=demo_data['ph'], nbinsx=20))
            fig_demo.update_layout(title="Sample pH Distribution", height=200)
            st.plotly_chart(fig_demo, use_container_width=True)

def main():
    create_dataset_responsive_dashboard()

if __name__ == "__main__":
    main()