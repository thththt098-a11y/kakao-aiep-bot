from datetime import datetime
from flask import Flask, jsonify, request
import pytz
import requests

app = Flask(__name__)

GAS_URL = 'https://script.google.com/macros/s/AKfycbx3b7YM9aujj6iIjaq0hL0XwlWpd-K_jG4wcd4DjTiWWv5V-I5FCmZeF7HsHogKVh_d/exec'


def is_business_hours():
  """한국 표준시(KST) 기준 영업시간 판단 함수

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

  work_start = 10 * 60  # 10:00 (600분)
  lunch_start = 12 * 60 + 30  # 12:30 (750분)
  lunch_end = 13 * 60 + 30  # 13:30 (810분)
  work_end = 18 * 60  # 18:00 (1080분)

  # 1. 10:00 이전이거나 18:00 이후인 경우
  if current_time_in_minutes < work_start or current_time_in_minutes >= work_end:
    return False

  # 2. 점심시간(12:30 ~ 13:30)인 경우
  if lunch_start <= current_time_in_minutes < lunch_end:
    return False

  return True


@app.route('/chat-time-check', methods=['POST', 'GET'])
def chat_time_check():
  # 브라우저 직접 접속(GET) 시 서버 동작 확인용
  if request.method == 'GET':
    return 'Kakao Bot Server is running correctly!'

  # 카카오톡 요청 데이터에서 정보 추출 후 구글 시트로 전송
  try:
    req_data = request.get_json() or {}

    # 1. 유저 ID 추출
    user_id = (
        req_data.get('userRequest', {}).get('user', {}).get('id', 'Unknown')
    )

    # 2. 유저가 카톡에 입력한 실제 텍스트 메시지 추출
    user_message = req_data.get('userRequest', {}).get('utterance', '')

    # [보완] 만약 메시지가 '문의 내용 입력' 같은 버튼 텍스트로 오거나 텅 빈 경우,
    # 카카오 파라미터(sys_text 등) 안의 원본 입력값(origin)까지 싹 뒤져서 가져옵니다.
    params = req_data.get('action', {}).get('detailParams', {})
    if 'sys_text' in params:
      user_message = params['sys_text'].get('origin', user_message)
    elif 'utterance' in params:
      user_message = params['utterance'].get('origin', user_message)

    # 3. 구글 앱스 스크립트로 전달 (3초 타임아웃)
    requests.post(
        GAS_URL,
        json={'user_id': user_id, 'message': user_message},
        timeout=3,
    )
  except Exception as e:
    print(f'구글 시트 전송 중 오류 발생: {e}')

  # 기존 영업시간 유무 판단 및 답변 텍스트 생성
  if is_business_hours():
    text = (
        '접수가 완료되었습니다.\n\n'
        '담당자가 확인 후 당일 영업 시간 내 help@bubblecon.io에서 이메일로'
        ' 회신드립니다.\n\n'
        '추가 정보나 화면 캡처가 있으시면 이메일 회신에 함께 답장해 주세요.'
    )
  else:
    text = (
        '접수가 완료되었습니다.\n\n'
        '현재는 운영 시간이 아닙니다.\n'
        '운영 시간: 평일 10:00 – 18:00, 점심 12:30 – 13:30 제외\n\n'
        '남겨주신 문의는 다음 영업일 순서대로 help@bubblecon.io에서 이메일로'
        ' 회신드립니다.'
    )

  # 카카오i 오픈빌더 응답 규격(JSON)
  response_body = {
      'version': '2.0',
      'template': {'outputs': [{'simpleText': {'text': text}}]},
  }

  return jsonify(response_body)


if __name__ == '__main__':
  app.run(host='0.0.0.0', port=5000)