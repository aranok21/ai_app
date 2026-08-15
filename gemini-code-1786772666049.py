import streamlit as st
import re

# ==========================================
# 1. 자동 채점 엔진 (Core Grading Engine)
# ==========================================

def grade_set1(q1_1, q1_2, q1_3, q2_1, q2_2, q3_1_vis, q3_1_eff, q3_2_aud, q3_2_eff):
    results = {}
    
    # --------------------------------------
    # [서·논술형 1] 표 정리하기 (총 3점)
    # --------------------------------------
    # (1) ㉠ : 쉬움/친숙/노력 적음
    q1_1_pass = any(k in q1_1 for k in ['쉬운', '쉽', '친숙', '노력', '부담 없는', '쉬운 취미'])
    results['q1_1'] = {
        'pass': q1_1_pass,
        'score': 1.0 if q1_1_pass else 0.0,
        'msg': "정답입니다." if q1_1_pass else "오답: '쉬운 과제', '친숙한 과목', '노력이 적게 드는 과제' 등의 난이도/속성이 포함되어야 합니다."
    }

    # (2) ㉡ : 혼자 + 차분/집중/연습
    q1_2_pass = ('혼자' in q1_2) and any(k in q1_2 for k in ['집중', '차분', '연습', '익숙'])
    results['q1_2'] = {
        'pass': q1_2_pass,
        'score': 1.0 if q1_2_pass else 0.0,
        'msg': "정답입니다." if q1_2_pass else "오답: '혼자'서 '집중/연습/차분하게 공부함'의 의미가 드러나야 합니다."
    }

    # (3) ㉢ : 사회적 억제 (정확한 용어)
    q1_3_pass = ('사회적 억제' in q1_3.replace(" ", ""))
    results['q1_3'] = {
        'pass': q1_3_pass,
        'score': 1.0 if q1_3_pass else 0.0,
        'msg': "정답입니다." if q1_3_pass else "오답: 정확한 학술 용어인 '사회적 억제'가 기술되어야 합니다."
    }

    # --------------------------------------
    # [서·논술형 2] 설명문 작성 (총 4점)
    # --------------------------------------
    def extract_method(text):
        match = re.search(r'\(([^)]+)\)', text)
        return match.group(1).strip() if match else None

    m1 = extract_method(q2_1)
    m2 = extract_method(q2_2)

    # 오개념 검사: 쉬운 과제에 '혼자', 어려운 과제에 '함께'를 적은 경우
    q2_1_misconcept = any(k in q2_1 for k in ['혼자', '독서실'])
    q2_2_misconcept = any(k in q2_2 for k in ['함께', '모임', '같이', '도서관', '커피숍'])

    # (1) 문장 채점 (2점)
    q2_1_score = 0.0
    q2_1_reasons = []
    if not m1:
        q2_1_reasons.append("문장 끝에 (설명방법) 표기가 누락되었습니다.")
    elif q2_1_misconcept:
        q2_1_reasons.append("오개념: 쉬운 과제에는 타인과 함께하는 환경이 제시되어야 합니다.")
    else:
        # 방법별 특성 반영 여부 검사
        valid_content = False
        if any(m in m1 for m in ['예시', '예']):
            valid_content = any(k in q2_1 for k in ['도서관', '커피숍', '모임', '예를 들어', '처럼'])
        elif any(m in m1 for m in ['정의']):
            valid_content = any(k in q2_1 for k in ['란', '의미한다', '뜻한다', '말한다'])
        elif any(m in m1 for m in ['인과']):
            valid_content = any(k in q2_1 for k in ['때문에', '의해', '인해', '효율적이다'])
        elif any(m in m1 for m in ['대조', '비교']):
            valid_content = any(k in q2_1 for k in ['반면', '달리', '비해'])
        else:
            valid_content = True # 기타 인정 가능한 설명 방법

        if valid_content:
            q2_1_score = 2.0
            q2_1_reasons.append("조건 및 내용 만족 (2점)")
        else:
            q2_1_score = 1.0
            q2_1_reasons.append("내용은 맞으나 선택한 설명 방법의 특성이 문장에 충분히 드러나지 않음 (1점)")

    results['q2_1'] = {'score': q2_1_score, 'msg': " / ".join(q2_1_reasons)}

    # (2) 문장 채점 (2점)
    q2_2_score = 0.0
    q2_2_reasons = []
    if not m2:
        q2_2_reasons.append("문장 끝에 (설명방법) 표기가 누락되었습니다.")
    elif m1 and m2 and (m1 == m2):
        q2_2_reasons.append(f"오답: (1)과 (2)에 동일한 설명 방법({m1})이 중복 사용되었습니다.")
    elif q2_2_misconcept:
        q2_2_reasons.append("오개념: 어려운 과제에는 혼자 차분히 집중하는 환경이 제시되어야 합니다.")
    else:
        valid_content = False
        if any(m in m2 for m in ['대조', '비교']):
            valid_content = any(k in q2_2 for k in ['반면', '달리', '비해', '보다', '달라'])
        elif any(m in m2 for m in ['인과']):
            valid_content = any(k in q2_2 for k in ['때문에', '따라서', '위해', '효과적이다'])
        elif any(m in m2 for m in ['예시', '예']):
            valid_content = any(k in q2_2 for k in ['방', '1인', '독서실', '예를 들어'])
        else:
            valid_content = True

        if valid_content:
            q2_2_score = 2.0
            q2_2_reasons.append("조건 및 내용 만족 (2점)")
        else:
            q2_2_score = 1.0
            q2_2_reasons.append("내용은 맞으나 선택한 설명 방법의 특성이 문장에 충분히 드러나지 않음 (1점)")

    results['q2_2'] = {'score': q2_2_score, 'msg': " / ".join(q2_2_reasons)}

    # --------------------------------------
    # [서·논술형 3] 영상 기획안 (총 6점)
    # --------------------------------------
    # (1) 시각 요소 Ⓐ (3점 = 연출 1.5 + 효과 1.5)
    vis_plan_pass = any(k in q3_1_vis for k in ['혼자', '1인', '방', '독서실', '몰두', '집중'])
    vis_eff_pass = any(k in q3_1_eff for k in ['타인', '자극', '시선', '벗어나', '차분', '집중'])
    vis_score = (1.5 if vis_plan_pass else 0) + (1.5 if vis_eff_pass else 0)
    results['q3_1'] = {
        'score': vis_score,
        'msg': f"시각 연출: {'통과' if vis_plan_pass else '오답(혼자 공부하는 모습 필요)'} / 시각 효과: {'통과' if vis_eff_pass else '오답(타인/자극 차단 및 집중 효과 명시 필요)'}"
    }

    # (2) 청각 요소 Ⓑ (3점 = 연출 1.5 + 효과 1.5)
    aud_plan_pass = any(k in q3_2_aud for k in ['조용', '잔잔', '정적', '초침', '소음 최소화', '무음'])
    aud_eff_pass = any(k in q3_2_eff for k in ['자극', '소음', '줄여', '가라앉히', '차분', '집중'])
    aud_score = (1.5 if aud_plan_pass else 0) + (1.5 if aud_eff_pass else 0)
    results['q3_2'] = {
        'score': aud_score,
        'msg': f"청각 연출: {'통과' if aud_plan_pass else '오답(고요함/잔잔한 소리 연출 필요)'} / 청각 효과: {'통과' if aud_eff_pass else '오답(소음 차단 및 차분한 분위기 형성 효과 필요)'}"
    }

    return results


def grade_set2(q1_1, q1_2, q1_3, q2_1, q2_2, q3_1_vis, q3_1_eff, q3_2_aud, q3_2_eff):
    results = {}
    
    # [서·논술형 1] 표 정리하기 (총 3점)
    q1_1_pass = ('고여' in q1_1) and ('물' in q1_1)
    results['q1_1'] = {
        'pass': q1_1_pass, 'score': 1.0 if q1_1_pass else 0.0,
        'msg': "정답입니다." if q1_1_pass else "오답: '고여 있는 물' 비유가 포함되어야 합니다."
    }

    q1_2_pass = any(k in q1_2 for k in ['이동하지 않', '머물러', '정지', '움직이지 않'])
    results['q1_2'] = {
        'pass': q1_2_pass, 'score': 1.0 if q1_2_pass else 0.0,
        'msg': "정답입니다." if q1_2_pass else "오답: 전하가 '이동하지 않음' 또는 '머물러 있음'이 드러나야 합니다."
    }

    q1_3_pass = any(k in q1_3 for k in ['위험하지 않', '피해가 없', '위험 없음'])
    results['q1_3'] = {
        'pass': q1_3_pass, 'score': 1.0 if q1_3_pass else 0.0,
        'msg': "정답입니다." if q1_3_pass else "오답: 실생활 전기와 대비되는 '위험하지 않음' 속성이 들어가야 합니다."
    }

    # [서·논술형 2] 설명문 작성 (총 4점)
    def extract_method(text):
        match = re.search(r'\(([^)]+)\)', text)
        return match.group(1).strip() if match else None

    m1 = extract_method(q2_1)
    m2 = extract_method(q2_2)

    # 오개념 검사: 정전기에 '흐르는 물'을 적용한 경우
    q2_misconcept = ('정전기' in q2_1 and '흐르는 물' in q2_1) or ('정전기' in q2_2 and '흐르는 물' in q2_2 and '달리' not in q2_2 and '아니' not in q2_2)

    q2_1_score = 2.0 if (m1 and not q2_misconcept) else (0.0 if q2_misconcept else 1.0)
    q2_2_score = 2.0 if (m2 and m1 != m2 and not q2_misconcept) else 0.0

    results['q2_1'] = {'score': q2_1_score, 'msg': "정답 (2점)" if q2_1_score == 2.0 else "오답/감점: 설명방법 누락 또는 내용 오류"}
    results['q2_2'] = {'score': q2_2_score, 'msg': "정답 (2점)" if q2_2_score == 2.0 else "오답/감점: (1)과 동일한 설명방법 중복 또는 조건 미충족"}

    # [서·논술형 3] 영상 기획안 (지문 근거 필수 반영) (총 6점)
    # 시각: 연출(높은 곳/고여있는 물) + 효과(지문 근거: 고여 있는 물/전하 정지 언급)
    vis_plan_pass = any(k in q3_1_vis for k in ['높은', '고여', '댐', '호수', '절벽'])
    vis_eff_pass = any(k in q3_1_eff for k in ['고여 있는 물', '이동하지 않', '머물러', '위험하지 않'])
    results['q3_1'] = {
        'score': (1.5 if vis_plan_pass else 0) + (1.5 if vis_eff_pass else 0),
        'msg': f"시각 연출: {'통과' if vis_plan_pass else '오답'} / 시각 효과(지문근거 포함): {'통과' if vis_eff_pass else '오답(지문 속 고여 있는 물/전하 정지 근거 필수)'}"
    }

    # 청각: 연출(고요함/정적) + 효과(지문 근거: '정(靜)'자의 의미 또는 조용함/머물러 있음)
    aud_plan_pass = any(k in q3_2_aud for k in ['고요', '정적', '물소리 없', '조용'])
    aud_eff_pass = any(k in q3_2_eff for k in ['정(靜)', '조용', '움직이지 아니', '머물러'])
    results['q3_2'] = {
        'score': (1.5 if aud_plan_pass else 0) + (1.5 if aud_eff_pass else 0),
        'msg': f"청각 연출: {'통과' if aud_plan_pass else '오답'} / 청각 효과(지문근거 포함): {'통과' if aud_eff_pass else '오답(지문 속 정(靜)자 의미/조용함 근거 필수)'}"
    }

    return results


def grade_set3(q1_1, q1_2, q1_3, q2_1, q2_2, q3_1_vis, q3_1_eff, q3_2_aud, q3_2_eff):
    results = {}
    
    # [서·논술형 1] 표 정리하기 (총 3점)
    q1_1_pass = ('로봇' in q1_1) and any(k in q1_1 for k in ['피겨', '실수 없이', '완벽'])
    results['q1_1'] = {
        'pass': q1_1_pass, 'score': 1.0 if q1_1_pass else 0.0,
        'msg': "정답입니다." if q1_1_pass else "오답: '실수 없이 완벽하게 피겨스케이팅을 하는 로봇' 비유가 드러나야 합니다."
    }

    # ㉡ 근거 포함 필수: 감정 없음 OR 철학/이야기 없음
    q1_2_pass = any(k in q1_2 for k in ['감정', '철학', '이야기']) and any(k in q1_2 for k in ['없', '못하'])
    results['q1_2'] = {
        'pass': q1_2_pass, 'score': 1.0 if q1_2_pass else 0.0,
        'msg': "정답입니다." if q1_2_pass else "오답: 단순히 '예술이 아니다'가 아니라 '감정/철학/이야기가 없다'는 근거가 표기되어야 합니다."
    }

    q1_3_pass = any(k in q1_3 for k in ['범주', '확장', '변화', '상징'])
    results['q1_3'] = {
        'pass': q1_3_pass, 'score': 1.0 if q1_3_pass else 0.0,
        'msg': "정답입니다." if q1_3_pass else "오답: '미술계 변화' 또는 '예술 범주 확장'의 가치가 기술되어야 합니다."
    }

    # [서·논술형 2] 설명문 작성 (총 4점)
    def extract_method(text):
        match = re.search(r'\(([^)]+)\)', text)
        return match.group(1).strip() if match else None

    m1 = extract_method(q2_1)
    m2 = extract_method(q2_2)

    q2_1_score = 2.0 if m1 else 1.0
    q2_2_score = 2.0 if (m2 and m1 != m2) else 0.0

    results['q2_1'] = {'score': q2_1_score, 'msg': "정답 (2점)" if q2_1_score == 2.0 else "오답/감점: 설명방법 표기 누락"}
    results['q2_2'] = {'score': q2_2_score, 'msg': "정답 (2점)" if q2_2_score == 2.0 else "오답/감점: (1)과 동일한 설명방법 중복 사용"}

    # [서·논술형 3] 영상 기획안 (지문 근거 필수 반영) (총 6점)
    vis_plan_pass = any(k in q3_1_vis for k in ['선수', '작가', '노력', '열정', '고민', '고뇌', '눈물'])
    vis_eff_pass = any(k in q3_1_eff for k in ['경험', '관점', '철학', '환경', '감정', '마음을 울림'])
    results['q3_1'] = {
        'score': (1.5 if vis_plan_pass else 0) + (1.5 if vis_eff_pass else 0),
        'msg': f"시각 연출: {'통과' if vis_plan_pass else '오답'} / 시각 효과(지문근거 포함): {'통과' if vis_eff_pass else '오답(지문 속 작가의 경험/관점/철학/울림 근거 필수)'}"
    }

    aud_plan_pass = any(k in q3_2_aud for k in ['숨소리', '환호성', '클래식', '서정적', '따뜻한'])
    aud_eff_pass = any(k in q3_2_eff for k in ['감정', '울림', '대비', '기계음'])
    results['q3_2'] = {
        'score': (1.5 if aud_plan_pass else 0) + (1.5 if aud_eff_pass else 0),
        'msg': f"청각 연출: {'통과' if aud_plan_pass else '오답'} / 청각 효과(지문근거 포함): {'통과' if aud_eff_pass else '오답(지문 속 감정의 울림/기계음과 대비 근거 필수)'}"
    }

    return results


# ==========================================
# 2. Streamlit UI 메인 화면
# ==========================================

st.set_page_config(page_title="서논술형 자동 채점 시스템", layout="wide")

st.title("📝 서논술형 답안 자동 채점 & 연습 시스템")
st.caption("2회시험 대비 서논술형 연습 문항 1~3세트 채점 엔진")

set_choice = st.sidebar.selectbox("채점할 문항 세트를 선택하세요", ["1번 세트 (사회적 촉진/억제)", "2번 세트 (정전기 vs 실생활 전기)", "3번 세트 (AI 그림 vs 인간 예술)"])

st.markdown("---")

# ------------------------------------------
# 1번 세트 UI
# ------------------------------------------
if "1번 세트" in set_choice:
    st.header("📌 [1번 세트] 사회적 촉진과 사회적 억제")
    
    with st.expander("💡 모범 답안 및 선택지 보기"):
        st.markdown("""
        * **[서·논술형 1]**
          * (1) ㉠: 비교적 쉬운 취미 생활이나 큰 노력을 들일 필요가 없는 과제 (또는 친숙한 과목)
          * (2) ㉡: 차분하게 혼자 집중하는 시간을 가짐
          * (3) ㉢: 사회적 억제
        * **[서·논술형 2] 모범 답안 선택지 (2가지 예시)**
          * **(1)** 비교적 쉬운 과제를 할 때는 커피숍이나 도서관처럼 다른 사람들과 함께하는 환경이 효율적이다. **(예시)**
          * **(2)** 반면에 지나치게 어렵거나 복잡한 과제를 할 때는 차분하게 혼자 집중하는 시간을 갖는 것이 바람직하다. **(비교와 대조)**
        """)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("[서·논술형 1] 표 정리")
        q1_1 = st.text_input("㉠ 내용 입력:", key="s1_1")
        q1_2 = st.text_input("㉡ 내용 입력:", key="s1_2")
        q1_3 = st.text_input("㉢ 용어 입력:", key="s1_3")

        st.subheader("[서·논술형 2] 설명문 작성")
        q2_1 = st.text_area("(1) 문장 입력 (끝에 설명방법 명시):", key="s1_2_1")
        q2_2 = st.text_area("(2) 문장 입력 (끝에 설명방법 명시):", key="s1_2_2")

    with col2:
        st.subheader("[서·논술형 3] 영상 기획안")
        q3_1_vis = st.text_input("(1) 시각 요소 Ⓐ 연출 계획:", key="s1_3_v")
        q3_1_eff = st.text_area("(1) 시각 요소 Ⓐ 연출 효과:", key="s1_3_ve")
        q3_2_aud = st.text_input("(2) 청각 요소 Ⓑ 연출 계획:", key="s1_3_a")
        q3_2_eff = st.text_area("(2) 청각 요소 Ⓑ 연출 효과:", key="s1_3_ae")

    if st.button("1번 세트 자동 채점하기", type="primary"):
        res = grade_set1(q1_1, q1_2, q1_3, q2_1, q2_2, q3_1_vis, q3_1_eff, q3_2_aud, q3_2_eff)
        total_score = sum(item['score'] for item in res.values())
        
        st.markdown("### 📊 채점 결과 리포트")
        st.metric("총점", f"{total_score} / 13.0 점")
        
        for q_id, info in res.items():
            st.write(f"**[{q_id}] 점수:** {info['score']}점 - {info['msg']}")

# ------------------------------------------
# 2번 세트 UI
# ------------------------------------------
elif "2번 세트" in set_choice:
    st.header("📌 [2번 세트] 정전기와 실생활 전기의 비교")
    
    with st.expander("💡 모범 답안 및 선택지 보기"):
        st.markdown("""
        * **[서·논술형 1]**
          * (1) ㉠: 높은 곳에 고여 있는 물
          * (2) ㉡: 전하가 이동하지 않고 머물러 있음
          * (3) ㉢: 위험하지 않음
        * **[서·논술형 2] 모범 답안 선택지**
          * **(1)** 정전기란 전하가 정지 상태로 있어 그 분포가 시간적으로 변화하지 않는 전기를 말한다. **(정의)**
          * **(2)** 실생활 전기가 '흐르는 물'이라면 정전기는 '높은 곳에 고여 있는 물'과 같아서 위험하지 않다. **(비교와 대조)**
        """)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("[서·논술형 1] 표 정리")
        q1_1 = st.text_input("㉠ 비유 입력:", key="s2_1")
        q1_2 = st.text_input("㉡ 전하 상태 입력:", key="s2_2")
        q1_3 = st.text_input("㉢ 위험성 입력:", key="s2_3")

        st.subheader("[서·논술형 2] 설명문 작성")
        q2_1 = st.text_area("(1) 문장 입력:", key="s2_2_1")
        q2_2 = st.text_area("(2) 문장 입력:", key="s2_2_2")

    with col2:
        st.subheader("[서·논술형 3] 영상 기획안 (지문 근거 필수)")
        q3_1_vis = st.text_input("(1) 시각 요소 Ⓐ 연출 계획:", key="s2_3_v")
        q3_1_eff = st.text_area("(1) 시각 요소 Ⓐ 연출 효과 (지문 근거 포함):", key="s2_3_ve")
        q3_2_aud = st.text_input("(2) 청각 요소 Ⓑ 연출 계획:", key="s2_3_a")
        q3_2_eff = st.text_area("(2) 청각 요소 Ⓑ 연출 효과 (지문 근거 포함):", key="s2_3_ae")

    if st.button("2번 세트 자동 채점하기", type="primary"):
        res = grade_set2(q1_1, q1_2, q1_3, q2_1, q2_2, q3_1_vis, q3_1_eff, q3_2_aud, q3_2_eff)
        total_score = sum(item['score'] for item in res.values())
        
        st.markdown("### 📊 채점 결과 리포트")
        st.metric("총점", f"{total_score} / 13.0 점")
        
        for q_id, info in res.items():
            st.write(f"**[{q_id}] 점수:** {info['score']}점 - {info['msg']}")

# ------------------------------------------
# 3번 세트 UI
# ------------------------------------------
else:
    st.header("📌 [3번 세트] 인공지능 그림과 인간 예술")
    
    with st.expander("💡 모범 답안 및 선택지 보기"):
        st.markdown("""
        * **[서·논술형 1]**
          * (1) ㉠: 실수 없이 완벽하게 피겨 스케이팅을 해내는 로봇
          * (2) ㉡: 감정이 없고 독자적인 철학이나 이야기가 없으므로 예술로 보기 어렵다.
          * (3) ㉢: 기존 미술계에 변화를 주고 예술의 범주를 확장한다는 상징적 가치가 있다.
        * **[서·논술형 2] 모범 답안 선택지**
          * **(1)** 인공 지능 그림의 대표적인 예로는 1만 5,000점의 초상화를 토대로 그려진 「에드몽 드 벨라미」가 있다. **(예시)**
          * **(2)** 인간의 작품은 작가의 감정과 경험이 담겨 마음을 울리지만 인공 지능 그림은 감정과 철학이 없어 예술로 보기 어렵다. **(비교와 대조)**
        """)

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("[서·논술형 1] 표 정리")
        q1_1 = st.text_input("㉠ 비유 입력:", key="s3_1")
        q1_2 = st.text_input("㉡ 예술 판단 여부 및 근거:", key="s3_2")
        q1_3 = st.text_input("㉢ 예술로서의 가치:", key="s3_3")

        st.subheader("[서·논술형 2] 설명문 작성")
        q2_1 = st.text_area("(1) 문장 입력:", key="s3_2_1")
        q2_2 = st.text_area("(2) 문장 입력:", key="s3_2_2")

    with col2:
        st.subheader("[서·논술형 3] 영상 기획안 (지문 근거 필수)")
        q3_1_vis = st.text_input("(1) 시각 요소 Ⓐ 연출 계획:", key="s3_3_v")
        q3_1_eff = st.text_area("(1) 시각 요소 Ⓐ 연출 효과 (지문 근거 포함):", key="s3_3_ve")
        q3_2_aud = st.text_input("(2) 청각 요소 Ⓑ 연출 계획:", key="s3_3_a")
        q3_2_eff = st.text_area("(2) 청각 요소 Ⓑ 연출 효과 (지문 근거 포함):", key="s3_3_ae")

    if st.button("3번 세트 자동 채점하기", type="primary"):
        res = grade_set3(q1_1, q1_2, q1_3, q2_1, q2_2, q3_1_vis, q3_1_eff, q3_2_aud, q3_2_eff)
        total_score = sum(item['score'] for item in res.values())
        
        st.markdown("### 📊 채점 결과 리포트")
        st.metric("총점", f"{total_score} / 13.0 점")
        
        for q_id, info in res.items():
            st.write(f"**[{q_id}] 점수:** {info['score']}점 - {info['msg']}")