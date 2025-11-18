from flask import Flask, request, Response, render_template
import requests
from bs4 import BeautifulSoup
import json
import time

app = Flask(__name__)
FUUAST_URL = "https://fuuast.edu.pk/admission-testbased/result"

HEADERS = {
    "User-Agent": "Mozilla/5.0",
    "Content-Type": "application/x-www-form-urlencoded",
}

@app.route("/")
def index():
    return render_template("index.html")

def scrape_results(start_form, end_form):
    for form_no in range(start_form, end_form + 1):
        payload = {"form_no": str(form_no), "search": ""}
        try:
            r = requests.post(FUUAST_URL, headers=HEADERS, data=payload, timeout=10)
            soup = BeautifulSoup(r.text, "html.parser")

            rows = soup.find_all("tr")
            data_row = None
            for tr in rows:
                cols = tr.find_all("td")
                if len(cols) >= 4:  # skip headers
                    data_row = cols
                    break

            if data_row:
                result = {
                    "Form_Number": data_row[0].text.strip(),
                    "Candidate_Name": data_row[1].text.strip(),
                    "CNIC": data_row[2].text.strip(),
                    "Test_Status": data_row[3].text.strip()
                }
            else:
                result = {
                    "Form_Number": form_no,
                    "Candidate_Name": "N/A",
                    "CNIC": "N/A",
                    "Test_Status": "Not Found"
                }

        except Exception as e:
            result = {
                "Form_Number": form_no,
                "Candidate_Name": "Error",
                "CNIC": "Error",
                "Test_Status": str(e)
            }

        yield json.dumps(result) + "\n"
        time.sleep(0.2)  # small delay to avoid overloading

@app.route("/scrape", methods=["POST"])
def scrape():
    data = request.json
    start = int(data.get("start_form"))
    end = int(data.get("end_form"))

    def generate():
        for line in scrape_results(start, end):
            yield f"{line}\n"

    return Response(generate(), mimetype="text/plain")

if __name__ == "__main__":
    app.run(debug=True, port=5000)
