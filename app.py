import streamlit as st
import json
import os
from datetime import datetime
from typing import List, Dict
import pandas as pd

# 페이지 설정
st.set_page_config(
    page_title="토평고 반대항 경기",
    page_icon="⚽",
    layout="wide"
)

# 데이터 파일 경로
DATA_DIR = "data"
SCHEDULE_FILE = os.path.join(DATA_DIR, "schedule.json")
RESULTS_FILE = os.path.join(DATA_DIR, "results.json")
PREDICTIONS_FILE = os.path.join(DATA_DIR, "predictions.json")
ALLSTAR_VOTES_FILE = os.path.join(DATA_DIR, "allstar_votes.json")
PLAYERS_FILE = os.path.join(DATA_DIR, "players.json")
ADMIN_CODE_FILE = os.path.join(DATA_DIR, "admin_code.txt")

# 데이터 디렉토리 생성
os.makedirs(DATA_DIR, exist_ok=True)

# 관리자 코드 초기화 (기본값: "admin123")
if not os.path.exists(ADMIN_CODE_FILE):
    with open(ADMIN_CODE_FILE, "w", encoding="utf-8") as f:
        f.write("admin123")

def load_admin_code():
    """관리자 코드 로드"""
    try:
        with open(ADMIN_CODE_FILE, "r", encoding="utf-8") as f:
            return f.read().strip()
    except:
        return "admin123"

def load_json(file_path, default=[]):
    """JSON 파일 로드"""
    if os.path.exists(file_path):
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return default
    return default

def save_json(file_path, data):
    """JSON 파일 저장"""
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def check_admin():
    """관리자 권한 확인"""
    if "is_admin" not in st.session_state:
        st.session_state.is_admin = False
    return st.session_state.is_admin

def login_admin():
    """관리자 로그인"""
    admin_code = load_admin_code()
    input_code = st.text_input("관리자 접속 코드를 입력하세요:", type="password")
    if st.button("로그인"):
        if input_code == admin_code:
            st.session_state.is_admin = True
            st.success("관리자로 로그인되었습니다!")
            st.rerun()
        else:
            st.error("잘못된 접속 코드입니다.")

# 세션 상태 초기화
if "is_admin" not in st.session_state:
    st.session_state.is_admin = False

# 사이드바 네비게이션
st.sidebar.title("⚽ 토평고 반대항")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "메뉴 선택",
    ["🏠 홈", "📅 경기 스케줄표", "📊 경기 결과", "🎯 승부 예측", "⭐ 올스타 투표"]
)

# 관리자 로그인
st.sidebar.markdown("---")
if not check_admin():
    st.sidebar.markdown("### 관리자")
    login_admin()
else:
    st.sidebar.success("✅ 관리자 모드")
    if st.sidebar.button("로그아웃"):
        st.session_state.is_admin = False
        st.rerun()

# 메인 페이지
if page == "🏠 홈":
    st.title("⚽ 토평고 반대항 경기 웹사이트")
    st.markdown("---")
    
    st.markdown("""
    ### 환영합니다! 👋
    
    이 웹사이트는 토평고등학교 반대항 축구 경기를 위한 정보 공유 플랫폼입니다.
    
    #### 주요 기능
    - 📅 **경기 스케줄표**: 다가오는 경기 일정 확인
    - 📊 **경기 결과**: 진행된 경기의 결과 및 세부사항 확인
    - 🎯 **승부 예측**: 경기 전 승부 예측 및 투표
    - ⭐ **올스타 투표**: 올스타전 선수 투표
    
    #### 사용 방법
    1. 왼쪽 사이드바에서 원하는 메뉴를 선택하세요.
    2. 경기 결과나 스케줄을 확인하세요.
    3. 승부 예측에 참여하세요.
    4. 올스타전이 진행될 때 투표에 참여하세요.
    """)
    
    # 최근 경기 결과 미리보기
    st.markdown("---")
    st.subheader("📊 최근 경기 결과")
    results = load_json(RESULTS_FILE)
    if results:
        recent_results = sorted(results, key=lambda x: x.get("date", ""), reverse=True)[:3]
        for result in recent_results:
            st.markdown(f"""
            **{result.get('date', '날짜 미상')}**  
            {result.get('team1', '팀1')} vs {result.get('team2', '팀2')}  
            **{result.get('score1', 0)} : {result.get('score2', 0)}**
            """)
    else:
        st.info("아직 등록된 경기 결과가 없습니다.")

elif page == "📅 경기 스케줄표":
    st.title("📅 반대항 경기 스케줄표")
    st.markdown("---")
    
    schedules = load_json(SCHEDULE_FILE)
    
    if check_admin():
        st.subheader("📝 스케줄 추가/수정")
        with st.form("schedule_form"):
            col1, col2 = st.columns(2)
            with col1:
                schedule_date = st.date_input("경기 날짜")
                team1 = st.text_input("팀1 (반 이름)")
            with col2:
                schedule_time = st.time_input("경기 시간")
                team2 = st.text_input("팀2 (반 이름)")
            
            submit = st.form_submit_button("스케줄 추가")
            
            if submit:
                new_schedule = {
                    "date": str(schedule_date),
                    "time": str(schedule_time),
                    "team1": team1,
                    "team2": team2,
                    "id": len(schedules) + 1
                }
                schedules.append(new_schedule)
                save_json(SCHEDULE_FILE, schedules)
                st.success("스케줄이 추가되었습니다!")
                st.rerun()
        
        st.markdown("---")
        st.subheader("🗑️ 스케줄 삭제")
        if schedules:
            schedule_ids = [f"{s.get('date', '')} - {s.get('team1', '')} vs {s.get('team2', '')}" for s in schedules]
            selected_schedule = st.selectbox("삭제할 스케줄 선택", schedule_ids)
            if st.button("삭제"):
                idx = schedule_ids.index(selected_schedule)
                schedules.pop(idx)
                save_json(SCHEDULE_FILE, schedules)
                st.success("스케줄이 삭제되었습니다!")
                st.rerun()
    
    st.markdown("---")
    st.subheader("📋 경기 일정")
    
    if schedules:
        # 날짜순 정렬
        sorted_schedules = sorted(schedules, key=lambda x: x.get("date", ""))
        
        # 데이터프레임으로 표시
        df_data = []
        for schedule in sorted_schedules:
            df_data.append({
                "날짜": schedule.get("date", ""),
                "시간": schedule.get("time", ""),
                "팀1": schedule.get("team1", ""),
                "vs": "vs",
                "팀2": schedule.get("team2", "")
            })
        
        df = pd.DataFrame(df_data)
        st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("등록된 경기 스케줄이 없습니다.")

elif page == "📊 경기 결과":
    st.title("📊 반대항 경기 결과")
    st.markdown("---")
    
    results = load_json(RESULTS_FILE)
    
    if check_admin():
        st.subheader("📝 경기 결과 추가/수정")
        with st.form("result_form"):
            col1, col2 = st.columns(2)
            with col1:
                result_date = st.date_input("경기 날짜")
                team1 = st.text_input("팀1 (반 이름)")
                score1 = st.number_input("팀1 점수", min_value=0, value=0)
            with col2:
                result_time = st.time_input("경기 시간")
                team2 = st.text_input("팀2 (반 이름)")
                score2 = st.number_input("팀2 점수", min_value=0, value=0)
            
            details = st.text_area("경기 세부사항 (득점자, 주요 장면 등)")
            is_error = st.checkbox("오류 표시 (잘못된 결과인 경우)")
            
            submit = st.form_submit_button("결과 추가")
            
            if submit:
                new_result = {
                    "date": str(result_date),
                    "time": str(result_time),
                    "team1": team1,
                    "team2": team2,
                    "score1": score1,
                    "score2": score2,
                    "details": details,
                    "is_error": is_error,
                    "id": len(results) + 1
                }
                results.append(new_result)
                save_json(RESULTS_FILE, results)
                st.success("경기 결과가 추가되었습니다!")
                st.rerun()
        
        st.markdown("---")
        st.subheader("✏️ 경기 결과 수정")
        if results:
            result_ids = [f"{r.get('date', '')} - {r.get('team1', '')} vs {r.get('team2', '')}" for r in results]
            selected_result = st.selectbox("수정할 경기 결과 선택", result_ids)
            
            if st.button("선택한 결과 수정"):
                idx = result_ids.index(selected_result)
                result = results[idx]
                
                with st.form("edit_result_form"):
                    col1, col2 = st.columns(2)
                    with col1:
                        edit_date = st.date_input("경기 날짜", value=datetime.strptime(result.get("date", "2024-01-01"), "%Y-%m-%d").date())
                        edit_team1 = st.text_input("팀1", value=result.get("team1", ""))
                        edit_score1 = st.number_input("팀1 점수", min_value=0, value=result.get("score1", 0))
                    with col2:
                        edit_time = st.time_input("경기 시간", value=datetime.strptime(result.get("time", "12:00"), "%H:%M").time())
                        edit_team2 = st.text_input("팀2", value=result.get("team2", ""))
                        edit_score2 = st.number_input("팀2 점수", min_value=0, value=result.get("score2", 0))
                    
                    edit_details = st.text_area("경기 세부사항", value=result.get("details", ""))
                    edit_is_error = st.checkbox("오류 표시", value=result.get("is_error", False))
                    
                    if st.form_submit_button("수정 완료"):
                        results[idx] = {
                            "date": str(edit_date),
                            "time": str(edit_time),
                            "team1": edit_team1,
                            "team2": edit_team2,
                            "score1": edit_score1,
                            "score2": edit_score2,
                            "details": edit_details,
                            "is_error": edit_is_error,
                            "id": result.get("id", idx + 1)
                        }
                        save_json(RESULTS_FILE, results)
                        st.success("경기 결과가 수정되었습니다!")
                        st.rerun()
        
        st.markdown("---")
        st.subheader("🗑️ 경기 결과 삭제")
        if results:
            result_ids_del = [f"{r.get('date', '')} - {r.get('team1', '')} vs {r.get('team2', '')}" for r in results]
            selected_result_del = st.selectbox("삭제할 경기 결과 선택", result_ids_del, key="delete_select")
            if st.button("삭제", key="delete_btn"):
                idx = result_ids_del.index(selected_result_del)
                results.pop(idx)
                save_json(RESULTS_FILE, results)
                st.success("경기 결과가 삭제되었습니다!")
                st.rerun()
    
    st.markdown("---")
    st.subheader("📋 경기 결과 목록")
    
    if results:
        # 날짜순 정렬 (최신순)
        sorted_results = sorted(results, key=lambda x: x.get("date", ""), reverse=True)
        
        for result in sorted_results:
            with st.container():
                # 오류 표시인 경우 색상 변경
                if result.get("is_error", False):
                    st.markdown(f"""
                    <div style='background-color: #ffcccc; padding: 15px; border-radius: 10px; margin: 10px 0; border-left: 5px solid #ff0000;'>
                    <h3 style='color: #ff0000;'>⚠️ 오류 표시</h3>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div style='background-color: #f0f0f0; padding: 15px; border-radius: 10px; margin: 10px 0;'>
                    """, unsafe_allow_html=True)
                
                col1, col2, col3 = st.columns([2, 1, 2])
                with col1:
                    st.markdown(f"### {result.get('team1', '팀1')}")
                    st.markdown(f"# {result.get('score1', 0)}")
                with col2:
                    st.markdown("<br>", unsafe_allow_html=True)
                    st.markdown("### vs")
                    st.markdown(f"**{result.get('date', '')}**")
                    if result.get('time'):
                        st.markdown(f"*{result.get('time', '')}*")
                with col3:
                    st.markdown(f"### {result.get('team2', '팀2')}")
                    st.markdown(f"# {result.get('score2', 0)}")
                
                if result.get("details"):
                    st.markdown("---")
                    st.markdown(f"**세부사항:** {result.get('details', '')}")
                
                st.markdown("</div>", unsafe_allow_html=True)
    else:
        st.info("등록된 경기 결과가 없습니다.")

elif page == "🎯 승부 예측":
    st.title("🎯 승부 예측")
    st.markdown("---")
    
    schedules = load_json(SCHEDULE_FILE)
    results = load_json(RESULTS_FILE)
    predictions = load_json(PREDICTIONS_FILE)
    
    # 이미 진행된 경기 필터링
    completed_dates = {f"{r.get('team1', '')} vs {r.get('team2', '')}": r.get('date', '') for r in results}
    upcoming_schedules = []
    
    for schedule in schedules:
        match_key = f"{schedule.get('team1', '')} vs {schedule.get('team2', '')}"
        if match_key not in completed_dates:
            upcoming_schedules.append(schedule)
    
    if not upcoming_schedules:
        st.info("예측 가능한 경기가 없습니다. 모든 경기가 완료되었거나 스케줄이 등록되지 않았습니다.")
    else:
        st.subheader("📋 예측 가능한 경기")
        
        for schedule in upcoming_schedules:
            with st.container():
                st.markdown(f"""
                <div style='background-color: #e8f4f8; padding: 15px; border-radius: 10px; margin: 10px 0;'>
                <h3>{schedule.get('date', '')} {schedule.get('time', '')}</h3>
                <h4>{schedule.get('team1', '팀1')} vs {schedule.get('team2', '팀2')}</h4>
                </div>
                """, unsafe_allow_html=True)
                
                match_id = f"{schedule.get('date', '')}_{schedule.get('team1', '')}_{schedule.get('team2', '')}"
                
                # 예측 통계
                match_predictions = [p for p in predictions if p.get("match_id") == match_id]
                team1_votes = sum(1 for p in match_predictions if p.get("prediction") == schedule.get('team1', ''))
                team2_votes = sum(1 for p in match_predictions if p.get("prediction") == schedule.get('team2', ''))
                total_votes = team1_votes + team2_votes
                
                col1, col2, col3 = st.columns([1, 1, 1])
                with col1:
                    st.metric(schedule.get('team1', '팀1'), f"{team1_votes}표", 
                             delta=f"{int(team1_votes/total_votes*100) if total_votes > 0 else 0}%")
                with col2:
                    st.metric("총 투표", f"{total_votes}표")
                with col3:
                    st.metric(schedule.get('team2', '팀2'), f"{team2_votes}표",
                             delta=f"{int(team2_votes/total_votes*100) if total_votes > 0 else 0}%")
                
                # 투표하기
                st.markdown("---")
                prediction_choice = st.radio(
                    f"{schedule.get('team1', '팀1')} vs {schedule.get('team2', '팀2')} 승부 예측",
                    [schedule.get('team1', '팀1'), schedule.get('team2', '팀2'), "무승부"],
                    key=f"pred_{match_id}"
                )
                
                voter_name = st.text_input("이름 (선택사항)", key=f"name_{match_id}")
                
                if st.button("투표하기", key=f"vote_{match_id}"):
                    # 기존 투표 확인 (같은 이름이면 업데이트)
                    existing_idx = None
                    if voter_name:
                        for i, p in enumerate(predictions):
                            if p.get("match_id") == match_id and p.get("voter_name") == voter_name:
                                existing_idx = i
                                break
                    
                    new_prediction = {
                        "match_id": match_id,
                        "date": schedule.get('date', ''),
                        "team1": schedule.get('team1', ''),
                        "team2": schedule.get('team2', ''),
                        "prediction": prediction_choice,
                        "voter_name": voter_name if voter_name else "익명",
                        "timestamp": datetime.now().isoformat()
                    }
                    
                    if existing_idx is not None:
                        predictions[existing_idx] = new_prediction
                        st.success("투표가 수정되었습니다!")
                    else:
                        predictions.append(new_prediction)
                        st.success("투표가 완료되었습니다!")
                    
                    save_json(PREDICTIONS_FILE, predictions)
                    st.rerun()
                
                st.markdown("</div>", unsafe_allow_html=True)
                st.markdown("<br>", unsafe_allow_html=True)

elif page == "⭐ 올스타 투표":
    st.title("⭐ 올스타 투표")
    st.markdown("---")
    
    players = load_json(PLAYERS_FILE)
    allstar_votes = load_json(ALLSTAR_VOTES_FILE)
    
    if check_admin():
        st.subheader("👥 선수 명단 관리")
        st.markdown("각 반의 선수 명단을 등록하세요.")
        
        with st.form("player_form"):
            class_name = st.text_input("반 이름")
            player_name = st.text_input("선수 이름")
            
            if st.form_submit_button("선수 추가"):
                if class_name and player_name:
                    # 반별로 선수 관리
                    class_players = [p for p in players if p.get("class") == class_name]
                    if not any(p.get("name") == player_name for p in class_players):
                        players.append({
                            "class": class_name,
                            "name": player_name,
                            "id": len(players) + 1
                        })
                        save_json(PLAYERS_FILE, players)
                        st.success(f"{class_name} 반에 {player_name} 선수가 추가되었습니다!")
                        st.rerun()
                    else:
                        st.warning("이미 등록된 선수입니다.")
        
        st.markdown("---")
        st.subheader("🗑️ 선수 삭제")
        if players:
            player_list = [f"{p.get('class', '')} - {p.get('name', '')}" for p in players]
            selected_player = st.selectbox("삭제할 선수 선택", player_list)
            if st.button("삭제"):
                idx = player_list.index(selected_player)
                players.pop(idx)
                save_json(PLAYERS_FILE, players)
                st.success("선수가 삭제되었습니다!")
                st.rerun()
    
    st.markdown("---")
    
    if not players:
        st.info("등록된 선수가 없습니다. 관리자가 선수 명단을 등록해주세요.")
    else:
        # 반별로 선수 그룹화
        classes = sorted(set(p.get("class", "") for p in players))
        
        st.subheader("📋 반별 선수 명단")
        for class_name in classes:
            class_players = [p.get("name", "") for p in players if p.get("class") == class_name]
            if class_players:
                st.markdown(f"### {class_name} 반")
                st.markdown(", ".join(class_players))
        
        st.markdown("---")
        st.subheader("🗳️ 올스타 투표하기")
        
        voter_name = st.text_input("투표자 이름 (선택사항)")
        
        # 반별로 선수 선택
        selected_players = []
        st.markdown("**올스타 11명을 선택하세요:**")
        
        for class_name in classes:
            class_players = [p.get("name", "") for p in players if p.get("class") == class_name]
            if class_players:
                selected = st.multiselect(
                    f"{class_name} 반",
                    class_players,
                    key=f"select_{class_name}"
                )
                selected_players.extend(selected)
        
        if len(selected_players) > 11:
            st.warning(f"⚠️ 11명을 초과하여 선택했습니다. ({len(selected_players)}명 선택됨)")
        elif len(selected_players) < 11:
            st.info(f"현재 {len(selected_players)}명 선택됨 (11명 필요)")
        else:
            st.success(f"✅ 11명 선택 완료!")
        
        if st.button("투표 제출"):
            if len(selected_players) != 11:
                st.error("정확히 11명을 선택해주세요.")
            else:
                new_vote = {
                    "voter_name": voter_name if voter_name else "익명",
                    "selected_players": selected_players,
                    "timestamp": datetime.now().isoformat(),
                    "id": len(allstar_votes) + 1
                }
                allstar_votes.append(new_vote)
                save_json(ALLSTAR_VOTES_FILE, allstar_votes)
                st.success("올스타 투표가 완료되었습니다!")
                st.rerun()
        
        st.markdown("---")
        st.subheader("📊 올스타 투표 결과")
        
        if allstar_votes:
            # 선수별 득표수 계산
            player_votes = {}
            for vote in allstar_votes:
                for player in vote.get("selected_players", []):
                    player_votes[player] = player_votes.get(player, 0) + 1
            
            # 득표수 순으로 정렬
            sorted_players = sorted(player_votes.items(), key=lambda x: x[1], reverse=True)
            
            st.markdown(f"**총 투표 수: {len(allstar_votes)}표**")
            st.markdown("---")
            
            # 상위 11명 표시
            st.markdown("### 🏆 올스타 TOP 11")
            for i, (player, votes) in enumerate(sorted_players[:11], 1):
                percentage = (votes / len(allstar_votes)) * 100 if allstar_votes else 0
                st.progress(percentage / 100)
                st.markdown(f"**{i}. {player}** - {votes}표 ({percentage:.1f}%)")
            
            # 동점자 확인
            if len(sorted_players) > 11:
                st.markdown("---")
                st.markdown("### 📋 전체 득표 현황")
                for player, votes in sorted_players:
                    percentage = (votes / len(allstar_votes)) * 100 if allstar_votes else 0
                    st.markdown(f"- {player}: {votes}표 ({percentage:.1f}%)")
                
                # 11위와 동점인 선수 확인
                if len(sorted_players) >= 11:
                    threshold_votes = sorted_players[10][1]
                    tied_players = [p for p, v in sorted_players if v == threshold_votes]
                    if len(tied_players) > 1:
                        st.warning(f"⚠️ 11위와 동점인 선수: {', '.join(tied_players)} (추가 투표 필요)")
        else:
            st.info("아직 투표가 없습니다.")

