import streamlit as st
import pandas as pd

# ตั้งค่าหน้าเว็บ
st.set_page_config(page_title="ICU Queue Simulation", layout="wide")
st.title("🏥 ระบบจำลองการจัดคิวและบริหารเตียง ICU (Demo)")

# =========================================================
# ⚙️ ส่วนที่ตั้งค่าจำนวนเตียงเริ่มต้น
# =========================================================
if "total_beds" not in st.session_state:
    st.session_state.total_beds = 20  # เตียงทั้งหมด 20 เตียง
if "allocated_beds" not in st.session_state:
    st.session_state.allocated_beds = 0  # เริ่มต้นเปิดมาเตียงถูกใช้ไป 0 เตียง (ว่าง 20)
# =========================================================

# จำลองข้อมูลคิวผู้ป่วยในระบบ
if "queue_list" not in st.session_state:
    st.session_state.queue_list = [
        {"id": 1, "name": "นายสมชาย ใจดี", "symptom": "หมดสติ หายใจลำบาก", "level": "🔴 วิกฤตสีแดง (Critical)", "score": 1},
        {"id": 2, "name": "นางมาลี มีสุข", "symptom": "เจ็บแน่นหน้าอก สัญญาณชีพคงที่", "level": "🟡 เร่งด่วนสีเหลือง (Urgent)", "score": 2},
    ]
if "id_counter" not in st.session_state:
    st.session_state.id_counter = 3

# ประมวลผลจำนวนเตียงว่าง
available_beds = st.session_state.total_beds - st.session_state.allocated_beds

# --- แถบเมนูด้านซ้าย (Sidebar): แผงควบคุมระบบทั้งหมด ---
with st.sidebar:
    st.markdown("### ⚙️ แผงควบคุมระบบ (สำหรับผู้ดูแล)")
    st.markdown("---")
    st.markdown("**🔄 จัดการสถานะเตียงสด:**")
    
    # ปุ่มคนไข้ออกจาก ICU (คืนเตียงว่าง)
    if st.button("🟢 คนไข้ออก (คืนเตียงว่าง +1)", use_container_width=True):
        if st.session_state.allocated_beds > 0:
            st.session_state.allocated_beds -= 1
            st.rerun()
        else:
            st.sidebar.warning("ไม่มีคนไข้อครองเตียงอยู่แล้ว")

    # ปุ่มเตียงโดนจองเพิ่มกะทันหัน
    if st.button("🛏️ เตียงโดนจองเพิ่ม (เตียงว่าง -1)", use_container_width=True):
        if available_beds > 0:
            st.session_state.allocated_beds += 1
            st.rerun()
        else:
            st.sidebar.error("เตียงเต็มหมดแล้ว!")
            
    st.markdown("---")
    
    # ปุ่มรีเซ็ตระบบ
    if st.button("🔄 รีเซ็ตระบบกลับไปค่าเริ่มต้น", use_container_width=True):
        st.session_state.allocated_beds = 0
        st.session_state.id_counter = 3
        st.session_state.queue_list = [
            {"id": 1, "name": "นายสมชาย ใจดี", "symptom": "หมดสติ หายใจลำบาก", "level": "🔴 วิกฤตสีแดง (Critical)", "score": 1},
            {"id": 2, "name": "นางมาลี มีสุข", "symptom": "เจ็บแน่นหน้าอก สัญญาณชีพคงที่", "level": "🟡 เร่งด่วนสีเหลือง (Urgent)", "score": 2},
        ]
        st.rerun()

# --- ส่วนที่ 1: หน้าจอหลัก แสดงสถานะเตียงปัจจุบัน ---
st.subheader("📊 สถานะเตียง ICU ในโรงพยาบาล")
col_m1, col_m2, col_m3 = st.columns(3)
col_m1.metric("เตียงทั้งหมด", f"{st.session_state.total_beds} เตียง")
col_m2.metric("เตียงที่ใช้งานอยู่", f"{st.session_state.allocated_beds} เตียง", delta_color="inverse")
col_m3.metric("เตียงว่างพร้อมรับ", f"{available_beds} เตียง", delta="พร้อมใช้งาน" if available_beds > 0 else "เตียงเต็ม!")

st.markdown("---")

# --- ส่วนที่ 2: ฟอร์มส่งข้อมูลผู้ป่วย (จองคิว) ---
st.subheader("📥 ฟอร์มส่งตัวผู้ป่วยเข้า ICU (สำหรับแพทย์/พยาบาล)")
with st.form("icu_request_form", clear_on_submit=True):
    col_f1, col_f2 = st.columns(2)
    with col_f1:
        patient_name = st.text_input("ชื่อ-นามสกุล ผู้ป่วย")
        symptom_detail = st.text_area("อาการเบื้องต้น / สัญญาณชีพ")
    with col_f2:
        triage_level = st.selectbox(
            "ระดับความรุนแรง (Triage)",
            ["🔴 วิกฤตสีแดง (Critical) - เสี่ยงเสียชีวิตสูง", 
             "🟡 เร่งด่วนสีเหลือง (Urgent) - อาการรุนแรงคงที่", 
             "🟢 ไม่รุนแรงสีเขียว (Non-Urgent) - สังเกตอาการ"]
        )
    
    submit_btn = st.form_submit_button("ส่งคำขอจองเตียง ICU")

    if submit_btn:
        if patient_name and symptom_detail:
            score = 1 if "🔴" in triage_level else (2 if "🟡" in triage_level else 3)
            
            st.session_state.queue_list.append({
                "id": st.session_state.id_counter,
                "name": patient_name,
                "symptom": symptom_detail,
                "level": triage_level.split(" - ")[0],
                "score": score
            })
            st.session_state.id_counter += 1
            st.success(f"ส่งคำขอของ {patient_name} เข้าสู่ระบบคิวเรียบร้อยแล้ว!")
            st.rerun()
        else:
            st.error("กรุณากรอกข้อมูลให้ครบถ้วน")

st.markdown("---")

# --- ส่วนที่ 3: ตารางคิวและการจัดการแบบอิสระ ---
st.subheader("📋 รายการคิวผู้ป่วยรอเข้า ICU (แพทย์สามารถเลือกกดรับใครก่อนก็ได้)")

if st.session_state.queue_list:
    df_queue = pd.DataFrame(st.session_state.queue_list)
    df_queue = df_queue.sort_values(by="score").reset_index(drop=True)
    
    for idx, row in df_queue.iterrows():
        with st.container():
            c_idx, c_name, c_level, c_sym, c_act = st.columns([1, 3, 3, 4, 2])
            
            c_idx.write(f"**คิวที่ {idx+1}**")
            c_name.write(row['name'])
            c_level.write(row['level'])
            c_sym.write(row['symptom'])
            
            if available_beds > 0:
                if c_act.button("✅ รับเข้า ICU", key=f"btn_{row['id']}"):
                    st.session_state.allocated_beds += 1
                    st.session_state.queue_list = [p for p in st.session_state.queue_list if p['id'] != row['id']]
                    st.rerun()
            else:
                c_act.write("⚠️ เตียงเต็ม")
        st.markdown("<hr style='margin:0.5rem 0; opacity:0.2;'>", unsafe_allow_html=True)
        
else:
    st.info("🎉 ไม่มีผู้ป่วยค้างอยู่ในคิว")