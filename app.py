from datetime import datetime
from flask import Flask, jsonify
import pytz

app = Flask(__name__)


@app.route("/chat-time-check", methods=["POST"])
def kakao_skill():
    tz = pytz.timezone("Asia/Seoul")
    now = datetime.now(tz)

    current_hour = now.hour
    current_weekday = now.weekday()  # 0:월 ~ 4:금, 5:토, 6:일

    # 평일 10시~18시 여부 확인
    is_work_day = current_weekday < 5
    is_work_time = 10 <= current_hour < 18

    if is_work_day and is_work_time:
        message = (
            "안녕하세요! AIEP 학교관리자 지원센터입니다. 😊\n"
            "무엇을 도와드릴까요? 아래 메뉴를 선택하시거나 문의 내용을 남겨주세요."
        )
    else:
        message = (
            "지금은 운영 시간이 아닙니다. 🌙\n\n"
            "• 운영시간: 평일 10:00 ~ 18:00 (주말 및 공휴일 휴무)\n\n"
            "문의 내용을 메시지로 남겨주시면, 영업일 업무 시작(오전 10시) 후 순차적으로 답변드리겠습니다."
        )

    return jsonify(
        {
            "version": "2.0",
            "template": {"outputs": [{"simpleText": {"text": message}}]},
        }
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)