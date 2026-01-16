from flask import Flask, render_template
import requests
from bs4 import BeautifulSoup
from datetime import datetime

app = Flask(__name__, template_folder='.')
def check_OsakaMetro_delay():
  url = "https://subway.osakametro.co.jp/delay_list.php"
  try:
    response = requests.get(url, timeout=5)
    response.encoding = 'utf-8'
  except Exception as e:
    return f"⚠️ 遅延情報の取得に失敗しました: {e}"

  soup = BeautifulSoup(response.text, "html.parser")
  table = soup.find('table')
  if not table:
    return "⚠️ 遅延情報のテーブルが見つかりませんでした。"

  rows = table.find_all('tr')

  # 路線名と路線コードの対応表
  line_codes = {
      "御堂筋線": "M",
      "谷町線": "T",
      "四つ橋線": "Y",
      "中央線": "C",
      "千日前線": "S",
      "堺筋線": "K",
      "長堀鶴見緑地線": "N",
      "今里筋線": "I",
      "ニュートラム": "P",
  }

  messages = []
  today = datetime.now().strftime("%Y%m%d")

  for row in rows:
    cells = row.find_all('td')
    if not cells:
      continue

    route_name = cells[0].get_text(strip=True)
    delay_info = cells[2].get_text(strip=True)

    for name, code in line_codes.items():
      if name in route_name:
        # 遅延なしのパターン：「掲載」または「掲載はありません」
        if delay_info in ["掲載", "掲載はありません"]:
          messages.append(
              f"🟩 <strong>{name}</strong>：通学時間(7時～9時)に遅延は発生していません。<br><br>")
        else:
          messages.append(
              f'''✅ <strong>{name}</strong>（通学時間帯）に<strong>{delay_info}</strong>の遅延があります。<br>
                        <a href="https://subway.osakametro.co.jp/delay_detail.php?date={today}&line={code}&slot=2" target="_blank">📄 遅延証明書はこちら</a><br><br>'''
          )

  if not messages:
    return "⚠️ 大阪メトロの遅延情報が見つかりませんでした。"

  return "\n".join(messages)


def check_JR_delay():
  url = "https://delay.trafficinfo.westjr.co.jp/pc"
  try:
    response = requests.get(url, timeout=5)
    response.encoding = 'utf-8'
  except Exception as e:
    return f"⚠️ 遅延情報の取得に失敗しました: {e}"

  soup = BeautifulSoup(response.text, "html.parser")
  table = soup.find('table')
  if not table:
    return "⚠️ 遅延情報のテーブルが見つかりませんでした。"

  rows = table.find_all('tr')

  # 路線名と路線コードの対応表（遅延証明書リンク用）
  line_codes = {
      "ＪＲ京都線": "3",
      "ＪＲ神戸線・山陽線": "4",
      "おおさか東線": "10",
      "ＪＲ東西線": "12",
      "学研都市線": "13",
      "大阪環状線": "14",
      "大和路線": "16",
      "阪和線": "17",
  }

  messages = []
  today = datetime.now().strftime("%Y%m%d")

  for row in rows:
    cells = row.find_all('td')
    if len(cells) < 4:
      continue

    route_name = cells[0].get_text(strip=True)
    time_cell = cells[3]  # 7:00～9:00の遅延情報がここにある

    delay_tag = time_cell.find("a", class_="btn-delay")
    delay_info = delay_tag.get_text(strip=True) if delay_tag else None

    for name, code in line_codes.items():
      if name in route_name:
        if not delay_info:
          messages.append(
              f"🟩 <strong>{name}</strong>：通学時間(7時～9時)に遅延は発生していません。<br><br>")
        else:
          messages.append(
              f'''✅ <strong>{name}</strong>（通学時間帯）に<strong>{delay_info}</strong>の遅延があります。<br>
                            <a href="https://delay.trafficinfo.westjr.co.jp/pc/delay_certificate/today/2/{code}/2" target="_blank">📄 遅延証明書はこちら</a><br><br>'''
          )

  if not messages:
    return "⚠️ JR西日本の遅延情報が見つかりませんでした。"

  return "\n".join(messages)


def check_Nankai_delay():
  query = "南海 遅延 OR 高野線 遅延 OR 南海高野線 遅延"
  url = f"https://nitter.net/search?f=tweets&q={query}"

  try:
    response = requests.get(url, timeout=10)
    response.encoding = 'utf-8'
  except Exception as e:
    return f"⚠️ 南海高野線の遅延情報の取得に失敗しました: {e}"

  soup = BeautifulSoup(response.text, "html.parser")
  tweets = soup.find_all("div", class_="timeline-item")

  if not tweets:
    return "🟩 南海高野線の遅延に関する情報は見つかりませんでした。<br><br>"
  else:
    return '''✅ <strong>南海高野線</strong>に関して最近「遅延」の投稿がありました。<br>
        遅延している可能性があります。<br>
        🔍 X検索結果：<a href='https://twitter.com/search?q=南海高野線%20遅延' target='_blank'>こちら</a><br><br>'''


@app.route("/")
def index():
  result = check_OsakaMetro_delay()
  result2 = check_JR_delay()
  result3 = check_Nankai_delay()
  return render_template("index.html", result=result, result2=result2, result3=result3)


if __name__ == "__main__":
  app.run(debug=True, host="0.0.0.0", port=10073)
