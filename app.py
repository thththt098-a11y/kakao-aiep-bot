import datetime
import pytz
from flask import Flask, request, jsonify

app = Flask(__name__)

def is_work_hours():
    """한국 시간(KST) 기준 운영시간 여부 판별 (평일 10:00~18:00, 점심 12:30~13:30 제외)"""
    tz = pytz.timezone('Asia/Seoul')
    now = datetime.datetime.now(tz)
    
    # 주말 체크 (5: 토요일, 6: 일요일)
    if now.weekday() >= 5:
        return False
        
    # 분 단위 계산 (10:00 = 600분, 12:30 = 750분, 13:30 = 810분, 18:00 = 1080분)
    current_minutes = now.hour * 60 + now.minute
    
    # 오전 근무 (10:00~12:30) OR 오후 근무 (13:30~18:00)
    if (600 <= current_minutes < 750) or (810 <= current_minutes < 1080):
        return True
    else:
        return False


# -------------------------------------------------------------
# 운영시간별 문의 안내 스킬
# -------------------------------------------------------------
@app.route('/api/kakao/inquiry-guide', methods=['POST'])
def inquiry_guide():
    if is_work_hours():
        # 1. 운영 시간 내 요청 멘트
        msg = "폼 제출 완료하시면,\n담당자가 확인 후 당일 영업 시간 내 help@bubblecon.io에서 이메일로 회신드립니다."
    else:
        # 2. 운영 시간 외 요청 멘트
        msg = "현재는 운영 시간이 아닙니다.\n운영 시간: 평일 10:00 – 18:00, 점심 12:30 – 13:30 제외\n\n남겨주신 문의는 다음 영업일 순서대로 help@bubblecon.io에서 이메일로 회신드립니다."

    # 오픈빌더 버튼 없이 순수 텍스트(SimpleText)만 전달
    return jsonify({
        "version": "2.0",
        "template": {
            "outputs": [
                {
                    "simpleText": {
                        "text": msg
                    }
                }
            ]
        }
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)