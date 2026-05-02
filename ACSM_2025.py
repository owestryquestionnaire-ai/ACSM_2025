import streamlit as st
from datetime import date

# ---------- 1. Initialization & Config ----------
st.set_page_config(page_title="體能活動風險評估系統", layout="centered")


# --- CUSTOM CSS FOR EXTRA LARGE TEXT, ALL BLACK, BOLD TITLES ONLY ---
def inject_custom_css():
    st.markdown(
        """
        <style>
        /* Global Base Font and Black Color */
        html, body, [data-testid="stMarkdownContainer"] {
            font-size: 20px !important;
            color: #000000 !important;
            font-weight: 400 !important; /* Normal weight for body */
        }

        /* Headers - BOLD */
        h1 { font-size: 40px !important; color: #000000 !important; font-weight: bold !important; }
        h2 { font-size: 34px !important; color: #000000 !important; font-weight: bold !important; border-bottom: 2px solid #000; padding-bottom: 10px; }
        h3 { font-size: 28px !important; color: #000000 !important; font-weight: bold !important; }

        /* Radio Buttons & Checkbox Labels - REGULAR */
        div[data-testid="stRadio"] label p, 
        div[data-testid="stCheckbox"] label p {
            font-size: 22px !important;
            font-weight: 400 !important; /* Regular weight */
            color: #000000 !important;
        }

        /* THR Specific Styling: Large, Bold and All Black */
        .thr-output {
            font-size: 32px !important;
            color: #000000 !important;
            font-weight: bold !important;
            line-height: 1.6 !important;
            background-color: #ffffff;
            padding: 25px;
            border-radius: 10px;
            border: 3px solid #000000;
            white-space: pre-wrap;
            margin-top: 20px;
        }

        /* Standard Text - REGULAR */
        .stMarkdown p {
            font-size: 20px !important;
            color: #000000 !important;
            font-weight: 400 !important;
        }

        /* Input Box Labels - BOLD (treated as titles for fields) */
        label[data-testid="stWidgetLabel"] p {
            font-size: 22px !important;
            font-weight: bold !important;
            color: #000000 !important;
        }

        /* Tabs font size - BOLD */
        button[data-baseweb="tab"] div {
            font-size: 20px !important;
            color: #000000 !important;
            font-weight: bold !important;
        }
        </style>
        """,
        unsafe_allow_html=True
    )


if "ifg_radio" not in st.session_state:
    st.session_state["ifg_radio"] = "否"
if "hdl_radio_val" not in st.session_state:
    st.session_state["hdl_radio_val"] = "否"
if "exercise_class" not in st.session_state:
    st.session_state["exercise_class"] = "Class I"


# ---------- 2. Logic Functions ----------
def parse_val(text):
    t = str(text).strip()
    if not t: return None
    try:
        return float(t)
    except:
        return None


def calculate_thr(age, rhr, risk_level):
    mhr = 220 - age
    if rhr >= mhr: return None, "靜息心率異常"
    hrr = mhr - rhr

    if risk_level == "Class III":
        limit = int((hrr * 0.40) + rhr)
        return f"估計 MHR: {mhr} | RHR: {rhr} | HRR: {hrr}\n建議目標心率: < {limit} bpm (即 < 40% HRR)", None
    else:
        rates = {"Class I": (0.40, 0.84), "Class II": (0.40, 0.60)}
        lp, up = rates.get(risk_level)
        lower = int((hrr * lp) + rhr)
        upper = int((hrr * up) + rhr)
        return f"估計 MHR: {mhr} | RHR: {rhr} | HRR: {hrr}\n建議目標心率: {lower} - {upper} bpm", None


def update_auto_ticks():
    fbg = parse_val(st.session_state.get("fbg_text", ""))
    ogtt = parse_val(st.session_state.get("ogtt_text", ""))
    if (fbg and fbg > 6.94) or (ogtt and ogtt > 11.04):
        st.session_state["ifg_radio"] = "是"
    hdl = parse_val(st.session_state.get("hdl_text", ""))
    if hdl and hdl > 1.55:
        st.session_state["hdl_radio_val"] = "是"


# ---------- 3. Tab Functions ----------

def tab_a_parq():
    st.header("Form A: 體能活動適應能力問卷")
    qs = ["1. 醫生是否曾說您有心臟病且只能在醫生建議下運動？", "2. 體能活動時您會有胸痛或不適？",
          "3. 過去一個月內未活動時曾感胸痛？", "4. 是否有頭暈、失去平衡或曾昏厥？", "5. 骨骼或關節問題會因活動而惡化？",
          "6. 醫師是否為您處方血壓或心臟用藥？", "7. 是否有其他原因使您不應該進行體能活動？"]
    ans = [st.radio(q, ("否", "是"), key=f"p{i}", horizontal=True) for i, q in enumerate(qs)]
    st.session_state["parq_yes_count"] = sum(1 for a in ans if a == "是")
    if st.session_state["parq_yes_count"] == 0:
        st.success("✅ 已獲准運動。")
    else:
        st.error("❌ 停止：需要醫療許可。")


def tab_b_risk():
    st.header("Form B: 血心管疾病風險因素")
    items = [
        ("age", "年齡", "男性 ≥ 45 歲、女性 ≥ 55 歲"),
        ("fam", "遺傳病因素",
         "父親或男性近親在 55 歲前患有心肌梗塞，或接受手術，或突然去世；或母親/女性近親在 65 歲前同樣情況"),
        ("smk", "吸煙習慣", "吸煙人士，或戒煙少於 6 個月，或置身吸煙場所"),
        ("sed", "靜態生活方式", "沒有定期運動習慣 (每週少於3天、每次少於30分鐘)"),
        ("obe", "肥胖", "BMI ≥ 30 kg/m²，或男士腰圍 > 102cm / 女士腰圍 > 88cm"),
        ("htn", "血壓高", "正服用降血壓藥物，或 SBP ≥ 140 / DBP ≥ 90"),
        ("lip", "高膽固醇", "正服用降膽固醇藥物，或 TC > 5.18 / HDL < 1.04 / LDL > 3.37")
    ]
    results = {}
    for key, label, desc in items:
        col_l, col_r = st.columns([6, 2])
        with col_l:
            st.markdown(f"**{label}**")  # Bold title
            st.markdown(f"<small>{desc}</small>", unsafe_allow_html=True)  # Regular desc
        results[label] = col_r.radio("", ("否", "是"), key=f"r_{key}", horizontal=True, label_visibility="collapsed")

    st.markdown("---")
    col_l8, col_r8 = st.columns([6, 2])
    with col_l8:
        st.markdown("**前期糖尿病 (IFG/IGT)**")
        st.markdown("<small>空腹血糖 5.55-6.94 或 葡萄糖失耐值 7.77-11.04</small>", unsafe_allow_html=True)
    ifg_val = col_r8.radio("", ("否", "是"), key="ifg_radio", horizontal=True, label_visibility="collapsed")

    st.markdown("---")
    col_l9, col_r9 = st.columns([6, 2])
    with col_l9:
        st.markdown("**高密度脂蛋白 (HDL)**")
        st.markdown("<small>如 HDL > 1.55 mmol/L 可減 1 分</small>", unsafe_allow_html=True)
    hdl_radio = col_r9.radio("", ("否", "是"), key="hdl_radio_val", horizontal=True, label_visibility="collapsed")

    st.markdown("### 臨床數據輸入")
    c1, c2, c3 = st.columns(3)
    fbg_in = c1.text_input("空腹血糖", key="fbg_text", on_change=update_auto_ticks)
    ogtt_in = c2.text_input("葡萄糖失耐值", key="ogtt_text", on_change=update_auto_ticks)
    hdl_in = c3.text_input("高密度脂蛋白(HDL)", key="hdl_text", on_change=update_auto_ticks)

    pos_factors = sum(1 for v in results.values() if v == "是")
    if ifg_val == "是": pos_factors += 1
    if hdl_radio == "是": pos_factors -= 1
    st.session_state["tab2_score"] = max(0, pos_factors)


def tab_c_symptoms():
    st.header("Form C: 血心管疾病症狀")
    st.subheader("已知病史 (Known Medical History)")
    d_c = st.checkbox("已知心臟疾病 (Cardiac): 心肌梗塞、心臟手術、導管/支架、瓣膜病、心衰竭、先天性心臟病等")
    d_p = st.checkbox("已知肺部疾病 (Pulmonary): COPD、哮喘、間質性肺病、囊性纖維化等")
    d_m = st.checkbox("已知代謝疾病 (Metabolic): 1型或2型糖尿病、腎臟疾病等")

    st.markdown("---")
    st.subheader("主要徵狀 (Major signs or symptoms)")
    s_items = [
        "1. 因心臟缺血而引致的胸口、頸、下顎、上臂或其他部位痛楚或不適",
        "2. 靜止或輕鬆活動時感到氣喘", "3. 暈眩或失去知覺", "4. 平臥時或晚間不時氣喘",
        "5. 腳踝腫", "6. 心悸或心率過快", "7. 間歇肌肉疼痛、抽筋", "8. 心雜音", "9. 一般活動感到不尋常的疲勞或氣喘"
    ]
    s_ans = [st.checkbox(label, key=f"sy_{i}") for i, label in enumerate(s_items)]

    if st.button("生成評估"):
        parq = st.session_state.get("parq_yes_count", 0)
        score = st.session_state.get("tab2_score", 0)
        if any(s_ans) or d_c or d_p or d_m:
            res_class = "Class III"
        elif parq > 0 or score >= 2:
            res_class = "Class II"
        else:
            res_class = "Class I"
        st.session_state["exercise_class"] = res_class
        st.subheader(f"最終評估分級: {res_class}")


def tab_d_thr():
    st.header("目標心率計算器")
    stored = st.session_state.get("exercise_class", "Class I")
    options = ["Class I", "Class II", "Class III"]
    idx = options.index(stored) if stored in options else 0
    sel = st.radio("選擇運動分級", options, index=idx, horizontal=True)

    c1, c2 = st.columns(2)
    age = c1.text_input("年齡", key="thr_age")
    rhr = c2.text_input("靜息心率 (RHR)", key="thr_rhr")

    if st.button("計算目標心率"):
        a, r = parse_val(age), parse_val(rhr)
        if a and r:
            thr_string, err = calculate_thr(int(a), int(r), sel)
            if not err:
                st.markdown(f'<div class="thr-output">{thr_string}</div>', unsafe_allow_html=True)


def main():
    inject_custom_css()
    st.title("體能活動風險與強度評估系統")
    t1, t2, t3, t4 = st.tabs(["適應能力問卷", "風險因素", "疾病症狀", "心率計算"])
    with t1: tab_a_parq()
    with t2: tab_b_risk()
    with t3: tab_c_symptoms()
    with t4: tab_d_thr()


if __name__ == "__main__":
    main()
