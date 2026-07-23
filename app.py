from flask import Flask, request, jsonify
from datetime import datetime
import pytz

app = Flask(__name__)

def is_business_hours():
    """
    한국 표준시(KST) 기준 영업시간 판단 함수
    - 영업시간: 평일 10:00 ~ 18:00 (주말/공휴일 제외)
    - 점심시간: 12:30 ~ 13:30 제외
    """
    # 한국 표준시 설정
    tz = pytz.timezone('Asia/Seoul')
    now = datetime.now(tz)
    
    # 요일 확인 (0: 월요일 ~ 4: 금요일, 5: 토요일, 6: 일요일)
    weekday = now.weekday()
    if weekday >= 5:  # 주말(토, 일)인 경우
        return False

    # 현재 시간을 분(minute) 단위로 변환하여 비교
    current_time_in_minutes = now.hour * 60 + now.minute
    
    work_start = 10 * 60          # 10:00 (600분)
    lunch_start = 12 * 60 + 30    # 12:30 (750분)
    lunch_end = 13 * 60 + 30      # 13:30 (810분)
    work_end = 18 * 60            # 18:00 (1080분)

    # 1. 10:00 이전이거나 18:00 이후인 경우
    if current_time_in_minutes < work_start or current_time_in_minutes >= work_end:
        return False
        
    # 2. 점심시간(12:30 ~ 13:30)인 경우
    if lunch_start <= current_time_in_minutes < lunch_end:
        return False

    return True

@app.route("/chat-time-check", methods=["POST", "GET"])
def chat_time_check():
    # 브라우저 직접 접속(GET) 시 서버 동작 확인용
    if request.method == "GET":
        return "Kakao Bot Server is running correctly!"

    # 영업시간 유무 판단
    if is_business_hours():
        text = (
            "접수가 완료되었습니다.\n\n"
            "담당자가 확인 후 당일 영업 시간 내 help@bubblecon.io에서 이메일로 회신드립니다.\n\n"
            "추가 정보나 화면 캡처가 있으시면 이메일 회신에 함께 답장해 주세요."
        )
    else:
        text = (
            "접수가 완료되었습니다.\n\n"
            "현재는 운영 시간이 아닙니다.\n"
            "운영 시간: 평일 10:00 – 18:00, 점심 12:30 – 13:30 제외\n\n"
            "남겨주신 문의는 다음 영업일 순서대로 help@bubblecon.io에서 이메일로 회신드립니다."
        )

    # 카카오i 오픈빌더 응답 규격(JSON)
    response_body = {
        "version": "2.0",
        "template": {
            "outputs": [
                {
                    "simpleText": {
                        "text": text
                    }
                }
            ]
        }
    }

    return jsonify(response_body)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)