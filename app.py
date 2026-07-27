from datetime import datetime
from flask import Flask, jsonify, request
import pytz
import requests

app = Flask(__name__)

GAS_URL = 'https://script.google.com/macros/s/AKfycbx3b7YM9aujj6iIjaq0hL0XwlWpd-K_jG4wcd4DjTiWWv5V-I5FCmZeF7HsHogKVh_d/exec'

# 구글 시트로 전송하지 않을 메인 메뉴 버튼 및 기타 예외 키워드 목록
MENU_KEYWORDS = [
    '운영시간',
    '운영 시간',
    '공식 이메일 주소',
    '공식 이메일',
    '응답 및 처리 시간',
    '응답 및 처리시간',
    '자주 묻는 질문',
    '자주묻는질문',
    '기타 문의',
    '기타문의',
    '처음으로',
    '메인메뉴',
    '메인 메뉴',
    '취소'
]

def is_business_hours():
    """한국 표준시(KST) 기준 영업시간 판단 함수
    - 영업시간: 평일 10:00 ~ 18:00 (주말/공휴일 제외)
    - 점심시간: 12:30 ~ 13:30 제외
    """
    tz = pytz.timezone('Asia/Seoul')
    now = datetime.now(tz)

    weekday = now.weekday()
    if weekday >= 5:  # 주말(토, 일)
        return False

    current_time_in_minutes = now.hour * 60 + now.minute

    work_start = 10 * 60         # 10:00
    lunch_start = 12 * 60 + 30   # 12:30
    lunch_end = 13 * 60 + 30     # 13:30
    work_end = 18 * 60          # 18:00

    if current_time_in_minutes < work_start or current_time_in_minutes >= work_end:
        return False

    if lunch_start <= current_time_in_minutes < lunch_end:
        return False

    return True


@app.route('/chat-time-check', methods=['POST', 'GET'])
def chat_time_check():
    if request.method == 'GET':
        return 'Kakao Bot Server is running correctly!'

    try:
        req_data = request.get_json() or {}

        # 1. 유저 ID 추출
        user_id = req_data.get('userRequest', {}).get('user', {}).get('id', 'Unknown')

        # 2. 유저가 카톡에 입력한 실제 텍스트 메시지 추출
        user_message = req_data.get('userRequest', {}).get('utterance', '').strip()

        # 파라미터(sys_text 등) 안의 원본 입력값(origin) 확인
        params = req_data.get('action', {}).get('detailParams', {})
        if 'sys_text' in params:
            user_message = params['sys_text'].get('origin', user_message).strip()
        elif 'utterance' in params:
            user_message = params['utterance'].get('origin', user_message).strip()

        # 3. 입력된 메시지가 메인 메뉴 버튼 텍스트나 취소 키워드인지 확인
        # 메뉴 버튼 클릭 시 구글 시트 전송을 취소하고 메시지를 반환합니다.
        if any(keyword == user_message for keyword in MENU_KEYWORDS) or not user_message:
            text = "기타 문의 입력이 취소되었습니다.\n선택하신 메뉴의 안내를 원하시면 해당 버튼을 다시 한 번 눌러주세요."
            response_body = {
                'version': '2.0',
                'template': {
                    'outputs': [
                        {
                            'simpleText': {
                                'text': text
                            }
                        }
                    ]
                }
            }
            return jsonify(response_body)

        # 4. 메뉴 버튼이 아닌 정상적인 문의 내용인 경우에만 구글 앱스 스크립트로 전달 (3초 타임아웃)
        requests.post(GAS_URL, json={'user_id': user_id, 'message': user_message}, timeout=3)

    except Exception as e:
        print(f"구글 시트 전송 중 오류 발생: {e}")

    # 영업시간 유무 판단 및 접수 완료 메시지 응답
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

    response_body = {
        'version': '2.0',
        'template': {
            'outputs': [
                {
                    'simpleText': {
                        'text': text
                    }
                }
            ]
        }
    }

    return jsonify(response_body)


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)