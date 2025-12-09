import streamlit as st
import pandas as pd

# --- 1. 定義數據 (來自 EANM Dosage Card PDF) ---

# [Source: 5] Weight Interaction Table
# 為了準確，我們將體重與對應的 Class A, B, C 係數建立為 Dataframe
weight_data = {
    'Weight_kg': [3, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 30, 32, 34, 36, 38, 40, 42, 44, 46, 48, 50, 52, 54, 56, 58, 60, 62, 64, 66, 68],
    'Class_A': [1, 1.12, 1.47, 1.71, 1.94, 2.18, 2.35, 2.53, 2.71, 2.88, 3.06, 3.18, 3.35, 3.47, 3.65, 3.77, 3.88, 4.00, 4.18, 4.29, 4.41, 4.53, 4.65, 4.77, 4.88, 5.00, 5.00, 5.24, 5.24, 5.47, 5.47, 5.65, 5.65, 5.77],
    'Class_B': [1, 1.14, 1.71, 2.14, 2.71, 3.14, 3.57, 4.00, 4.43, 4.86, 5.29, 5.71, 6.14, 6.43, 6.86, 7.29, 7.72, 8.00, 8.43, 8.86, 9.14, 9.57, 10.00, 10.29, 10.71, 11.29, 11.29, 12.00, 12.00, 12.71, 12.71, 13.43, 13.43, 14.00],
    'Class_C': [1, 1.33, 2.00, 3.00, 3.67, 4.67, 5.67, 6.33, 7.33, 8.33, 9.33, 10.00, 11.00, 12.00, 13.00, 14.00, 15.00, 16.00, 17.00, 18.00, 19.00, 20.00, 21.00, 22.00, 23.00, 24.67, 24.67, 26.67, 26.67, 28.67, 28.67, 31.00, 31.00, 32.33]
}

# 處理 PDF 表格中 "52-54" 這種範圍，上面數據中我已將其拆分為單一數值以方便查找
df_weight = pd.DataFrame(weight_data)

# [Source: 28] Radiopharmaceutical Data
# 格式: Name: [Class, Baseline(MBq), Min(MBq)]
drug_db = {
    "18F FDG-PET torso": ["B", 25.9, 26],
    "18F FDG-PET brain": ["B", 14.0, 14],
    "18F Sodium fluoride": ["B", 10.5, 14],
    "123I (Thyroid)": ["C", 0.6, 3],
    "123I Amphetamine (Brain)": ["B", 13.0, 18],
    "123I HIPPURAN (Abnormal renal)": ["B", 5.3, 10],
    "123I HIPPURAN (Normal renal)": ["A", 12.8, 10],
    "123I mIBG": ["B", 28.0, 37],
    "131I mIBG": ["B", 5.6, 35],
    "67Ga Citrate": ["B", 5.6, 10],
    "Ga-labelled peptides": ["B", 12.8, 14],
    "99mTc ALBUMIN (Cardiac)": ["B", 56.0, 80],
    "99mTc COLLOID (Gastric Reflux)": ["B", 2.8, 10],
    "99mTc COLLOID (Liver/Spleen)": ["B", 5.6, 15],
    "99mTc COLLOID (Marrow)": ["B", 21.0, 20],
    "99mTc DMSA": ["B", 6.8, 18.5],
    "99mTc DTPA (Abnormal renal)": ["B", 14.0, 20],
    "99mTc DTPA (Normal renal)": ["A", 34.0, 20],
    "99mTc ECD": ["B", 51.8, 100],
    "99mTc HMPAO (Brain)": ["B", 51.8, 100],
    "99mTc HMPAO (WBC)": ["B", 35.0, 40],
    "99mTc IDA (Biliary)": ["B", 10.5, 20],
    "99mTc MAA/Microspheres": ["B", 5.6, 10],
    "99mTc MAG3": ["A", 11.9, 15],
    "99mTc MDP": ["B", 35.0, 40],
    "99mTc Pertechnetate (Cystography)": ["B", 1.4, 20],
    "99mTc Pertechnetate (Thyroid)": ["B", 5.6, 10],
    "99mTc SestaMIBI/Tetrofosmin (Cancer)": ["B", 63.0, 80],
    "99mTc SestaMIBI/Tetrofosmin (Cardiac 1-day Rest)": ["B", 28.0, 80],
    "99mTc SestaMIBI/Tetrofosmin (Cardiac 1-day Stress)": ["B", 84.0, 80],
}

# --- 2. App 介面邏輯 ---

st.set_page_config(page_title="EANM Dosage Calc", page_icon="💊")

st.title("💊 EANM Pediatric Dosage Calculator")
st.markdown("Based on EANM Dosage Card Version 5.7.2016")

# --- 輸入區塊 ---
st.header("1. 輸入病患資料")
weight_input = st.number_input("病患體重 (kg)", min_value=3.0, max_value=68.0, value=30.0, step=0.5)

st.header("2. 選擇藥物")
selected_drug = st.selectbox("Radiopharmaceutical", list(drug_db.keys()))

# --- 計算邏輯 ---
if st.button("計算劑量 (Calculate)"):
    # 1. 獲取藥物參數
    drug_info = drug_db[selected_drug]
    drug_class = drug_info[0]       # Class A, B, or C
    baseline_activity = drug_info[1] # MBq
    min_activity = drug_info[2]      # MBq

    # 2. 獲取體重係數 (Multiple)
    # 邏輯：在表格中找到最接近的體重 (Nearest Neighbor)
    # 雖然表格是離散的，但臨床上通常取最接近的級距
    closest_idx = (df_weight['Weight_kg'] - weight_input).abs().idxmin()
    matched_weight_row = df_weight.loc[closest_idx]
    
    # 根據藥物的 Class (A, B, C) 取出對應的 Multiple
    multiple = matched_weight_row[f'Class_{drug_class}']

    # 3. 計算 [Source: 6]
    calculated_activity = baseline_activity * multiple

    # 4. 最小劑量檢查 [Source: 8]
    final_activity = max(calculated_activity, min_activity)

    # --- 顯示結果 ---
    st.divider()
    st.subheader("計算結果")
    
    col1, col2 = st.columns(2)
    with col1:
        st.info(f"藥物等級: **Class {drug_class}**")
        st.info(f"體重係數 (for {matched_weight_row['Weight_kg']}kg): **{multiple}**")
    with col2:
        st.info(f"基準活性 (Baseline): **{baseline_activity} MBq**")
        st.info(f"最小建議 (Min): **{min_activity} MBq**")

    st.success(f"建議給藥劑量: **{final_activity:.2f} MBq**")
    
    # 轉換成 mCi (1 mCi = 37 MBq) 供參考
    st.caption(f"(約合 {final_activity/37:.2f} mCi)")

    # 顯示計算公式細節
    with st.expander("查看計算細節"):
        st.latex(r'''
        A_{Administered} = Baseline \times Multiple
        ''')
        st.write(f"Raw Calc: {baseline_activity} x {multiple} = {calculated_activity:.2f} MBq")
        if calculated_activity < min_activity:
            st.warning(f"注意：計算值 ({calculated_activity:.2f}) 低於最小建議值，已自動修正為 {min_activity} MBq。")

# --- 聲明 [Source: 20, 21] ---
st.divider()
st.caption("Disclaimer: This tool is for educational/demonstration purposes only. It reflects the EANM Dosage Card (v5.7.2016) but does not substitute for clinical judgment or national regulations.")
